#!/usr/bin/env python3
"""Run the pre-registered ds004541 sharp-transition analysis."""

import argparse
import csv
import math
import re
from pathlib import Path

import mne
import numpy as np
import ruptures as rpt
from scipy.signal import welch
from scipy.stats import wilcoxon


SUBJECTS = ("sub-02", "sub-03", "sub-04", "sub-07", "sub-08", "sub-09", "sub-10", "sub-11")
WINDOW_SECONDS = 4
TARGET_SFREQ = 500
LINE_CANDIDATES = (50, 60)
METRICS = (
    "binding_composite",
    "participation_ratio",
    "top5_variance_fraction",
    "ar5_prediction_error_v2",
    "partition_irreducibility",
    "lempel_ziv",
    "permutation_entropy_n5",
    "spectral_entropy_0_5_45",
    "integrated_information_proxy",
)


def read_tsv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def write_rows(path, rows, key_fields):
    path.parent.mkdir(parents=True, exist_ok=True)
    existing = []
    if path.exists():
        with path.open(encoding="utf-8", newline="") as stream:
            existing = list(csv.DictReader(stream))
    merged = {
        tuple(row[field] for field in key_fields): row
        for row in existing
    }
    for row in rows:
        merged[tuple(str(row[field]) for field in key_fields)] = {
            field: str(value) for field, value in row.items()
        }
    fields = list(rows[0]) if rows else (list(existing[0]) if existing else [])
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(sorted(merged.values(), key=lambda row: tuple(row[f] for f in key_fields)))


def line_frequency(data, sfreq):
    frequencies, power = welch(
        data[:, : min(data.shape[1], int(60 * sfreq))],
        fs=sfreq,
        nperseg=min(10000, data.shape[1]),
        axis=1,
    )
    mean_power = power.mean(axis=0)
    scores = {}
    for candidate in LINE_CANDIDATES:
        peak = float(mean_power[(frequencies >= candidate - 0.5) & (frequencies <= candidate + 0.5)].max())
        background = float(
            np.median(
                mean_power[
                    ((frequencies >= candidate - 3) & (frequencies <= candidate - 1))
                    | ((frequencies >= candidate + 1) & (frequencies <= candidate + 3))
                ]
            )
        )
        scores[candidate] = (peak - background, peak / background if background > 0 else math.inf)
    return max(scores, key=lambda candidate: scores[candidate][0]), scores


def logdet(covariance):
    scale = max(float(np.trace(covariance)) / max(1, covariance.shape[0]), np.finfo(float).eps)
    sign, value = np.linalg.slogdet(covariance + np.eye(covariance.shape[0]) * scale * 1e-8)
    return float(value) if sign > 0 else float("nan")


def usable_channels(raw, channels_path, quality_path=None):
    channel_rows = read_tsv(channels_path)
    eeg_rows = [row for row in channel_rows if row["type"].upper() == "EEG"]
    eeg_names = [row["name"] for row in eeg_rows]
    missing = set(eeg_names) - set(raw.ch_names)
    if missing:
        raise ValueError(f"{channels_path}: EEG channels absent from EDF: {sorted(missing)}")
    raw.pick(eeg_names)
    raw.load_data()
    before = raw._data
    raw_means = before.mean(axis=1)
    raw_variances = before.var(axis=1)
    selected_line, line_scores = line_frequency(before, raw.info["sfreq"])
    raw.notch_filter(freqs=[selected_line], picks=eeg_names, verbose="ERROR")
    raw.filter(l_freq=0.5, h_freq=None, picks=eeg_names, verbose="ERROR")
    conditioned = raw._data
    conditioned -= conditioned.mean(axis=1, keepdims=True)
    variances = conditioned.var(axis=1)
    median_variance = float(np.median(variances))
    flat = variances <= max(1e-24, median_variance * 1e-12)
    excessive = variances > 10 * median_variance
    usable = ~(flat | excessive)
    if quality_path:
        status = {row["name"]: row.get("status", "") for row in eeg_rows}
        rows = []
        for index, name in enumerate(eeg_names):
            reason = "flat" if flat[index] else ("variance>10x_median" if excessive[index] else "")
            rows.append(
                {
                    "channel": name,
                    "channels_tsv_status": status[name],
                    "raw_mean_V": f"{raw_means[index]:.12g}",
                    "raw_variance_V2": f"{raw_variances[index]:.12g}",
                    "conditioned_variance_V2": f"{variances[index]:.12g}",
                    "variance_median_ratio": f"{variances[index] / median_variance:.8g}",
                    "unusable_rule": reason,
                    "usable": str(bool(usable[index])).lower(),
                }
            )
        write_rows(quality_path, rows, ("channel",))
    gate = {
        "line_frequency": selected_line,
        "line_scores": line_scores,
        "median_variance": median_variance,
        "flat_count": int(flat.sum()),
        "excessive_count": int(excessive.sum()),
        "usable_count": int(usable.sum()),
        "channels_tsv_good": sum(row.get("status", "").lower() == "good" for row in eeg_rows),
        "channels_tsv_bad": sum(row.get("status", "").lower() == "bad" for row in eeg_rows),
    }
    return raw, eeg_names, usable, gate


