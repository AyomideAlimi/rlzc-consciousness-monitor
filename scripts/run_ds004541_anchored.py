#!/usr/bin/env python3
"""Compute LOC/ROC-anchored proxy comparisons without change-point detection."""

import argparse
import csv
import math
import os
import tempfile
from pathlib import Path

import mne
import numpy as np
from scipy.stats import ttest_1samp, ttest_rel

from run_ds004541_sharp import (
    hemisphere_indices,
    logdet,
    read_tsv,
    window_metrics,
)


SUBJECTS = ("sub-02", "sub-03", "sub-04", "sub-07", "sub-08", "sub-09", "sub-10")
WIDTHS = (30, 120)
WINDOW_TYPES = ("pre_LOC", "post_LOC", "pre_ROC", "post_ROC")
PROXY_MAP = {
    "participation_ratio": "participation_ratio",
    "top5_variance": "top5_variance_fraction",
    "ar5_prediction_error": "ar5_prediction_error_v2",
    "binding_score": "partition_irreducibility",
    "binding_composite": "binding_composite",
    "lempel_ziv": "lempel_ziv",
    "permutation_entropy": "permutation_entropy_n5",
    "spectral_entropy": "spectral_entropy_0_5_45",
    "integrated_information_proxy": "integrated_information_proxy",
}
BINDING_PROXIES = (
    "participation_ratio",
    "top5_variance",
    "ar5_prediction_error",
    "binding_score",
    "binding_composite",
)
COMPLEXITY_PROXIES = (
    "lempel_ziv",
    "permutation_entropy",
    "spectral_entropy",
    "integrated_information_proxy",
)
TARGET_SFREQ = 500
SOURCE_SFREQ = 1000
SUBWINDOW_SECONDS = 4
DATASET = Path("data/ds004541")
WINDOWS_CSV = Path("anchored_windows.csv")
GROUP_CSV = Path("anchored_group.csv")
REPORT = Path("TEST2_ANCHORED_REPORT.md")
EVENTS_CSV = Path("test2_sharp_events.csv")
FULL_WINDOWS_CSV = Path("test2_sharp_windows.csv")
SUBJECT_ERRORS = {}


def csv_rows(path):
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    if not rows:
        return
    fields = list(dict.fromkeys(field for row in rows for field in row))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def event_times(subject):
    events_path = DATASET / subject / "ses-01" / "eeg" / f"{subject}_ses-01_task-anesthesia_events.tsv"
    if not events_path.is_file():
        raise FileNotFoundError(f"Events file missing: {events_path}")
    rows = read_tsv(events_path)
    loc = [float(row["onset"]) for row in rows if row["trial_type"].strip().lower() == "loc"]
    roc = [float(row["onset"]) for row in rows if row["trial_type"].strip().lower() == "roc"]
    if not loc or not roc:
        raise ValueError(f"{events_path}: missing loc or roc event")
    return loc[0], roc[0]


def gate_and_preprocess(edf_path, channels_path):
    channel_rows = read_tsv(channels_path)
    eeg_rows = [row for row in channel_rows if row["type"].upper() == "EEG"]
    eeg_names = [row["name"] for row in eeg_rows]
    fd, preload_path = tempfile.mkstemp(prefix="ds004541_anchored_", suffix=".dat")
    os.close(fd)
    try:
        raw = mne.io.read_raw_edf(edf_path, preload=preload_path, verbose="ERROR")
        missing = set(eeg_names) - set(raw.ch_names)
        if missing:
            raise ValueError(f"{channels_path}: EEG channels absent from EDF: {sorted(missing)}")
        raw.pick(eeg_names)
        if float(raw.info["sfreq"]) != SOURCE_SFREQ:
            raise ValueError(f"{edf_path}: expected {SOURCE_SFREQ} Hz, got {raw.info['sfreq']}")
        raw.notch_filter(freqs=[50], picks=eeg_names, verbose="ERROR")
        raw.filter(l_freq=0.5, h_freq=None, picks=eeg_names, verbose="ERROR")
        raw._data -= raw._data.mean(axis=1, keepdims=True)
        conditioned_variance = raw._data.var(axis=1)
        median_variance = float(np.median(conditioned_variance))
        flat = conditioned_variance <= max(1e-24, median_variance * 1e-12)
        excessive = conditioned_variance > 10 * median_variance
        usable_mask = ~(flat | excessive)
        usable_names = [name for name, usable in zip(eeg_names, usable_mask) if usable]
        if len(usable_names) < 2:
            raise ValueError(f"{edf_path}: only {len(usable_names)} usable EEG channels")
        raw.pick(usable_names)
        raw.resample(TARGET_SFREQ, npad="auto", verbose="ERROR")
        raw.filter(l_freq=0.5, h_freq=45, picks=usable_names, verbose="ERROR")
        raw.set_eeg_reference(ref_channels=usable_names, projection=False, verbose="ERROR")
        gate = {
            "usable_channel_count": len(usable_names),
            "total_eeg_channels": len(eeg_names),
            "flat_count": int(flat.sum()),
            "excessive_count": int(excessive.sum()),
            "median_conditioned_variance_v2": median_variance,
            "channels_tsv_good": sum(row.get("status", "").lower() == "good" for row in eeg_rows),
            "channels_tsv_bad": sum(row.get("status", "").lower() == "bad" for row in eeg_rows),
        }
        return raw, gate, preload_path
    except Exception:
        if "raw" in locals():
            raw.close()
        Path(preload_path).unlink(missing_ok=True)
        raise