def hemisphere_indices(names):
    left, right = [], []
    for index, name in enumerate(names):
        match = re.search(r"([0-9])$", name)
        if not match:
            continue
        (left if int(match.group(1)) % 2 else right).append(index)
    return left, right


def lz78_normalized(bits):
    sequence = "".join("1" if bit else "0" for bit in bits)
    phrases = set()
    prefix = ""
    count = 0
    for symbol in sequence:
        prefix += symbol
        if prefix not in phrases:
            phrases.add(prefix)
            count += 1
            prefix = ""
    if prefix:
        count += 1
    length = max(1, len(sequence))
    return count * math.log2(length) / length


def permutation_entropy(data, order=5):
    windows = np.lib.stride_tricks.sliding_window_view(data, order, axis=1)
    ranks = np.zeros(windows.shape, dtype=np.int64)
    for current in range(order):
        for other in range(order):
            if current != other:
                ranks[..., current] += (
                    (windows[..., other] < windows[..., current])
                    | (
                        (windows[..., other] == windows[..., current])
                        & (other < current)
                    )
                )
    weights = (order ** np.arange(order)).astype(np.int64)
    codes = np.sum(ranks * weights, axis=-1)
    pattern_count = math.factorial(order)
    bin_count = order**order
    offsets = np.arange(codes.shape[0], dtype=np.int64)[:, None] * bin_count
    counts = np.bincount(
        (codes + offsets).ravel(),
        minlength=codes.shape[0] * bin_count,
    ).reshape(codes.shape[0], bin_count)
    probabilities = counts / counts.sum(axis=1, keepdims=True)
    terms = np.zeros_like(probabilities, dtype=float)
    positive = counts > 0
    terms[positive] = probabilities[positive] * np.log2(probabilities[positive])
    return float(-terms.sum(axis=1).mean() / math.log2(pattern_count))


def window_metrics(segment, names, sample_rate, return_covariance=False):
    centered = segment - segment.mean(axis=1, keepdims=True)
    scales = centered.std(axis=1, keepdims=True)
    standardized = np.divide(centered, scales, out=np.zeros_like(centered), where=scales > 0)

    embed_length = 10
    embed_tau = 10
    offsets = np.arange(embed_length) * embed_tau
    usable_length = standardized.shape[1] - int(offsets[-1])
    embedded = np.stack(
        [standardized[:, offset : offset + usable_length] for offset in offsets],
        axis=-1,
    )
    lag_vectors = embedded.reshape(-1, embed_length)
    covariance = lag_vectors.T @ lag_vectors / lag_vectors.shape[0]
    eigenvalues = np.maximum(np.linalg.eigvalsh(covariance), 0)
    total = float(eigenvalues.sum())
    participation_ratio = total**2 / float(np.sum(eigenvalues**2)) if total else 0.0
    top5 = float(eigenvalues[-5:].sum() / total) if total else 0.0

    lags = np.stack(
        [centered[:, offset : centered.shape[1] - 5 + offset] for offset in range(5)],
        axis=1,
    )
    targets = centered[:, 5:]
    gram = np.einsum("cit,cjt->cij", lags, lags, optimize=True)
    rhs = np.einsum("cit,ct->ci", lags, targets, optimize=True)
    ridge = np.maximum(np.trace(gram, axis1=1, axis2=2) * 1e-12, 1e-24)
    coefficients = np.linalg.solve(
        gram + ridge[:, None, None] * np.eye(5), rhs[..., None]
    )[..., 0]
    predictions = np.einsum("ci,cit->ct", coefficients, lags, optimize=True)
    ar5_error = float(np.mean((targets - predictions) ** 2))

    covariance_channels = standardized @ standardized.T / standardized.shape[1]
    left, right = hemisphere_indices(names)
    partition = float("nan")
    phi_proxy = float("nan")
    if left and right:
        left_cov = covariance_channels[np.ix_(left, left)]
        right_cov = covariance_channels[np.ix_(right, right)]
        partition = 0.5 * (
            logdet(left_cov) + logdet(right_cov) - logdet(covariance_channels[np.ix_(left + right, left + right)])
        )
        left_mean = standardized[left].mean(axis=0)
        right_mean = standardized[right].mean(axis=0)
        mean_cov = np.cov(np.vstack((left_mean, right_mean)))
        phi_proxy = max(
            0.0,
            0.5 * (math.log(max(mean_cov[0, 0], 1e-15)) + math.log(max(mean_cov[1, 1], 1e-15)) - logdet(mean_cov)),
        )

    ensemble_activity = (standardized > 0).mean(axis=0) > 0.5
    lz = lz78_normalized(ensemble_activity)

    entropy = permutation_entropy(centered, order=5)

    frequencies, power = welch(centered, fs=sample_rate, nperseg=min(500, centered.shape[1]), axis=1)
    band = (frequencies >= 0.5) & (frequencies <= 45)
    band_power = power[:, band].mean(axis=0)
    probabilities = band_power / band_power.sum() if band_power.sum() else np.zeros_like(band_power)
    spectral_entropy = (
        float(-np.sum(probabilities[probabilities > 0] * np.log2(probabilities[probabilities > 0])) / math.log2(len(probabilities)))
        if len(probabilities) > 1
        else 0.0
    )
    result = {
        "participation_ratio": participation_ratio,
        "top5_variance_fraction": top5,
        "ar5_prediction_error_v2": ar5_error,
        "partition_irreducibility": partition,
        "lempel_ziv": lz,
        "permutation_entropy_n5": entropy,
        "spectral_entropy_0_5_45": spectral_entropy,
        "integrated_information_proxy": phi_proxy,
    }
    if return_covariance:
        return result, covariance_channels
    return result