def get_window_metrics(signal, channel_names, start_time, stop_time, recording_duration):
    clipped_start = max(0.0, start_time)
    clipped_end = min(recording_duration, stop_time)
    if clipped_end <= clipped_start:
        raise ValueError(f"Window has no overlap with recording: [{start_time}, {stop_time})")
    start_sample = int(round(clipped_start * TARGET_SFREQ))
    end_sample = int(round(clipped_end * TARGET_SFREQ))
    actual_duration = (end_sample - start_sample) / TARGET_SFREQ
    subwindow_samples = SUBWINDOW_SECONDS * TARGET_SFREQ
    count = (end_sample - start_sample) // subwindow_samples
    if count < 1:
        raise ValueError(f"Window duration {actual_duration:.3f}s is less than one 4s sub-window")
    all_metrics = {
        proxy: [] for proxy in PROXY_MAP if proxy != "binding_composite"
    }
    subwindow_rows = []
    for subwindow_index in range(count):
        begin = start_sample + subwindow_index * subwindow_samples
        finish = begin + subwindow_samples
        metrics = window_metrics(
            signal[:, begin:finish],
            channel_names,
            TARGET_SFREQ,
        )
        subwindow_rows.append(metrics)
        for proxy, source_metric in PROXY_MAP.items():
            if proxy != "binding_composite":
                all_metrics[proxy].append(float(metrics[source_metric]))
    means = {
        proxy: float(np.nanmean(values))
        for proxy, values in all_metrics.items()
    }
    means["binding_composite"] = float("nan")
    return {
        "requested_start_s": start_time,
        "requested_end_s": stop_time,
        "actual_start_s": start_sample / TARGET_SFREQ,
        "actual_end_s": end_sample / TARGET_SFREQ,
        "actual_duration_s": actual_duration,
        "analyzed_duration_s": count * SUBWINDOW_SECONDS,
        "subwindow_count": count,
        "means": means,
        "subwindow_rows": subwindow_rows,
        "subwindow_start_times": [
            (start_sample + index * subwindow_samples) / TARGET_SFREQ
            for index in range(count)
        ],
    }


def recording_scale(subject):
    rows = [
        row for row in csv_rows(FULL_WINDOWS_CSV)
        if row.get("subject") == subject and row.get("session") == "ses-01"
    ]
    scales = {}
    metric_names = {
        proxy: PROXY_MAP[proxy] for proxy in PROXY_MAP if proxy != "binding_composite"
    }
    for proxy, source_metric in metric_names.items():
        values = np.asarray([float(row[source_metric]) for row in rows], dtype=float)
        scales[proxy] = {
            "mean": float(values.mean()) if len(values) else 0.0,
            "sd": float(values.std(ddof=1)) if len(values) > 1 else float("nan"),
        }
    binding_rows = [
        row for row in csv_rows(Path("test2_sharp_change_points.csv"))
        if row.get("subject") == subject
        and row.get("session") == "ses-01"
        and row.get("metric") == "binding_composite"
    ]
    if rows and binding_rows:
        # The existing full-recording binding composite is the established
        # z-average, so retain its native scale for comparability.
        binding_values = np.asarray([float(row["binding_composite"]) for row in rows])
        scales["binding_composite"] = {
            "mean": float(binding_values.mean()),
            "sd": float(binding_values.std(ddof=1)),
        }
    else:
        scales["binding_composite"] = {"mean": 0.0, "sd": float("nan")}
    return scales


def bind_composite(window, scales):
    means = window["means"]
    components = []
    for proxy, orientation in (
        ("participation_ratio", 1),
        ("top5_variance", 1),
        ("ar5_prediction_error", -1),
        ("binding_score", 1),
    ):
        scale = scales[proxy]
        if np.isfinite(scale["sd"]) and scale["sd"] > 0:
            components.append(orientation * (means[proxy] - scale["mean"]) / scale["sd"])
    if not components:
        return float("nan")
    return float(np.mean(components))