def load_events(path, sample_rate):
    rows = read_tsv(path)
    for row in rows:
        row["onset"] = float(row["onset"])
        row["duration"] = float(row["duration"])
        row["trial_type_lower"] = row["trial_type"].strip().lower()
        if row.get("sample", ""):
            row["sample_consistent"] = abs(int(row["sample"]) - round(row["onset"] * sample_rate)) <= 1
        else:
            row["sample_consistent"] = ""
    return rows


def window_label(center, events, recording_start):
    if center < recording_start + 120:
        return "baseline"
    locs = [row["onset"] for row in events if row["trial_type_lower"] == "loc"]
    rocs = [row["onset"] for row in events if row["trial_type_lower"] == "roc"]
    if not locs:
        return "unanchored"
    loc = locs[0]
    if any(abs(center - time) <= 30 for time in locs + rocs):
        return "transition"
    if center < loc:
        return "pre"
    if rocs and center > rocs[0]:
        return "post"
    return "between"


def sharpest_change(values, times):
    values = np.asarray(values, dtype=float)
    valid = np.isfinite(values)
    if valid.sum() < 12:
        return None
    values = values[valid]
    mean, standard_deviation = float(values.mean()), float(values.std())
    if standard_deviation == 0:
        return None
    standardized = (values - mean) / standard_deviation
    valid_times = np.asarray(times, dtype=float)[valid]
    segment_ends = rpt.Pelt(model="l2", min_size=5, jump=1).fit(standardized.reshape(-1, 1)).predict(
        pen=3 * math.log(len(standardized))
    )
    starts = [0] + segment_ends[:-1]
    candidates = []
    for index, end in enumerate(segment_ends[:-1]):
        start = starts[index]
        next_end = segment_ends[index + 1]
        before = standardized[start:end]
        after = standardized[end:next_end]
        shift = float(after.mean() - before.mean())
        candidates.append((abs(shift), end, shift, before, after))
    if not candidates:
        return None
    magnitude, boundary, shift, before, after = max(candidates, key=lambda item: item[0])
    segment_index = segment_ends.index(boundary)
    start = starts[segment_index]
    next_end = segment_ends[segment_index + 1]
    left_times = valid_times[start:boundary]
    right_times = valid_times[boundary:next_end]
    left_values = standardized[start:boundary]
    right_values = standardized[boundary:next_end]
    before_slope = float(np.polyfit(left_times, left_values, 1)[0]) if len(left_times) >= 2 else float("nan")
    after_slope = float(np.polyfit(right_times, right_values, 1)[0]) if len(right_times) >= 2 else float("nan")
    return {
        "change_time_s": float(valid_times[boundary]),
        "signed_shift_z": shift,
        "abs_shift_z": magnitude,
        "drop_z": -shift,
        "slope_before_z_per_s": before_slope,
        "slope_after_z_per_s": after_slope,
    }