def subject_analysis(subject):
    loc, roc = event_times(subject)
    prefix = f"{subject}_ses-01_task-anesthesia"
    edf = DATASET / subject / "ses-01" / "eeg" / f"{prefix}_eeg.edf"
    channels_path = DATASET / subject / "ses-01" / "eeg" / f"{prefix}_channels.tsv"
    if not edf.is_file():
        raise FileNotFoundError(f"EDF missing, not re-downloaded: {edf}")
    if not channels_path.is_file():
        raise FileNotFoundError(f"Channel metadata missing: {channels_path}")
    raw, gate, preload_path = gate_and_preprocess(edf, channels_path)
    try:
        channel_names = raw.ch_names
        signal = raw._data
        duration = raw.n_times / TARGET_SFREQ
        baseline = get_window_metrics(
            signal, channel_names, 0.0, min(120.0, duration), duration
        )
        scales = recording_scale(subject)
        all_windows = {}
        for width in WIDTHS:
            requested = {
                "pre_LOC": (loc - width, loc),
                "post_LOC": (loc, loc + width),
                "pre_ROC": (roc - width, roc),
                "post_ROC": (roc, roc + width),
            }
            all_windows[width] = {
                name: get_window_metrics(
                    signal, channel_names, begin, end, duration
                )
                for name, (begin, end) in requested.items()
            }
        # Calculate composite from the four established binding measures at
        # each 4 s sub-window, then average the sub-window composite.
        for width, windows in all_windows.items():
            for window in windows.values():
                sub_composites = []
                for subrow in window["subwindow_rows"]:
                    values = {
                        "participation_ratio": float(subrow["participation_ratio"]),
                        "top5_variance": float(subrow["top5_variance_fraction"]),
                        "ar5_prediction_error": float(subrow["ar5_prediction_error_v2"]),
                        "binding_score": float(subrow["partition_irreducibility"]),
                    }
                    parts = []
                    for proxy, orientation in (
                        ("participation_ratio", 1),
                        ("top5_variance", 1),
                        ("ar5_prediction_error", -1),
                        ("binding_score", 1),
                    ):
                        scale = scales[proxy]
                        if np.isfinite(scale["sd"]) and scale["sd"] > 0:
                            parts.append(
                                orientation * (values[proxy] - scale["mean"]) / scale["sd"]
                            )
                    sub_composites.append(float(np.mean(parts)) if parts else float("nan"))
                window["means"]["binding_composite"] = float(np.nanmean(sub_composites))
        baseline["means"]["binding_composite"] = bind_composite(baseline, scales)

        pooled = {
            proxy: [] for proxy in PROXY_MAP if proxy != "binding_composite"
        }
        for windows in all_windows.values():
            for window in windows.values():
                for proxy in pooled:
                    pooled[proxy].extend(
                        float(row[PROXY_MAP[proxy]]) for row in window["subwindow_rows"]
                    )
        pooled_sd = {
            proxy: float(np.std(values, ddof=1)) if len(values) > 1 else float("nan")
            for proxy, values in pooled.items()
        }
        # Composite subwindow scale is measured across the same anchored 4s
        # observations used to form its window means.
        composite_pooled = []
        for windows in all_windows.values():
            for window in windows.values():
                composite_pooled.extend(
                    float(np.mean([
                        orientation * (
                            float(row[PROXY_MAP[proxy]]) - scales[proxy]["mean"]
                        ) / scales[proxy]["sd"]
                        for proxy, orientation in (
                            ("participation_ratio", 1),
                            ("top5_variance", 1),
                            ("ar5_prediction_error", -1),
                            ("binding_score", 1),
                        )
                        if np.isfinite(scales[proxy]["sd"]) and scales[proxy]["sd"] > 0
                    ]))
                    for row in window["subwindow_rows"]
                )
        pooled_sd["binding_composite"] = (
            float(np.std(composite_pooled, ddof=1))
            if len(composite_pooled) > 1 else float("nan")
        )

        rows = []
        contrasts = []
        subject_summary = {
            "subject": subject,
            "loc_onset_s": loc,
            "roc_onset_s": roc,
            "recording_duration_s": duration,
            **gate,
        }
        for width, windows in all_windows.items():
            for window_name, window in windows.items():
                for proxy, value in window["means"].items():
                    rows.append({
                        "subject": subject,
                        "window_width_s": width,
                        "window": window_name,
                        "proxy": proxy,
                        "requested_start_s": f"{window['requested_start_s']:.6f}",
                        "requested_end_s": f"{window['requested_end_s']:.6f}",
                        "actual_start_s": f"{window['actual_start_s']:.6f}",
                        "actual_end_s": f"{window['actual_end_s']:.6f}",
                        "actual_duration_s": f"{window['actual_duration_s']:.6f}",
                        "analyzed_duration_s": f"{window['analyzed_duration_s']:.6f}",
                        "subwindow_count": window["subwindow_count"],
                        "mean_proxy": f"{value:.12g}",
                        "pooled_sd_subject_width": f"{pooled_sd[proxy]:.12g}",
                    })
            for proxy in PROXY_MAP:
                loc_native = (
                    windows["pre_LOC"]["means"][proxy]
                    - windows["post_LOC"]["means"][proxy]
                )
                roc_native = (
                    windows["post_ROC"]["means"][proxy]
                    - windows["pre_ROC"]["means"][proxy]
                )
                scale = pooled_sd[proxy]
                loc_z = loc_native / scale if scale and np.isfinite(scale) else float("nan")
                roc_z = roc_native / scale if scale and np.isfinite(scale) else float("nan")
                pre_loc = windows["pre_LOC"]["means"][proxy]
                post_loc = windows["post_LOC"]["means"][proxy]
                pre_roc = windows["pre_ROC"]["means"][proxy]
                post_roc = windows["post_ROC"]["means"][proxy]
                baseline_value = baseline["means"][proxy]
                contrasts.append({
                    "subject": subject,
                    "window_width_s": width,
                    "proxy": proxy,
                    "usable_channel_count": gate["usable_channel_count"],
                    "total_eeg_channels": gate["total_eeg_channels"],
                    "flat_channel_count": gate["flat_count"],
                    "high_variance_channel_count": gate["excessive_count"],
                    "pooled_sd_subject_width": f"{scale:.12g}",
                    "loc_drop_native": f"{loc_native:.12g}",
                    "loc_drop_standardized": f"{loc_z:.12g}",
                    "loc_drop_direction": direction(loc_native),
                    "roc_recovery_native": f"{roc_native:.12g}",
                    "roc_recovery_standardized": f"{roc_z:.12g}",
                    "roc_recovery_direction": direction(roc_native),
                    "baseline_mean": f"{baseline_value:.12g}",
                    "pre_loc_mean": f"{pre_loc:.12g}",
                    "post_loc_mean": f"{post_loc:.12g}",
                    "baseline_minus_pre_loc_native": f"{baseline_value - pre_loc:.12g}",
                    "baseline_minus_post_loc_native": f"{baseline_value - post_loc:.12g}",
                    "baseline_minus_pre_loc_standardized": f"{(baseline_value - pre_loc) / scale:.12g}" if scale and np.isfinite(scale) else "",
                    "baseline_minus_post_loc_standardized": f"{(baseline_value - post_loc) / scale:.12g}" if scale and np.isfinite(scale) else "",
                    "baseline_duration_s": f"{baseline['actual_duration_s']:.6f}",
                    "baseline_subwindow_count": baseline["subwindow_count"],
                })
        subject_summary["contrasts"] = contrasts
        subject_summary["windows"] = rows
        subject_summary["slopes"] = compute_sharpness(
            subject, loc, signal, channel_names, duration, scales
        )
        return subject_summary
    finally:
        raw.close()
        Path(preload_path).unlink(missing_ok=True)