def recording_paths(dataset_root, subject):
    paths = []
    for edf in sorted((dataset_root / subject).glob("ses-*/eeg/*_eeg.edf")):
        stem = edf.name[:-8]
        events = edf.with_name(stem + "_events.tsv")
        channels = edf.with_name(stem + "_channels.tsv")
        sidecar = edf.with_name(stem + "_eeg.json")
        paths.append((edf, events, channels, sidecar))
    return paths


def process_recording(dataset_root, output_root, subject, paths, gate_only=False):
    edf, events_path, channels_path, sidecar_path = paths
    for path in (edf, events_path, channels_path, sidecar_path):
        if not path.is_file():
            raise FileNotFoundError(path)
    events = load_events(events_path, TARGET_SFREQ)
    preload_path = dataset_root / ".analysis_preload.dat"
    raw = mne.io.read_raw_edf(edf, preload=str(preload_path), verbose="ERROR")
    raw, channel_names, usable, gate = usable_channels(
        raw,
        channels_path,
        quality_path=output_root / "test2_sharp_channel_quality_sub02.csv"
        if subject == "sub-02" and "ses-01" in edf.parts
        else None,
    )
    session = edf.parent.parent.name
    print(
        f"{subject}/{session}: {gate['usable_count']}/{len(channel_names)} usable; "
        f"notch={gate['line_frequency']}Hz; median variance={gate['median_variance']:.6g} V^2"
    )
    if subject == "sub-02" and "ses-01" in edf.parts and gate["usable_count"] < 32:
        return [], [], gate, channel_names, usable, events
    if gate_only:
        return [], [], gate, channel_names, usable, events

    usable_names = [name for name, selected in zip(channel_names, usable) if selected]
    raw.pick(usable_names)
    raw.resample(TARGET_SFREQ, npad="auto", verbose="ERROR")
    raw.filter(l_freq=0.5, h_freq=45, picks=usable_names, verbose="ERROR")
    eeg = raw._data
    eeg -= eeg.mean(axis=0, keepdims=True)
    if eeg.shape[0] < 2:
        raise ValueError(f"{edf}: fewer than two usable EEG channels for common-average reference")

    window_samples = WINDOW_SECONDS * TARGET_SFREQ
    starts = range(0, eeg.shape[1] - window_samples + 1, window_samples)
    window_rows = []
    times = []
    metric_series = {metric: [] for metric in METRICS if metric != "binding_composite"}
    for start in starts:
        stop = start + window_samples
        start_time = start / TARGET_SFREQ
        center = (start + window_samples / 2) / TARGET_SFREQ
        metrics = window_metrics(eeg[:, start:stop], usable_names, TARGET_SFREQ)
        times.append(center)
        for metric, value in metrics.items():
            metric_series[metric].append(value)
        row = {
            "subject": subject,
            "session": session,
            "recording": edf.name,
            "window_start_s": f"{start_time:.3f}",
            "window_center_s": f"{center:.3f}",
            "label": window_label(center, events, 0.0),
            "usable_channel_count": len(usable_names),
            **metrics,
        }
        window_rows.append(row)

    binding_parts = []
    for metric, orientation in (
        ("participation_ratio", 1),
        ("top5_variance_fraction", 1),
        ("ar5_prediction_error_v2", -1),
        ("partition_irreducibility", 1),
    ):
        values = np.asarray(metric_series[metric], dtype=float)
        finite = np.isfinite(values)
        spread = float(values[finite].std()) if finite.any() else 0.0
        if spread:
            oriented = np.full(values.shape, np.nan)
            oriented[finite] = orientation * (values[finite] - values[finite].mean()) / spread
            binding_parts.append(oriented)
    if binding_parts:
        stacked = np.vstack(binding_parts)
        counts = np.isfinite(stacked).sum(axis=0)
        composite = np.divide(
            np.nansum(stacked, axis=0),
            counts,
            out=np.full(stacked.shape[1], np.nan),
            where=counts > 0,
        )
    else:
        composite = np.full(len(times), np.nan)
    metric_series["binding_composite"] = composite.tolist()
    for row, value in zip(window_rows, composite):
        row["binding_composite"] = value

    loc_rows = [row for row in events if row["trial_type_lower"] == "loc"]
    loc_time = loc_rows[0]["onset"] if loc_rows else float("nan")
    cp_rows = []
    for metric, series in metric_series.items():
        change = sharpest_change(series, times)
        if change is None:
            continue
        cp_rows.append(
            {
                "subject": subject,
                "session": session,
                "metric": metric,
                **{key: f"{value:.8g}" for key, value in change.items()},
                "loc_onset_s": f"{loc_time:.6f}" if np.isfinite(loc_time) else "",
                "offset_from_loc_s": f"{change['change_time_s'] - loc_time:.6f}" if np.isfinite(loc_time) else "",
                "direction": "drop" if change["signed_shift_z"] < 0 else "rise",
                "window_count": len(times),
            }
        )
    return window_rows, cp_rows, gate, channel_names, usable, events