def direction(value):
    if not np.isfinite(value) or value == 0:
        return "zero"
    return "positive" if value > 0 else "negative"


def compute_sharpness(subject, loc, signal, names, duration, scales):
    output = []
    windows = {
        "pre": get_window_metrics(
            signal, names, loc - 120, loc, duration
        ),
        "post": get_window_metrics(
            signal, names, loc, loc + 120, duration
        ),
    }
    for proxy, metric in PROXY_MAP.items():
        slopes = {}
        for side, window in windows.items():
            centers = np.asarray(window["subwindow_start_times"]) + SUBWINDOW_SECONDS / 2
            if proxy == "binding_composite":
                values = []
                for subrow in window["subwindow_rows"]:
                    parts = []
                    for component, source, orientation in (
                        ("participation_ratio", "participation_ratio", 1),
                        ("top5_variance", "top5_variance_fraction", 1),
                        ("ar5_prediction_error", "ar5_prediction_error_v2", -1),
                        ("binding_score", "partition_irreducibility", 1),
                    ):
                        scale_component = scales[component]
                        if np.isfinite(scale_component["sd"]) and scale_component["sd"] > 0:
                            parts.append(
                                orientation
                                * (float(subrow[source]) - scale_component["mean"])
                                / scale_component["sd"]
                            )
                    values.append(float(np.mean(parts)) if parts else float("nan"))
                values = np.asarray(values, dtype=float)
            else:
                values = np.asarray([float(row[metric]) for row in window["subwindow_rows"]])
            valid = np.isfinite(values)
            slopes[side] = (
                float(np.polyfit(centers[valid], values[valid], 1)[0])
                if valid.sum() >= 2 else float("nan")
            )
        pre_slope = slopes["pre"]
        post_slope = slopes["post"]
        scale = scales.get(proxy, {}).get("sd", float("nan"))
        standardized_slope_change = (
            abs(post_slope - pre_slope) * 120 / scale
            if scale and np.isfinite(scale) else float("nan")
        )
        output.append({
            "subject": subject,
            "proxy": proxy,
            "pre_loc_120_slope_native_per_s": pre_slope,
            "post_loc_120_slope_native_per_s": post_slope,
            "abs_slope_change_native_per_s": abs(post_slope - pre_slope),
            "standardized_abs_slope_change_120s": standardized_slope_change,
            "pre_120_actual_duration_s": windows["pre"]["analyzed_duration_s"],
            "post_120_actual_duration_s": windows["post"]["analyzed_duration_s"],
        })
    return output


def update_subject_rows(summary):
    existing = [
        row for row in csv_rows(WINDOWS_CSV)
        if row["subject"] != summary["subject"]
    ]
    existing.extend(summary["windows"])
    existing.sort(key=lambda row: (
        row["subject"], int(row["window_width_s"]), row["window"], row["proxy"]
    ))
    write_csv(WINDOWS_CSV, existing)
    subject_rows = [
        row for row in csv_rows(GROUP_CSV)
        if row.get("row_type") in ("subject", "subject_sharpness", "subject_ratio", "error")
        and row.get("subject") != summary["subject"]
    ]
    for row in summary["contrasts"]:
        subject_rows.append({
            "row_type": "subject",
            **{key: str(value) for key, value in row.items()},
        })
    subject_rows.extend(
        {
            "row_type": "subject_sharpness",
            **{key: str(value) for key, value in row.items()},
        }
        for row in summary["slopes"]
    )
    contrast_by_key = {
        (int(row["window_width_s"]), row["proxy"]): row
        for row in summary["contrasts"]
    }
    for proxy in PROXY_MAP:
        short = contrast_by_key.get((30, proxy))
        long = contrast_by_key.get((120, proxy))
        if short and long:
            short_drop = float(short["loc_drop_native"])
            long_drop = float(long["loc_drop_native"])
            subject_rows.append({
                "row_type": "subject_ratio",
                "subject": summary["subject"],
                "proxy": proxy,
                "loc_drop_30s_native": short["loc_drop_native"],
                "loc_drop_120s_native": long["loc_drop_native"],
                "native_loc_ratio_30s_over_120s": (
                    f"{short_drop / long_drop:.12g}" if long_drop else ""
                ),
            })
    write_csv(GROUP_CSV, subject_rows)
    return subject_rows


def test_summary(values):
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    n = len(values)
    if n == 0:
        return {"n": 0, "mean": float("nan"), "sd": float("nan"), "t": float("nan"), "p": float("nan"), "positive_count": 0, "negative_count": 0}
    if n > 1 and not np.allclose(values, values[0]):
        test = ttest_1samp(values, 0)
        t_value, p_value = float(test.statistic), float(test.pvalue)
    elif n > 1:
        t_value, p_value = (float("inf") if values[0] != 0 else 0.0), (0.0 if values[0] != 0 else 1.0)
    else:
        t_value, p_value = float("nan"), float("nan")
    return {
        "n": n,
        "mean": float(values.mean()),
        "sd": float(values.std(ddof=1)) if n > 1 else float("nan"),
        "t": t_value,
        "p": p_value,
        "positive_count": int(np.sum(values > 0)),
        "negative_count": int(np.sum(values < 0)),
    }


def paired_summary(x, y):
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    valid = np.isfinite(x) & np.isfinite(y)
    difference = x[valid] - y[valid]
    n = len(difference)
    if n == 0:
        return {"n": 0, "mean_difference": float("nan"), "dz": float("nan"), "t": float("nan"), "p": float("nan")}
    sd = float(difference.std(ddof=1)) if n > 1 else float("nan")
    mean = float(difference.mean())
    dz = mean / sd if n > 1 and sd > 0 else float("nan")
    if n > 1 and sd > 0:
        result = ttest_rel(x[valid], y[valid])
        t_value, p_value = float(result.statistic), float(result.pvalue)
    else:
        t_value, p_value = float("nan"), float("nan")
    return {"n": n, "mean_difference": mean, "dz": dz, "t": t_value, "p": p_value}