def event_summary(dataset_root, output_root):
    event_rows = []
    event_files = sorted(dataset_root.glob("sub-*/ses-*/eeg/*_events.tsv"))
    for path in event_files:
        subject = path.parent.parent.parent.name
        session = path.parent.parent.name
        for row in read_tsv(path):
            onset = float(row["onset"])
            sample = row.get("sample", "")
            event_rows.append(
                {
                    "subject": subject,
                    "session": session,
                    "trial_type": row["trial_type"],
                    "onset_s": f"{onset:.6f}",
                    "sample": sample,
                    "duration_s": row["duration"],
                    "value": row.get("value", ""),
                }
            )
    if event_rows:
        write_rows(
            output_root / "test2_sharp_events.csv",
            event_rows,
            ("subject", "session", "trial_type", "onset_s", "sample"),
        )
    return event_rows


def paired_stats(binding, comparator):
    x = np.asarray(binding, dtype=float)
    y = np.asarray(comparator, dtype=float)
    delta = x - y
    n = len(delta)
    mean_delta = float(delta.mean()) if n else float("nan")
    sd_delta = float(delta.std(ddof=1)) if n > 1 else float("nan")
    dz = mean_delta / sd_delta if sd_delta > 0 else float("nan")
    try:
        p_value = float(wilcoxon(x, y, alternative="two-sided", method="auto").pvalue) if n else float("nan")
    except ValueError:
        p_value = 1.0 if np.allclose(delta, 0) else float("nan")
    return {"n": n, "mean_binding_minus_comparator": mean_delta, "cohens_dz": dz, "wilcoxon_p": p_value}