def group_results():
    subject_rows = [
        row for row in csv_rows(GROUP_CSV)
        if row.get("row_type") == "subject"
    ]
    output = []
    for width in WIDTHS:
        rows = [row for row in subject_rows if int(row["window_width_s"]) == width]
        for contrast, field in (
            ("LOC_drop", "loc_drop_standardized"),
            ("ROC_recovery", "roc_recovery_standardized"),
        ):
            for proxy in PROXY_MAP:
                selected = [row for row in rows if row["proxy"] == proxy]
                stats = test_summary([float(row[field]) for row in selected])
                output.append({
                    "row_type": "group_one_sample",
                    "window_width_s": width,
                    "contrast": contrast,
                    "proxy": proxy,
                    **{key: str(value) for key, value in stats.items()},
                    "direction_count": f"+{stats['positive_count']}/-{stats['negative_count']}",
                })
            for proxy in COMPLEXITY_PROXIES:
                binding_values = {
                    row["subject"]: float(row[field])
                    for row in rows
                    if row["proxy"] == "binding_composite"
                }
                complexity_values = {
                    row["subject"]: float(row[field])
                    for row in rows
                    if row["proxy"] == proxy
                }
                common = sorted(binding_values.keys() & complexity_values.keys())
                # Larger magnitude is the comparison requested; the mean
                # difference is abs(binding) - abs(complexity).
                paired = paired_summary(
                    [abs(binding_values[name]) for name in common],
                    [abs(complexity_values[name]) for name in common],
                )
                output.append({
                    "row_type": "group_paired",
                    "window_width_s": width,
                    "contrast": contrast,
                    "proxy": f"binding_composite_vs_{proxy}",
                    **{key: str(value) for key, value in paired.items()},
                    "direction_count": "",
                })
    # Sharpness paired tests compare the standardized 120 s slope-change
    # magnitude of the composite with each complexity measure.
    sharp_rows = [
        row for row in csv_rows(GROUP_CSV)
        if row.get("row_type") == "subject_sharpness"
    ]
    for proxy in PROXY_MAP:
        selected = [
            row for row in sharp_rows
            if row["proxy"] == proxy
        ]
        stats = test_summary([
            float(row["standardized_abs_slope_change_120s"])
            for row in selected
        ])
        output.append({
            "row_type": "group_sharpness_summary",
            "window_width_s": 120,
            "contrast": "standardized_abs_slope_change",
            "proxy": proxy,
            **{key: str(value) for key, value in stats.items()},
            "direction_count": f"+{stats['positive_count']}/-{stats['negative_count']}",
        })
    for proxy in COMPLEXITY_PROXIES:
        binding = {
            row["subject"]: float(row["standardized_abs_slope_change_120s"])
            for row in sharp_rows
            if row["proxy"] == "binding_composite" and row.get("standardized_abs_slope_change_120s")
        }
        complexity = {
            row["subject"]: float(row["standardized_abs_slope_change_120s"])
            for row in sharp_rows
            if row["proxy"] == proxy and row.get("standardized_abs_slope_change_120s")
        }
        common = sorted(binding.keys() & complexity.keys())
        paired = paired_summary(
            [binding[name] for name in common],
            [complexity[name] for name in common],
        )
        output.append({
            "row_type": "group_sharpness",
            "window_width_s": 120,
            "contrast": "standardized_abs_slope_change",
            "proxy": f"binding_composite_vs_{proxy}",
            **{key: str(value) for key, value in paired.items()},
            "direction_count": "",
        })
    # 30 s / 120 s drop ratios are ratios of native-unit contrasts.
    for proxy in PROXY_MAP:
        ratios = []
        for subject in sorted({row["subject"] for row in subject_rows}):
            selected = {
                (int(row["window_width_s"]), row["proxy"]): row
                for row in subject_rows if row["subject"] == subject
            }
            first = selected.get((30, proxy))
            second = selected.get((120, proxy))
            if first and second:
                numerator = float(first["loc_drop_native"])
                denominator = float(second["loc_drop_native"])
                ratios.append(numerator / denominator if denominator else float("nan"))
        stats = test_summary(ratios)
        output.append({
            "row_type": "sharpness_ratio",
            "window_width_s": 30,
            "contrast": "native_LOC_drop_30s_over_120s",
            "proxy": proxy,
            **{key: str(value) for key, value in stats.items()},
            "direction_count": "",
        })
    ratio_subject_rows = [
        row for row in csv_rows(GROUP_CSV)
        if row.get("row_type") == "subject_ratio"
    ]
    for proxy in COMPLEXITY_PROXIES:
        binding_ratios = {
            row["subject"]: float(row["native_loc_ratio_30s_over_120s"])
            for row in ratio_subject_rows
            if row["proxy"] == "binding_composite"
            and row.get("native_loc_ratio_30s_over_120s")
        }
        proxy_ratios = {
            row["subject"]: float(row["native_loc_ratio_30s_over_120s"])
            for row in ratio_subject_rows
            if row["proxy"] == proxy and row.get("native_loc_ratio_30s_over_120s")
        }
        common_ratios = sorted(binding_ratios.keys() & proxy_ratios.keys())
        ratio_pair = paired_summary(
            [binding_ratios[name] for name in common_ratios],
            [proxy_ratios[name] for name in common_ratios],
        )
        output.append({
            "row_type": "group_sharpness_ratio_paired",
            "window_width_s": 30,
            "contrast": "binding_minus_complexity_30s_over_120s",
            "proxy": f"binding_composite_vs_{proxy}",
            **{key: str(value) for key, value in ratio_pair.items()},
            "direction_count": "",
        })
    sharp_rows = [
        row for row in csv_rows(GROUP_CSV)
        if row.get("row_type") == "subject_sharpness"
    ]
    ratio_subject_rows = [
        row for row in csv_rows(GROUP_CSV)
        if row.get("row_type") == "subject_ratio"
    ]
    return subject_rows + sharp_rows + ratio_subject_rows, output


def fmt(value, digits=4):
    try:
        number = float(value)
    except (ValueError, TypeError):
        return "—"
    if not np.isfinite(number):
        return "—"
    return f"{number:.{digits}g}"


def render_report(subject_rows, group_rows, failures):
    contrast_rows = [row for row in subject_rows if row.get("row_type") == "subject"]
    sharpness_subject_rows = [
        row for row in subject_rows if row.get("row_type") == "subject_sharpness"
    ]
    event_rows = [
        row for row in csv_rows(EVENTS_CSV)
        if row["subject"] in SUBJECTS and row["session"] == "ses-01"
        and row["trial_type"].lower() in ("loc", "roc")
    ]
    event_table = []
    for subject in SUBJECTS:
        by_type = {
            row["trial_type"].lower(): row for row in event_rows if row["subject"] == subject
        }
        if "loc" in by_type and "roc" in by_type:
            event_table.append(
                f"| {subject} | {by_type['loc']['onset_s']} | {by_type['loc']['sample']} | "
                f"{by_type['roc']['onset_s']} | {by_type['roc']['sample']} | "
                f"{float(by_type['roc']['onset_s'])-float(by_type['loc']['onset_s']):.3f} |"
            )
    lines = [
        "# TEST2 LOC/ROC-anchored analysis — ds004541",
        "",
        "## Event anchors and available subjects",
        "",
        "| Subject | LOC onset (s) | LOC sample | ROC onset (s) | ROC sample | ROC − LOC (s) |",
        "|---|---:|---:|---:|---:|---:|",
        *event_table,
        "",
        "Subjects were read from the existing local `data/ds004541/` EDFs only; missing EDFs were skipped and not re-downloaded.",
        "Sub-11 is unanchored: neither available session (ses-01 or ses-02) has a loc or roc event, so it is excluded from LOC/ROC group tests.",
        "No global or PELT change-point method was used.",
        "",
        "## Pre-specified windows and processing",
        "",
        "- Widths: 30 s and 120 s. Intervals: pre-LOC [LOC−W, LOC), post-LOC [LOC, LOC+W), pre-ROC [ROC−W, ROC), post-ROC [ROC, ROC+W).",
        "- Intervals are clipped to [0, recording duration]. `actual_duration_s` records clipped interval duration; `analyzed_duration_s` and `subwindow_count` record complete, non-overlapping 4 s sub-windows. Any residual <4 s is not analyzed and remains visible as the difference between actual and analyzed duration.",
        "- MNE EDF channels are restricted to EEG channels named in channels.tsv. Conditioning and gate: 50 Hz notch, 0.5 Hz high-pass, demean, then unusable if flat (variance <= max(1e-24 V², 1e-12 × median)) or >10× median. The gate is recomputed per subject.",
        "- Downstream: 500 Hz resampling, 0.5–45 Hz band-pass, common-average reference across gate-usable EEG.",
        "- Each complete 4 s segment uses delay embedding m=10, tau=10 samples at 500 Hz; participation ratio and top-5 variance fraction from the pooled lag-vector covariance spectrum; and a channel-wise AR(5) one-step prediction error with ridge = max(1e-12 × Gram trace, 1e-24).",
        "- `binding_score` is partition irreducibility, the Gaussian log-determinant total correlation across odd-numbered left and even-numbered right electrodes; midline `z` channels are excluded. Lempel–Ziv is normalized LZ-78 phrase count on majority ensemble activity after per-channel positive/negative binarization. Permutation entropy uses order 5, lag 1, channel average, normalized by log2(5!).",
        "- Spectral entropy uses Welch power with nperseg=min(500, 4 s samples), pooled across channels over 0.5–45 Hz and normalized by log2(number of frequency bins). The integrated-information proxy is the nonnegative Gaussian two-signal Phi approximation on mean standardized left/right hemisphere signals, using the same odd/even electrode split.",
        "- `binding_composite` is the mean of recording-standardized participation ratio, top-5 variance, negative AR(5) error, and binding_score. Component z-scales use the available full-recording per-window proxy series from the previous analysis (`test2_sharp_windows.csv`); if unavailable, the composite is left NaN.",
        "- Window proxy means are averages across the 4 s sub-window metric values. For each subject and width, the standardizer is the sample SD pooled across all 4 s sub-window values in the four anchored windows. LOC contrast follows the explicit requested formula pre-LOC minus post-LOC; ROC recovery is post-ROC minus pre-ROC. Positive LOC contrast means a decrease in a higher-is-more-binding proxy. This formula’s positive sign for a decrease conflicts with the prompt’s phrase 'negative drop'; the explicit formula is used consistently.",
        "- Group tests: two-sided one-sample t-tests against zero for signed standardized contrasts; paired two-sided t-tests on absolute standardized binding-composite contrast minus absolute complexity contrast. Cohen's dz is mean paired difference / SD of paired differences. No multiplicity correction.",
        "- Sharpness: separate least-squares slopes over available sub-window centers in the 120 s pre- and post-LOC intervals. Standardized magnitude is |slope_post−slope_pre|×120 / full-recording proxy SD. The 30 s / 120 s sharpness ratio uses native LOC contrasts; signs remain in ratio.",
        "- Baseline: first available 120 s; compared with pre-LOC and post-LOC at each width in `anchored_group.csv` subject rows.",
        "",
        "## Per-subject LOC and ROC contrasts",
        "",
        "All native and standardized contrasts, direction, baseline comparison, gate counts, window durations, and sub-window counts are in `anchored_group.csv` and `anchored_windows.csv`.",
        "",
        "| Subject | Usable EEG / 58 | Flat | >10× median |",
        "|---|---:|---:|---:|",
    ]
    gate_seen = set()
    for row in contrast_rows:
        if row["subject"] in gate_seen:
            continue
        gate_seen.add(row["subject"])
        lines.append(
            f"| {row['subject']} | {row['usable_channel_count']} / {row['total_eeg_channels']} | "
            f"{row['flat_channel_count']} | {row['high_variance_channel_count']} |"
        )
    lines.extend([
        "",
        "| Subject | W (s) | Proxy | LOC pre−post native | LOC standardized | LOC direction | ROC post−pre native | ROC standardized | ROC direction |",
        "|---|---:|---|---:|---:|---|---:|---:|---|",
    ])
    for row in sorted(contrast_rows, key=lambda row: (row["subject"], int(row["window_width_s"]), list(PROXY_MAP).index(row["proxy"]))):
        lines.append(
            f"| {row['subject']} | {row['window_width_s']} | {row['proxy']} | "
            f"{fmt(row['loc_drop_native'], 7)} | {fmt(row['loc_drop_standardized'])} | {row['loc_drop_direction']} | "
            f"{fmt(row['roc_recovery_native'], 7)} | {fmt(row['roc_recovery_standardized'])} | {row['roc_recovery_direction']} |"
        )
    lines.extend(["", "## Group one-sample tests", ""])
    for contrast, title in (("LOC_drop", "LOC drops (pre−post)"), ("ROC_recovery", "ROC recovery (post−pre)")):
        lines.extend([
            f"### {title}",
            "",
            "| W (s) | Proxy | n | Mean standardized contrast | SD | t | p | Positive / negative |",
            "|---:|---|---:|---:|---:|---:|---:|---:|",
        ])
        for row in group_rows:
            if row.get("row_type") == "group_one_sample" and row.get("contrast") == contrast:
                lines.append(
                    f"| {row['window_width_s']} | {row['proxy']} | {row['n']} | {fmt(row['mean'])} | "
                    f"{fmt(row['sd'])} | {fmt(row['t'])} | {fmt(row['p'])} | +{row['positive_count']} / -{row['negative_count']} |"
                )
        lines.append("")
    lines.extend([
        "## Paired binding-versus-complexity comparisons",
        "",
        "Positive mean difference means the absolute binding-composite contrast is larger.",
        "",
        "| Contrast | W (s) | Complexity proxy | n | Mean abs difference | dz | t | p |",
        "|---|---:|---|---:|---:|---:|---:|---:|",
    ])
    for row in group_rows:
        if row.get("row_type") == "group_paired":
            label = row["contrast"].replace("_", " ")
            proxy = row["proxy"].replace("binding_composite_vs_", "")
            lines.append(
                f"| {label} | {row['window_width_s']} | {proxy} | {row['n']} | "
                f"{fmt(row['mean_difference'])} | {fmt(row['dz'])} | {fmt(row['t'])} | {fmt(row['p'])} |"
            )
    lines.extend([
        "",
        "## Sharpness: LOC slope change and 30 s / 120 s ratio",
        "",
        "| Measure | Proxy | n | Mean | SD | t | p | Direction count |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ])
    for row in group_rows:
        if row.get("row_type") in ("group_sharpness_summary", "sharpness_ratio"):
            lines.append(
                f"| {row['contrast']} | {row['proxy']} | {row['n']} | {fmt(row['mean'])} | "
                f"{fmt(row['sd'])} | {fmt(row['t'])} | {fmt(row['p'])} | +{row.get('positive_count', 0)} / -{row.get('negative_count', 0)} |"
            )
    lines.extend([
        "",
        "### Per-subject 120 s slope sharpness",
        "",
        "| Subject | Proxy | Pre slope / s | Post slope / s | Standardized absolute slope change |",
        "|---|---|---:|---:|---:|",
    ])
    for row in sorted(sharpness_subject_rows, key=lambda row: (row["subject"], list(PROXY_MAP).index(row["proxy"]))):
        lines.append(
            f"| {row['subject']} | {row['proxy']} | "
            f"{fmt(row['pre_loc_120_slope_native_per_s'], 8)} | "
            f"{fmt(row['post_loc_120_slope_native_per_s'], 8)} | "
            f"{fmt(row['standardized_abs_slope_change_120s'])} |"
        )
    lines.extend([
        "",
        "| Sharpness paired comparison | n | Mean difference | dz | t | p |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    for row in group_rows:
        if row.get("row_type") in ("group_sharpness", "group_sharpness_ratio_paired"):
            lines.append(
                f"| {row['proxy'].replace('binding_composite_vs_', '')} | {row['n']} | "
                f"{fmt(row['mean_difference'])} | {fmt(row['dz'])} | {fmt(row['t'])} | {fmt(row['p'])} |"
            )
    lines.extend([
        "",
        "## Baseline comparison",
        "",
        "| Subject | W (s) | Proxy | First 120 s baseline | Baseline − pre-LOC (native / z) | Baseline − post-LOC (native / z) |",
        "|---|---:|---|---:|---:|---:|",
    ])
    for row in sorted(contrast_rows, key=lambda row: (row["subject"], int(row["window_width_s"]), list(PROXY_MAP).index(row["proxy"]))):
        lines.append(
            f"| {row['subject']} | {row['window_width_s']} | {row['proxy']} | "
            f"{fmt(row['baseline_mean'], 7)} | "
            f"{fmt(row['baseline_minus_pre_loc_native'], 7)} / {fmt(row['baseline_minus_pre_loc_standardized'])} | "
            f"{fmt(row['baseline_minus_post_loc_native'], 7)} / {fmt(row['baseline_minus_post_loc_standardized'])} |"
        )
    lines.extend([
        "",
        "### Per-subject native LOC-drop sharpness ratio",
        "",
        "| Subject | Proxy | 30 s LOC drop | 120 s LOC drop | 30 s / 120 s |",
        "|---|---|---:|---:|---:|",
    ])
    for row in sorted(
        [row for row in subject_rows if row.get("row_type") == "subject_ratio"],
        key=lambda row: (row["subject"], list(PROXY_MAP).index(row["proxy"])),
    ):
        lines.append(
            f"| {row['subject']} | {row['proxy']} | {fmt(row['loc_drop_30s_native'], 7)} | "
            f"{fmt(row['loc_drop_120s_native'], 7)} | {fmt(row.get('native_loc_ratio_30s_over_120s'))} |"
        )
    lines.extend([
        "",
        "## Subject processing errors",
        "",
    ])
    if failures:
        lines.extend(f"- {subject}: `{error}`" for subject, error in sorted(failures.items()))
    else:
        lines.append("None.")
    eligible = {row["subject"] for row in contrast_rows}
    loc_means = {
        width: [float(row["loc_drop_standardized"]) for row in contrast_rows
                if int(row["window_width_s"]) == width and row["proxy"] == "binding_composite"]
    for width in WIDTHS
    }
    roc_means = {
        width: [float(row["roc_recovery_standardized"]) for row in contrast_rows
                if int(row["window_width_s"]) == width and row["proxy"] == "binding_composite"]
    for width in WIDTHS
    }
    loc_pairs = [
        row for row in group_rows
        if row.get("row_type") == "group_paired" and row.get("contrast") == "LOC_drop"
    ]
    stronger_binding = all(
        len([row for row in loc_pairs if int(row["window_width_s"]) == width]) == len(COMPLEXITY_PROXIES)
        and all(
            float(row["mean_difference"]) > 0
            for row in loc_pairs if int(row["window_width_s"]) == width
        )
        for width in WIDTHS
    )
    sharpness_pairs = [
        row for row in group_rows if row.get("row_type") == "group_sharpness"
    ]
    ratio_pairs = [
        row for row in group_rows if row.get("row_type") == "group_sharpness_ratio_paired"
    ]
    sharpness_holds = (
        len(sharpness_pairs) == len(COMPLEXITY_PROXIES)
        and all(float(row["mean_difference"]) > 0 for row in sharpness_pairs)
    )
    ratio_holds = (
        len(ratio_pairs) == len(COMPLEXITY_PROXIES)
        and all(float(row["mean_difference"]) > 0 for row in ratio_pairs)
    )
    prediction = (
        bool(eligible)
        and all(np.mean(loc_means[width]) > 0 and np.mean(roc_means[width]) > 0 for width in WIDTHS)
        and stronger_binding
        and sharpness_holds
        and ratio_holds
    )
    lines.extend([
        "",
        "## Verdict",
        "",
        (
            "The preregistered directional and paired-magnitude criteria are met."
            if prediction
            else "The prediction is **not supported as a whole** under the specified direction, magnitude, recovery, and sharpness criteria. The criterion requires positive mean binding LOC pre−post and ROC post−pre contrasts at both widths; larger absolute LOC binding contrasts than each complexity proxy at both widths; and larger standardized slope-change and 30 s/120 s ratio than each complexity proxy. See the group tables; small n and proxy definitions limit inference."
        ),
        "",
        "## What would have counted against the hypothesis",
        "",
        "Evidence against the prediction includes a non-positive group LOC pre−post contrast for binding (under the specified formula), non-positive ROC recovery, binding change magnitude not exceeding complexity proxies, no binding-vs-complexity paired difference, or a smaller 30 s than 120 s contrast/less slope change than complexity. The formula pre−post means the expected sign for a drop in a higher-is-more-binding proxy is positive, despite the prompt’s parenthetical calling it negative.",
        "",
    ])
    REPORT.write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--subject", choices=SUBJECTS, required=True)
    args = parser.parse_args()
    try:
        summary = subject_analysis(args.subject)
        update_subject_rows(summary)
        print(
            f"{args.subject}: LOC={summary['loc_onset_s']:.3f}s ROC={summary['roc_onset_s']:.3f}s; "
            f"usable EEG={summary['usable_channel_count']}/{summary['total_eeg_channels']}; "
            f"saved {len(summary['windows'])} anchored rows"
        )
    except Exception as error:
        retained = [
            row for row in csv_rows(GROUP_CSV)
            if row.get("row_type") in ("subject", "subject_sharpness", "subject_ratio", "error")
            and row.get("subject") != args.subject
        ]
        retained.append({
            "row_type": "error",
            "subject": args.subject,
            "error": f"{type(error).__name__}: {error}",
        })
        write_csv(GROUP_CSV, retained)
        print(f"{args.subject}: ERROR recorded: {type(error).__name__}: {error}")
    stored = csv_rows(GROUP_CSV)
    failures = {
        row["subject"]: row.get("error", "")
        for row in stored if row.get("row_type") == "error"
    }
    all_subjects, group_rows = group_results()
    errors = [row for row in stored if row.get("row_type") == "error"]
    write_csv(GROUP_CSV, all_subjects + group_rows + errors)
    render_report(all_subjects, group_rows, failures)


if __name__ == "__main__":
    main()