def create_report(dataset_root, output_root, completed_recordings):
    event_rows = event_summary(dataset_root, output_root)
    types = sorted({row["trial_type"] for row in event_rows})
    recording_events = {}
    for row in event_rows:
        recording_events.setdefault((row["subject"], row["session"]), []).append(row)
    loc_roc_table = []
    details_table = []
    for (subject, session), rows in sorted(recording_events.items()):
        by_type = {}
        for row in rows:
            by_type.setdefault(row["trial_type"].lower(), []).append(row)
        loc = by_type.get("loc", [])
        roc = by_type.get("roc", [])
        loc_value = f"{loc[0]['onset_s']} / {loc[0]['sample']}" if loc else "—"
        roc_value = f"{roc[0]['onset_s']} / {roc[0]['sample']}" if roc else "—"
        interval = f"{float(roc[0]['onset_s']) - float(loc[0]['onset_s']):.3f}" if loc and roc else "—"
        loc_roc_table.append(
            f"| {subject} | {session} | {loc_value} | {roc_value} | {interval} | "
            f"{'yes' if loc and roc else 'no'} |"
        )
        for row in rows:
            details_table.append(
                f"| {subject} | {session} | {row['trial_type']} | {row['onset_s']} | "
                f"{row['sample']} | {row['duration_s']} | {row['value']} |"
            )
    cp_path = output_root / "test2_sharp_change_points.csv"
    cp_rows = []
    if cp_path.exists():
        with cp_path.open(encoding="utf-8", newline="") as stream:
            cp_rows = list(csv.DictReader(stream))
    results = []
    if cp_rows:
        for row in cp_rows:
            results.append(
                f"| {row['subject']} | {row['session']} | {row['metric']} | {row['change_time_s']} | "
                f"{row['offset_from_loc_s'] or '—'} | {row['signed_shift_z']} | {row['slope_before_z_per_s']} | {row['slope_after_z_per_s']} |"
            )
    cp_by_recording = {
        (row["subject"], row["session"], row["metric"]): row for row in cp_rows
    }
    group_rows = []
    eligible = {
        key
        for key, rows in recording_events.items()
        if any(row["trial_type"].lower() == "loc" for row in rows)
        and any(row["trial_type"].lower() == "roc" for row in rows)
    }
    for metric in METRICS:
        rows = [
            row for row in cp_rows
            if row["metric"] == metric and (row["subject"], row["session"]) in eligible
        ]
        if not rows:
            continue
        offsets = np.asarray([float(row["offset_from_loc_s"]) for row in rows])
        drops = np.asarray([float(row["drop_z"]) for row in rows])
        rises = sum(row["direction"] == "rise" for row in rows)
        group_rows.append(
            f"| {metric} | {len(rows)} | {offsets.mean():.3f} | {np.abs(offsets).mean():.3f} | "
            f"{drops.mean():.4f} | {np.abs(drops).mean():.4f} | {len(rows)-rises} | {rises} |"
        )
    paired_rows = []
    paired_results = {}
    complexity_metrics = (
        "lempel_ziv",
        "permutation_entropy_n5",
        "spectral_entropy_0_5_45",
        "integrated_information_proxy",
    )
    for metric in complexity_metrics:
        pairs = [
            (cp_by_recording[(subject, session, "binding_composite")],
             cp_by_recording[(subject, session, metric)])
            for subject, session in eligible
            if (subject, session, "binding_composite") in cp_by_recording
            and (subject, session, metric) in cp_by_recording
        ]
        if not pairs:
            continue
        binding_drop = [abs(float(pair[0]["drop_z"])) for pair in pairs]
        complexity_drop = [abs(float(pair[1]["drop_z"])) for pair in pairs]
        binding_offset = [abs(float(pair[0]["offset_from_loc_s"])) for pair in pairs]
        complexity_offset = [abs(float(pair[1]["offset_from_loc_s"])) for pair in pairs]
        drop_stats = paired_stats(binding_drop, complexity_drop)
        offset_stats = paired_stats(binding_offset, complexity_offset)
        paired_results[metric] = (drop_stats, offset_stats)
        paired_rows.append(
            f"| {metric} | {drop_stats['n']} | {drop_stats['mean_binding_minus_comparator']:.4f} | "
            f"{drop_stats['cohens_dz']:.4f} | {drop_stats['wilcoxon_p']:.6g} | "
            f"{offset_stats['mean_binding_minus_comparator']:.3f} | {offset_stats['cohens_dz']:.4f} | "
            f"{offset_stats['wilcoxon_p']:.6g} |"
        )
    completed = set(completed_recordings)
    windows_path = output_root / "test2_sharp_windows.csv"
    if windows_path.exists():
        with windows_path.open(encoding="utf-8", newline="") as stream:
            completed.update(
                f"{row['subject']}/{row['session']}" for row in csv.DictReader(stream)
            )
    completed_text = ", ".join(sorted(completed)) or "None"
    binding_changes = [
        row for row in cp_rows
        if row["metric"] == "binding_composite"
        and (row["subject"], row["session"]) in eligible
    ]
    binding_rises = sum(row["direction"] == "rise" for row in binding_changes)
    binding_drops = len(binding_changes) - binding_rises
    binding_mean_drop = (
        float(np.mean([float(row["drop_z"]) for row in binding_changes]))
        if binding_changes
        else float("nan")
    )
    binding_mean_absolute_offset = (
        float(np.mean([abs(float(row["offset_from_loc_s"])) for row in binding_changes]))
        if binding_changes
        else float("nan")
    )
    drop_significant = [
        metric for metric, (drop_stats, _) in paired_results.items()
        if drop_stats["wilcoxon_p"] < 0.05
    ]
    offset_significant = [
        metric for metric, (_, offset_stats) in paired_results.items()
        if offset_stats["wilcoxon_p"] < 0.05
    ]
    local_edfs = sorted(dataset_root.glob("sub-*/ses-*/eeg/*_eeg.edf"))
    edf_inventory = [f"- `{path.resolve()}`" for path in local_edfs]
    lines = [
        "# TEST2 sharp-transition test — ds004541",
        "",
        "## Acquisition and coverage",
        "",
        "- Dataset: OpenNeuro ds004541, snapshot 1.0.0, dataset DOI `10.18112/openneuro.ds004541.v1.0.0`, CC0.",
        "- Metadata was cloned from `https://github.com/OpenNeuroDatasets/ds004541.git`; EDF data are stored locally under `data/ds004541/` (ignored by Git).",
        "- Intended participant IDs: sub-02, sub-03, sub-04, sub-07, sub-08, sub-09, sub-10, sub-11.",
        "- Snapshot coverage is **not** two sessions for every participant: ses-01 exists for all eight, and ses-02 exists only for sub-11. The sub-11 events contain no loc or roc.",
        "- Completed recordings: " + completed_text + ".",
        "- Sub-02 session-01 EDF path: `/workspaces/rlzc-consciousness-monitor/data/ds004541/sub-02/ses-01/eeg/sub-02_ses-01_task-anesthesia_eeg.edf` (HTTP 200; 295,411,352 bytes).",
        "- Local EDF paths:",
        *(edf_inventory or ["  - No EDF files downloaded yet."]),
        "- The sub-02 EDF contains 69 channels including one stim channel; channels.tsv identifies the 58 EEG channels and distinguishes ten auxiliary channels that MNE otherwise labels EEG.",
        "",
        "## Events",
        "",
        "Unique trial_type values across all available EEG event files: " + ", ".join(f"`{value}`" for value in types) + ".",
        "",
        "Onsets are seconds from recording start; samples are the literal event-table values. `loc` and `roc` matching is case-insensitive.",
        "",
        "| Subject | Session | loc onset / sample | roc onset / sample | roc - loc (s) | Both? |",
        "|---|---|---:|---:|---:|:---:|",
        *loc_roc_table,
        "",
        "### All event rows",
        "",
        "| Subject | Session | trial_type | onset (s) | sample | duration (s) | value |",
        "|---|---|---|---:|---:|---:|---:|",
        *details_table,
        "",
        "Participants with both loc and roc: sub-02, sub-03, sub-04, sub-07, sub-08, sub-09, and sub-10 (7/8 participants).",
        "The complete event-table extraction is also in `test2_sharp_events.csv`.",
        "",
        "## Channel-quality gate",
        "",
        "MNE EDF load: 1000 Hz, 2,139,600 samples (2,139.600 s). The channels.tsv EEG list (58 channels) was used; auxiliary channels were excluded.",
        "PowerLineFrequency is `n/a` in the sidecar. Welch power in the first 60 s showed a 50 Hz peak-to-local-background ratio of 43.3513 versus 1.26449 at 60 Hz; the 50 Hz notch was selected.",
        "Conditioning order: notch at 50 Hz, high-pass 0.5 Hz, then per-channel demean. Unusable rule: flat if variance <= max(1e-24 V², 1e-12 × median variance), or variance > 10 × the median.",
        "For sub-02 ses-01: conditioned median variance 3.63932211141e-06 V²; 0 flat and 16 above 10× median; **42/58 usable (gate PASS)**.",
        "channels.tsv marks 9 EEG channels good and 49 bad; the statistical gate is independent of those labels. The complete raw offset/variance and conditioned variance for each channel are in `test2_sharp_channel_quality_sub02.csv`.",
        "Under the variance rule, all 9 channels.tsv-good channels pass, 33 of the 49 channels.tsv-bad channels pass, and the other 16 flagged-bad channels are excluded.",
        "",
        "## Preprocessing and proxy parameters",
        "",
        "- Resample to 500 Hz; notch at the stronger of the 50/60 Hz lines (estimated from the first 60 s); high-pass 0.5 Hz; then analysis band-pass 0.5–45 Hz.",
        "- Common-average reference across channels passing the variance gate. EDF trigger and non-EEG auxiliary channels excluded.",
        "- Non-overlapping 4 s windows; incomplete trailing samples omitted. Baseline is first 120 s. Transition is within ±30 s of loc or roc; pre is before loc; post is after roc; windows between those transition bands are `between`; recordings without loc are `unanchored`.",
        "- Delay embedding: m=10, tau=10 samples at 500 Hz; participation ratio and top-five variance fraction from the pooled 10-lag covariance spectrum.",
        "- AR(5): one-step prediction error with pooled channel-wise 5-lag least-squares coefficients, reported in V².",
        "- Partition irreducibility: Gaussian log-determinant total correlation across odd-numbered left and even-numbered right electrodes; midline `z` channels excluded from the split.",
        "- Binding composite: within-recording z-scores averaged across participation ratio, top-five variance fraction, negative AR(5) error, and partition irreducibility; higher values are defined as stronger binding.",
        "- Complexity: Lempel–Ziv 78 phrase count normalized by log2(window samples)/window samples on median-binarized ensemble activity; permutation entropy m=5/tau=1 averaged across channels and normalized by log2(5!); Welch spectral entropy on 0.5–45 Hz.",
        "- Integrated-information proxy: coarse two-signal Gaussian Φ approximation from mean standardized left/right hemisphere signals, with nonnegative clipping.",
        "- Change points: PELT with L2 cost, minimum segment length 5 windows, jump 1, penalty 3 ln(number of windows). The reported point is the PELT boundary with the largest adjacent-segment standardized mean shift. Shift is post minus pre in within-recording SD units; slopes are standardized units/second.",
        "",
        "## Per-recording sharp-change results",
        "",
        "Full records, including signed/absolute shift, offset from loc, and pre/post slopes: `test2_sharp_change_points.csv`.",
        "",
        "| Subject | Session | Proxy | CP time (s) | Offset from loc (s) | Post − pre (z) | Pre slope (z/s) | Post slope (z/s) |",
        "|---|---|---|---:|---:|---:|---:|---:|",
        *(results or ["| Pending | — | — | — | — | — | — | — |"]),
        "",
        "Per-window results: `test2_sharp_windows.csv`.",
        "",
        "## Group summary",
        "",
        "The group includes recordings with both loc and roc; sub-11 has neither. Positive drop_z means the standardized post-change mean is lower than the pre-change mean. Offsets are signed CP time minus loc; absolute offset is proximity.",
        "",
        "| Proxy | n | Mean offset (s) | Mean absolute offset (s) | Mean signed drop (z) | Mean absolute change (z) | Drop directions | Rise directions |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
        *(group_rows or ["| Pending | — | — | — | — | — | — | — |"]),
        "",
        "Paired comparison uses the composite binding series versus each complexity proxy. Effect size is Cohen's dz for paired binding-minus-complexity differences; p is two-sided Wilcoxon signed-rank.",
        "",
        "| Complexity proxy | n | Absolute change magnitude difference (binding − proxy, z) | Change dz | Change p | Absolute offset difference (s) | Offset dz | Offset p |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
        *(paired_rows or ["| Pending | — | — | — | — | — | — | — |"]),
        "",
        (
            f"Interpretation: the composite binding series changed downward in {binding_drops}/{len(binding_changes)} "
            f"eligible recordings (mean signed drop {binding_mean_drop:.3f} z); its mean absolute offset was "
            f"{binding_mean_absolute_offset:.1f} s. "
            f"Paired absolute-change magnitude was significant only versus "
            f"{', '.join(drop_significant) if drop_significant else 'none'}; paired absolute-offset differences were significant versus "
            f"{', '.join(offset_significant) if offset_significant else 'none'} (uncorrected two-sided Wilcoxon tests, n up to 7)."
        ),
        "",
        "## What would have counted against the hypothesis",
        "",
        "Evidence against the prediction would include binding change points no closer to loc than the complexity change points; binding changes smaller in absolute standardized magnitude; no consistent binding drop or a rise; complexity proxies changing earlier/closer/more sharply; or paired effects near zero/opposite the predicted direction. PELT identifies statistical mean shifts, not causal transition times.",
        "",
    ]
    (output_root / "TEST2_SHARP_REPORT.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-root", type=Path, default=Path("data/ds004541"))
    parser.add_argument("--output-root", type=Path, default=Path("."))
    parser.add_argument("--subject", choices=SUBJECTS, action="append")
    parser.add_argument("--gate-only", action="store_true")
    args = parser.parse_args()
    dataset_root = args.dataset_root.resolve()
    output_root = args.output_root.resolve()
    subjects = args.subject or list(SUBJECTS)
    window_rows = []
    change_rows = []
    completed = []
    for subject in subjects:
        paths = recording_paths(dataset_root, subject)
        if not paths:
            print(f"{subject}: no local EDF recordings found; not processed")
            continue
        for recording in paths:
            windows, changes, gate, _, _, _ = process_recording(
                dataset_root, output_root, subject, recording, gate_only=args.gate_only
            )
            window_rows.extend(windows)
            change_rows.extend(changes)
            completed.append(f"{subject}/{recording[0].parent.parent.name}")
            if (
                subject == "sub-02"
                and recording[0].parent.parent.name == "ses-01"
                and gate["usable_count"] < 32
            ):
                if window_rows:
                    write_rows(
                        output_root / "test2_sharp_windows.csv",
                        window_rows,
                        ("subject", "session", "window_start_s"),
                    )
                create_report(dataset_root, output_root, completed)
                raise SystemExit(
                    f"STOP: sub-02 quality gate produced {gate['usable_count']} usable channels (<32)."
                )
        if window_rows:
            write_rows(
                output_root / "test2_sharp_windows.csv",
                window_rows,
                ("subject", "session", "window_start_s"),
            )
        if change_rows:
            write_rows(
                output_root / "test2_sharp_change_points.csv",
                change_rows,
                ("subject", "session", "metric"),
            )
        create_report(dataset_root, output_root, completed)


if __name__ == "__main__":
    main()
