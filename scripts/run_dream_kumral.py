#!/usr/bin/env python3
"""Analyze accessible Kumral DREAM EEG records without downloading the full archive."""

import csv
import io
import math
import tempfile
import urllib.request
import zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from threading import Lock, local

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mne
import numpy as np
from scipy.stats import ttest_rel

from run_ds004541_sharp import logdet, window_metrics


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "dream_kumral"
ARCHIVE_URL = (
    "https://freidata.uni-freiburg.de/api/records/31mg4-mfq53/files/"
    "Kumral%20et%20al.,%202023.zip/content"
)
ARCHIVE_SIZE = 46588397863
WINDOWS_CSV = ROOT / "dream_windows.csv"
GROUP_CSV = ROOT / "dream_group.csv"
REPORT = ROOT / "DREAM_REPORT.md"
SUBWINDOW_SECONDS = 4
TARGET_SFREQ = 500
LINE_HZ = 50
END_BUFFER_SECONDS = 1.5
PRIMARY_WINDOW_SECONDS = 120
SECONDARY_WINDOW_SECONDS = 30
GATE_RATIO = 10
BAD_FLAT_FLOOR_V2 = 1e-24
QUALITY_GATE_SCOPE = "conditioned_terminal_123s"
HIGH_PASS_HZ = 0.5
LOW_PASS_HZ = 45
EMBED_M = 10
EMBED_TAU = 10
class RemoteRange(io.RawIOBase):
    """Seekable, block-cached reader for a public HTTP range-enabled ZIP."""

    def __init__(self, url, size, block_size=16 * 1024 * 1024):
        self.url = url
        self.size = size
        self.block_size = block_size
        self.position = 0
        self.cache_start = -1
        self.cache = b""

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=io.SEEK_SET):
        if whence == io.SEEK_SET:
            self.position = offset
        elif whence == io.SEEK_CUR:
            self.position += offset
        elif whence == io.SEEK_END:
            self.position = self.size + offset
        else:
            raise ValueError(f"Unknown seek mode: {whence}")
        if self.position < 0:
            raise ValueError("Negative seek position")
        return self.position

    def read(self, size=-1):
        if size is None or size < 0:
            size = self.size - self.position
        size = min(size, self.size - self.position)
        output = bytearray()
        while size:
            if not (
                self.cache_start <= self.position < self.cache_start + len(self.cache)
            ):
                self.cache_start = (
                    self.position // self.block_size
                ) * self.block_size
                end = min(self.size, self.cache_start + self.block_size) - 1
                request = urllib.request.Request(
                    self.url,
                    headers={
                        "Range": f"bytes={self.cache_start}-{end}",
                        "Accept-Encoding": "identity",
                        "User-Agent": "Mozilla/5.0",
                    },
                )
                with urllib.request.urlopen(request, timeout=90) as response:
                    if response.status != 206:
                        raise OSError(
                            f"Expected HTTP 206 for byte range, got {response.status}"
                        )
                    self.cache = response.read()
            offset = self.position - self.cache_start
            count = min(size, len(self.cache) - offset)
            if count <= 0:
                raise OSError("HTTP range response did not contain requested offset")
            output.extend(self.cache[offset : offset + count])
            self.position += count
            size -= count
        return bytes(output)


def read_csv_member(archive, suffix):
    name = next(name for name in archive.namelist() if name.endswith(suffix))
    with archive.open(name) as stream:
        return list(csv.DictReader(io.TextIOWrapper(stream, encoding="utf-8-sig")))


_ARCHIVE_WORKER = local()
_ARCHIVE_LOCK = Lock()
_WORKER_ARCHIVES = []


def initialize_archive_worker():
    archive = zipfile.ZipFile(RemoteRange(ARCHIVE_URL, ARCHIVE_SIZE))
    _ARCHIVE_WORKER.archive = archive
    _ARCHIVE_WORKER.names = archive.namelist()
    with _ARCHIVE_LOCK:
        _WORKER_ARCHIVES.append(archive)


def process_archive_record(number, record):
    archive = _ARCHIVE_WORKER.archive
    member = next(
        (
            name
            for name in _ARCHIVE_WORKER.names
            if name.endswith("/Data/PSG/" + record["Filename"])
            or name.endswith("/Data/PSG/" + Path(record["Filename"]).name)
        ),
        None,
    )
    if member is None:
        return number, record, [], None, f"{record['Filename']}: missing from archive"
    temp_path = None
    try:
        with archive.open(member) as source, tempfile.NamedTemporaryFile(
            prefix="kumral_", suffix=".edf", delete=False
        ) as target:
            temp_path = Path(target.name)
            while True:
                block = source.read(8 * 1024 * 1024)
                if not block:
                    break
                target.write(block)
        subject_rows, gate = analyze_record(temp_path, record)
        return number, record, expand_long_rows(subject_rows), gate, None
    except Exception as error:
        return (
            number,
            record,
            [],
            None,
            f"{record['Filename']}: {type(error).__name__}: {error}",
        )
    finally:
        if temp_path:
            temp_path.unlink(missing_ok=True)


def anatomical_split(names):
    montage = mne.channels.make_standard_montage("colin27_1020")
    positions = montage.get_positions()["ch_pos"]
    lookup = {name.casefold(): xyz for name, xyz in positions.items()}
    left, right = [], []
    for index, name in enumerate(names):
        xyz = lookup.get(name.casefold())
        if xyz is None or abs(float(xyz[0])) < 1e-6:
            continue
        (left if xyz[0] < 0 else right).append(index)
    return left, right


def partition_score(data, left, right):
    if not left or not right:
        return float("nan")
    centered = data - data.mean(axis=1, keepdims=True)
    scale = centered.std(axis=1, keepdims=True)
    standardized = np.divide(
        centered, scale, out=np.zeros_like(centered), where=scale > 0
    )
    covariance = standardized @ standardized.T / standardized.shape[1]
    return 0.5 * (
        logdet(covariance[np.ix_(left, left)])
        + logdet(covariance[np.ix_(right, right)])
        - logdet(covariance[np.ix_(left + right, left + right)])
    )


def window_proxies(data, names, sample_rate, anatomical_indices):
    result = window_metrics(data, names, sample_rate)
    signal_variance = float(np.mean(np.var(data, axis=1)))
    result["artifact_window_variance_v2"] = signal_variance
    result["ar5_prediction_error"] = (
        float(result["ar5_prediction_error_v2"]) / signal_variance
        if signal_variance > 0
        else float("nan")
    )
    result["partition_irreducibility_anatomical"] = partition_score(
        data, *anatomical_indices
    )
    standardized = data - data.mean(axis=1, keepdims=True)
    scales = standardized.std(axis=1, keepdims=True)
    standardized = np.divide(
        standardized, scales, out=np.zeros_like(standardized), where=scales > 0
    )
    correlation = standardized @ standardized.T / standardized.shape[1]
    upper = np.triu_indices(len(names), 1)
    result["global_synchrony"] = float(np.mean(np.abs(correlation[upper])))
    eigenvalues = np.maximum(np.linalg.eigvalsh(correlation), 0)
    total = float(eigenvalues.sum())
    result["global_pc1_variance"] = (
        float(eigenvalues[-1] / total) if total > 0 else float("nan")
    )
    return result


def analyze_record(edf_path, record):
    raw = None
    tail = None
    try:
        raw = mne.io.read_raw_edf(edf_path, preload=False, verbose="ERROR")
        names = list(raw.ch_names)
        if float(raw.info["sfreq"]) != 1000.0:
            raise ValueError(f"Expected 1000 Hz, found {raw.info['sfreq']}")
        duration = raw.n_times / raw.info["sfreq"]
        crop_start = max(0.0, duration - (PRIMARY_WINDOW_SECONDS + 3.0))
        first_sample = int(round(crop_start * raw.info["sfreq"]))
        tail_data = raw.get_data(start=first_sample, stop=raw.n_times)
        tail = mne.io.RawArray(
            tail_data,
            raw.info.copy(),
            first_samp=first_sample,
            verbose="ERROR",
        )
        raw.close()
        raw = None
        tail.notch_filter(freqs=[LINE_HZ], picks=names, verbose="ERROR")
        tail.filter(l_freq=HIGH_PASS_HZ, h_freq=None, picks=names, verbose="ERROR")
        tail._data -= tail._data.mean(axis=1, keepdims=True)
        variances = tail._data.var(axis=1)
        median_variance = float(np.median(variances))
        flat = variances <= max(BAD_FLAT_FLOOR_V2, median_variance * 1e-12)
        excessive = variances > GATE_RATIO * median_variance
        usable_names = [
            name
            for name, keep in zip(names, ~(flat | excessive))
            if keep
        ]
        subject = record["Subject ID"]
        filename = record["Filename"]
        category = record["Experience"]
        result_rows = []
        gate = {
            "filename": filename,
            "subject": subject,
            "experience_code": category,
            "duration_s": duration,
            "channels_total": len(names),
            "channels_usable": len(usable_names),
            "channels_flat": int(flat.sum()),
            "channels_high_variance": int(excessive.sum()),
            "median_conditioned_variance_v2": median_variance,
            "window_end_s": duration - END_BUFFER_SECONDS,
            "quality_gate_scope": QUALITY_GATE_SCOPE,
        }
        if len(usable_names) < 32:
            return result_rows, gate
        tail.pick(usable_names)
        anatomical_indices = anatomical_split(usable_names)
        for reference in ("common_average", "Cz"):
            if reference == "Cz" and "Cz" not in usable_names:
                continue
            conditioned = tail.copy()
            if reference == "common_average":
                conditioned.set_eeg_reference(
                    ref_channels=usable_names, projection=False, verbose="ERROR"
                )
            else:
                conditioned.set_eeg_reference(
                    ref_channels=["Cz"], projection=False, verbose="ERROR"
                )
            conditioned.resample(TARGET_SFREQ, npad="auto", verbose="ERROR")
            conditioned.filter(
                l_freq=HIGH_PASS_HZ,
                h_freq=LOW_PASS_HZ,
                picks=usable_names,
                verbose="ERROR",
            )
            data = conditioned.get_data()
            for width in (PRIMARY_WINDOW_SECONDS, SECONDARY_WINDOW_SECONDS):
                begin_time = (
                    duration - width - END_BUFFER_SECONDS - crop_start
                )
                begin = int(round(begin_time * TARGET_SFREQ))
                stop = begin + width * TARGET_SFREQ
                signal = data[:, begin:stop]
                for segment_seconds in (4, 10):
                    count = signal.shape[1] // (segment_seconds * TARGET_SFREQ)
                    for index in range(count):
                        start = index * segment_seconds * TARGET_SFREQ
                        end = start + segment_seconds * TARGET_SFREQ
                        segment = signal[:, start:end]
                        metrics = window_proxies(
                            segment,
                            usable_names,
                            TARGET_SFREQ,
                            anatomical_indices,
                        )
                        result_rows.append(
                            {
                                **gate,
                                "reference": reference,
                                "window_s": width,
                                "subwindow_s": segment_seconds,
                                "subwindow_index": index,
                                "proxy": "",
                                "value": "",
                                **{
                                    f"metric_{key}": value
                                    for key, value in metrics.items()
                                },
                            }
                        )
            conditioned.close()
        tail.close()
        return result_rows, gate
    finally:
        if raw is not None:
            raw.close()
        if tail is not None:
            tail.close()


def write_rows(path, rows):
    if not rows:
        return
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def expand_long_rows(rows):
    output = []
    for row in rows:
        for key, value in row.items():
            if not key.startswith("metric_"):
                continue
            output.append(
                {
                    "filename": row["filename"],
                    "subject": row["subject"],
                    "category": {
                        "2": "experience",
                        "1": "without_recall",
                        "0": "no_experience",
                    }.get(row["experience_code"], "other"),
                    "reference": row["reference"],
                    "window_s": row["window_s"],
                    "subwindow_s": row["subwindow_s"],
                    "subwindow_index": row["subwindow_index"],
                    "proxy": key.removeprefix("metric_"),
                    "value": value,
                    "channels_total": row["channels_total"],
                    "channels_usable": row["channels_usable"],
                    "channels_flat": row["channels_flat"],
                    "channels_high_variance": row["channels_high_variance"],
                    "window_end_s": row["window_end_s"],
                    "median_conditioned_variance_v2": row[
                        "median_conditioned_variance_v2"
                    ],
                    "quality_gate_scope": row["quality_gate_scope"],
                    "artifact_window_variance_v2": row[
                        "metric_artifact_window_variance_v2"
                    ],
                }
            )
    return output


def append_rows(path, rows):
    if not rows:
        return
    fields = list(rows[0])
    new_file = not path.exists()
    with path.open("a", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        if new_file:
            writer.writeheader()
        writer.writerows(rows)


def load_checkpoint(path):
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    grouped = defaultdict(list)
    for row in rows:
        if row.get("quality_gate_scope") != QUALITY_GATE_SCOPE:
            continue
        grouped[row["filename"]].append(row)
    complete = []
    for filename_rows in grouped.values():
        references = {row["reference"] for row in filename_rows}
        expected = 12 * 52 * len(references)
        if len(filename_rows) == expected:
            complete.extend(filename_rows)
    for row in complete:
        for key in ("window_s", "subwindow_s", "subwindow_index", "channels_total",
                    "channels_usable", "channels_flat", "channels_high_variance"):
            row[key] = int(row[key])
        for key in ("value", "window_end_s", "median_conditioned_variance_v2"):
            row[key] = float(row[key])
    artifact_by_window = defaultdict(dict)
    for row in complete:
        key = (
            row["filename"],
            row["reference"],
            row["window_s"],
            row["subwindow_s"],
            row["subwindow_index"],
        )
        if row.get("artifact_window_variance_v2") not in (None, ""):
            artifact_by_window[key]["direct"] = float(
                row["artifact_window_variance_v2"]
            )
        if row["proxy"] in ("ar5_prediction_error", "ar5_prediction_error_v2"):
            artifact_by_window[key][row["proxy"]] = float(row["value"])
    for row in complete:
        key = (
            row["filename"],
            row["reference"],
            row["window_s"],
            row["subwindow_s"],
            row["subwindow_index"],
        )
        measures = artifact_by_window[key]
        variance = measures.get("direct")
        if variance is None:
            normalized = measures.get("ar5_prediction_error")
            residual = measures.get("ar5_prediction_error_v2")
            variance = (
                residual / normalized
                if normalized is not None
                and residual is not None
                and math.isfinite(normalized)
                and math.isfinite(residual)
                and normalized > 0
                else float("nan")
            )
        row["artifact_window_variance_v2"] = variance
    return complete


def correlation(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    valid = np.isfinite(x) & np.isfinite(y)
    if valid.sum() < 3 or np.std(x[valid]) == 0 or np.std(y[valid]) == 0:
        return float("nan")
    return float(np.corrcoef(x[valid], y[valid])[0, 1])


def invariance_results(rows):
    output = []
    proxies = sorted({row["proxy"] for row in rows})
    for proxy in proxies:
        references = defaultdict(dict)
        lengths = defaultdict(lambda: defaultdict(list))
        for row in rows:
            if (
                row["proxy"] != proxy
                or row["window_s"] != PRIMARY_WINDOW_SECONDS
            ):
                continue
            if row["subwindow_s"] == 4:
                if row["reference"] in ("common_average", "Cz"):
                    references[(row["filename"], row["subwindow_index"])][row["reference"]] = float(row["value"])
            if row["reference"] != "common_average":
                continue
            lengths[(row["filename"], row["subwindow_s"])][
                row["subwindow_s"]
            ].append(float(row["value"]))
        reference_pairs = [
            pair for pair in references.values()
            if "common_average" in pair and "Cz" in pair
        ]
        reference_r = correlation(
            [pair["common_average"] for pair in reference_pairs],
            [pair["Cz"] for pair in reference_pairs],
        )
        values_4s = {}
        values_10s = {}
        for (filename, seconds), by_length in lengths.items():
            if seconds == 4:
                values_4s[filename] = float(np.nanmean(by_length[4]))
            elif seconds == 10:
                values_10s[filename] = float(np.nanmean(by_length[10]))
        shared = sorted(set(values_4s) & set(values_10s))
        output.append(
            {
                "proxy": proxy,
                "reference_r": reference_r,
                "window_4s_vs_10s_r": correlation(
                    [values_4s[name] for name in shared],
                    [values_10s[name] for name in shared],
                ),
                "n_reference_pairs": len(reference_pairs),
                "n_window_pairs": len(shared),
            }
        )
    split_pairs = defaultdict(dict)
    for row in rows:
        if (
            row["proxy"] == "partition_irreducibility"
            and row["reference"] == "common_average"
            and row["window_s"] == PRIMARY_WINDOW_SECONDS
            and row["subwindow_s"] == 4
        ):
            split_pairs[(row["filename"], row["subwindow_index"])][
                "odd_even"
            ] = float(row["value"])
    for row in rows:
        if (
            row["proxy"] == "partition_irreducibility_anatomical"
            and row["reference"] == "common_average"
            and row["window_s"] == PRIMARY_WINDOW_SECONDS
            and row["subwindow_s"] == 4
        ):
            split_pairs[(row["filename"], row["subwindow_index"])][
                "anatomical"
            ] = float(row["value"])
    split_complete = [
        pair for pair in split_pairs.values()
        if "odd_even" in pair and "anatomical" in pair
    ]
    split_r = correlation(
        [pair["odd_even"] for pair in split_complete],
        [pair["anatomical"] for pair in split_complete],
    )
    return output, split_r, len(split_complete)


def paired_stats(rows, value_field, width):
    proxies = sorted({row["proxy"] for row in rows if row["window_s"] == width})
    output = []
    for proxy in proxies:
        by_subject = defaultdict(lambda: defaultdict(list))
        for row in rows:
            if row["proxy"] == proxy and row["window_s"] == width:
                by_subject[row["subject"]][row["category"]].append(
                    float(row[value_field])
                )
        paired = [
            (np.mean(categories["experience"]), np.mean(categories["no_experience"]))
            for categories in by_subject.values()
            if categories["experience"] and categories["no_experience"]
        ]
        experiences = np.asarray([pair[0] for pair in paired])
        no_experiences = np.asarray([pair[1] for pair in paired])
        if len(paired) >= 2:
            test = ttest_rel(experiences, no_experiences)
            differences = experiences - no_experiences
            dz = (
                float(np.mean(differences) / np.std(differences, ddof=1))
                if np.std(differences, ddof=1) > 0
                else float("nan")
            )
        else:
            test = None
            dz = float("nan")
        category_values = {
            category: [
                float(row[value_field])
                for row in rows
                if row["proxy"] == proxy
                and row["window_s"] == width
                and row["category"] == category
            ]
            for category in ("experience", "no_experience", "without_recall")
        }
        output.append(
            {
                "proxy": proxy,
                "window_s": width,
                "n_experience": len(category_values["experience"]),
                "n_no_experience": len(category_values["no_experience"]),
                "n_without_recall": len(category_values["without_recall"]),
                "n_paired_subjects": len(paired),
                "experience_mean": float(np.mean(category_values["experience"]))
                if category_values["experience"]
                else float("nan"),
                "experience_sd": float(np.std(category_values["experience"], ddof=1))
                if len(category_values["experience"]) > 1
                else float("nan"),
                "no_experience_mean": float(np.mean(category_values["no_experience"]))
                if category_values["no_experience"]
                else float("nan"),
                "no_experience_sd": float(np.std(category_values["no_experience"], ddof=1))
                if len(category_values["no_experience"]) > 1
                else float("nan"),
                "paired_experience_minus_no_experience": float(np.mean(experiences - no_experiences))
                if len(paired)
                else float("nan"),
                "paired_dz": dz,
                "paired_t": float(test.statistic) if test else float("nan"),
                "paired_p": float(test.pvalue) if test else float("nan"),
            }
        )
    return output


def create_category_figure(awakening_rows):
    binding = (
        "participation_ratio",
        "top5_variance_fraction",
        "ar5_prediction_error",
        "partition_irreducibility",
        "partition_irreducibility_anatomical",
    )
    complexity = (
        "permutation_entropy_n5",
        "spectral_entropy_0_5_45",
    )
    by_proxy_subject_category = defaultdict(list)
    for row in awakening_rows:
        if row["window_s"] == PRIMARY_WINDOW_SECONDS:
            by_proxy_subject_category[
                (row["proxy"], row["subject"], row["category"])
            ].append(float(row["value"]))
    subject_means = defaultdict(dict)
    for (proxy, subject, category), values in by_proxy_subject_category.items():
        subject_means[proxy][(subject, category)] = float(np.mean(values))

    fig, axes = plt.subplots(1, 2, figsize=(15, 6), sharey=True)
    categories = ("experience", "no_experience")
    labels = ("Experience", "No experience")
    for ax, title, proxies in zip(
        axes, ("Binding candidates", "Complexity candidates"), (binding, complexity)
    ):
        for proxy in proxies:
            observed = subject_means.get(proxy, {})
            valid = np.asarray(list(observed.values()), dtype=float)
            valid = valid[np.isfinite(valid)]
            if not len(valid):
                continue
            scale = float(np.std(valid, ddof=1)) if len(valid) > 1 else 0
            if scale <= 0:
                continue
            center = float(np.mean(valid))
            means, errors = [], []
            for category in categories:
                values = np.asarray(
                    [
                        value
                        for (_, observed_category), value in observed.items()
                        if observed_category == category and math.isfinite(value)
                    ],
                    dtype=float,
                )
                standardized = (values - center) / scale
                means.append(float(np.mean(standardized)) if len(values) else float("nan"))
                errors.append(
                    1.96 * float(np.std(standardized, ddof=1)) / math.sqrt(len(values))
                    if len(values) > 1
                    else 0.0
                )
            ax.errorbar(
                (0, 1),
                means,
                yerr=errors,
                marker="o",
                linewidth=1.2,
                capsize=3,
                label=proxy,
            )
        ax.axhline(0, color="black", linewidth=0.7, alpha=0.5)
        ax.set_xticks((0, 1), labels)
        ax.set_title(title)
        ax.grid(axis="y", alpha=0.25)
        ax.legend(fontsize=7, loc="best")
    axes[0].set_ylabel("Proxy value (within-proxy SD units)")
    fig.suptitle(
        "Kumral Set 19: invariance-passing proxy means by category, 120 s windows"
    )
    fig.tight_layout()
    fig.savefig(ROOT / "dream_categories.png", dpi=160)
    plt.close(fig)


def create_example_trace():
    edf_path = DATA / "Sub-004_task_sleep-awak004.edf"
    raw = mne.io.read_raw_edf(edf_path, preload=False, verbose="ERROR")
    names = list(raw.ch_names)
    if float(raw.info["sfreq"]) != 1000.0:
        raise ValueError(f"Expected 1000 Hz, found {raw.info['sfreq']}")
    duration = raw.n_times / raw.info["sfreq"]
    crop_start = max(0.0, duration - (PRIMARY_WINDOW_SECONDS + 3.0))
    start = int(round(crop_start * raw.info["sfreq"]))
    tail_data = raw.get_data(start=start, stop=raw.n_times)
    tail = mne.io.RawArray(
        tail_data,
        raw.info.copy(),
        first_samp=start,
        verbose="ERROR",
    )
    raw.close()
    tail.notch_filter(freqs=[LINE_HZ], picks=names, verbose="ERROR")
    tail.filter(l_freq=HIGH_PASS_HZ, h_freq=None, picks=names, verbose="ERROR")
    tail._data -= tail._data.mean(axis=1, keepdims=True)
    variances = tail._data.var(axis=1)
    median_variance = float(np.median(variances))
    bad = (variances <= max(BAD_FLAT_FLOOR_V2, median_variance * 1e-12)) | (
        variances > GATE_RATIO * median_variance
    )
    usable_names = [name for name, keep in zip(names, ~bad) if keep]
    if len(usable_names) < 32:
        raise ValueError("Pilot trace failed the 32-channel quality gate")
    tail.pick(usable_names)
    tail.set_eeg_reference(
        ref_channels=usable_names, projection=False, verbose="ERROR"
    )
    tail.resample(TARGET_SFREQ, npad="auto", verbose="ERROR")
    tail.filter(
        l_freq=HIGH_PASS_HZ,
        h_freq=LOW_PASS_HZ,
        picks=usable_names,
        verbose="ERROR",
    )
    data = tail.get_data()
    relative_start = duration - PRIMARY_WINDOW_SECONDS - END_BUFFER_SECONDS - crop_start
    begin = int(round(relative_start * TARGET_SFREQ))
    segment = data[0, begin : begin + PRIMARY_WINDOW_SECONDS * TARGET_SFREQ]
    channel = usable_names[0]
    times = np.arange(len(segment)) / TARGET_SFREQ - PRIMARY_WINDOW_SECONDS
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.plot(times, segment * 1e6, linewidth=0.45)
    ax.set_xlabel("Seconds before approximate awakening (file-end aligned)")
    ax.set_ylabel("Common-average EEG (µV)")
    ax.set_title(
        f"Example pre-awakening trace: Sub-004 awakening 4, {channel}; "
        "file end used as awakening proxy"
    )
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(ROOT / "dream_example_trace.png", dpi=160)
    plt.close(fig)
    tail.close()


def artifact_awakening_rows(long_rows, records):
    by_record_width = defaultdict(list)
    for row in long_rows:
        if (
            row["proxy"] == "ar5_prediction_error"
            and row["reference"] == "common_average"
            and row["subwindow_s"] == 4
        ):
            by_record_width[(row["filename"], row["window_s"])].append(
                float(row["artifact_window_variance_v2"])
            )
    record_lookup = {row["Filename"]: row for row in records}
    output = []
    for (filename, width), values in by_record_width.items():
        source = record_lookup[filename]
        category = {
            "2": "experience",
            "1": "without_recall",
            "0": "no_experience",
        }.get(source["Experience"], "other")
        output.append(
            {
                "filename": filename,
                "subject": source["Subject ID"],
                "category": category,
                "proxy": "artifact_window_variance_v2",
                "window_s": width,
                "value": float(np.mean(values)),
            }
        )
    return output


def main():
    record_path = DATA / "Records.csv"
    if not record_path.is_file():
        raise FileNotFoundError(f"Missing local metadata: {record_path}")
    with record_path.open(encoding="utf-8-sig", newline="") as stream:
        records = list(csv.DictReader(stream))
    long_rows = load_checkpoint(WINDOWS_CSV)
    completed_files = {row["filename"] for row in long_rows}
    gates_by_filename = {}
    category_to_code = {
        "experience": "2",
        "without_recall": "1",
        "no_experience": "0",
    }
    for row in long_rows:
        gates_by_filename.setdefault(
            row["filename"],
            {
                "filename": row["filename"],
                "subject": row["subject"],
                "experience_code": category_to_code[row["category"]],
                "channels_total": row["channels_total"],
                "channels_usable": row["channels_usable"],
                "channels_flat": row["channels_flat"],
                "channels_high_variance": row["channels_high_variance"],
                "median_conditioned_variance_v2": row[
                    "median_conditioned_variance_v2"
                ],
            },
        )
    gates = list(gates_by_filename.values())
    errors = []
    below_gate_subjects = {
        gate["subject"] for gate in gates if gate["channels_usable"] < 32
    }
    if WINDOWS_CSV.exists() and long_rows:
        write_rows(WINDOWS_CSV, long_rows)
    elif WINDOWS_CSV.exists():
        WINDOWS_CSV.unlink()
    pending = []
    for number, record in enumerate(records, 1):
        if record["Filename"] in completed_files:
            print(
                f"{number}/{len(records)} {record['Filename']}: "
                "already complete; using saved checkpoint",
                flush=True,
            )
        else:
            pending.append((number, record))
    try:
        with ThreadPoolExecutor(
            max_workers=2, initializer=initialize_archive_worker
        ) as executor:
            futures = {
                executor.submit(process_archive_record, number, record): (
                    number,
                    record,
                )
                for number, record in pending
            }
            for future in as_completed(futures):
                number, record = futures[future]
                try:
                    number, record, record_long_rows, gate, error = future.result()
                except Exception as exception:
                    errors.append(
                        f"{record['Filename']}: {type(exception).__name__}: {exception}"
                    )
                    continue
                if error:
                    errors.append(error)
                    print(f"{number}/{len(records)} {error}", flush=True)
                    continue
                if gate is None:
                    continue
                gates.append(gate)
                long_rows.extend(record_long_rows)
                append_rows(WINDOWS_CSV, record_long_rows)
                if record_long_rows:
                    completed_files.add(record["Filename"])
                if gate["channels_usable"] < 32:
                    below_gate_subjects.add(gate["subject"])
                print(
                    f"{number}/{len(records)} {record['Filename']}: "
                    f"{gate['channels_usable']}/{gate['channels_total']} usable, "
                    f"{len(record_long_rows)} proxy rows",
                    flush=True,
                )
                if len(below_gate_subjects) > 2:
                    errors.append(
                        "Quality gate stop: more than two subjects had fewer than "
                        "32 usable channels"
                    )
                    for other in futures:
                        if other is not future:
                            other.cancel()
                    break
    finally:
        for archive in _WORKER_ARCHIVES:
            archive.close()

    invariance, split_r, split_n = invariance_results(long_rows)
    invariance_by_proxy = {row["proxy"]: row for row in invariance}
    group_rows = []
    all_awakening_rows = []
    for width in (PRIMARY_WINDOW_SECONDS, SECONDARY_WINDOW_SECONDS):
        by_record_proxy = defaultdict(list)
        for row in long_rows:
            if (
                row["reference"] == "common_average"
                and row["window_s"] == width
                and row["subwindow_s"] == 4
            ):
                by_record_proxy[(row["filename"], row["proxy"])].append(
                    float(row["value"])
                )
        awakening_rows = []
        record_lookup = {r["Filename"]: r for r in records}
        for (filename, proxy), values in by_record_proxy.items():
            source = record_lookup[filename]
            category = {
                "2": "experience",
                "1": "without_recall",
                "0": "no_experience",
            }.get(source["Experience"], "other")
            awakening_rows.append(
                {
                    "filename": filename,
                    "subject": source["Subject ID"],
                    "category": category,
                    "proxy": proxy,
                    "window_s": width,
                    "value": float(np.mean(values)),
                }
            )
        all_awakening_rows.extend(awakening_rows)
        summary_rows = paired_stats(awakening_rows, "value", width)
        for row in summary_rows:
            row["result_level"] = "group_paired"
            invariant = invariance_by_proxy.get(row["proxy"], {})
            reference_ok = (
                math.isfinite(invariant.get("reference_r", float("nan")))
                and invariant["reference_r"] >= 0.7
            )
            window_ok = (
                math.isfinite(invariant.get("window_4s_vs_10s_r", float("nan")))
                and invariant["window_4s_vs_10s_r"] >= 0.7
            )
            split_ok = (
                split_r >= 0.7
                if row["proxy"] in (
                    "partition_irreducibility",
                    "partition_irreducibility_anatomical",
                )
                else True
            )
            row["invariance_status"] = (
                "pass" if reference_ok and window_ok and split_ok else "exploratory"
            )
        group_rows.extend(summary_rows)
        subject_categories = defaultdict(list)
        for row in awakening_rows:
            subject_categories[
                (row["subject"], row["category"], row["proxy"])
            ].append(row["value"])
        for (subject, category, proxy), values in subject_categories.items():
            invariant = invariance_by_proxy.get(proxy, {})
            reference_ok = (
                math.isfinite(invariant.get("reference_r", float("nan")))
                and invariant["reference_r"] >= 0.7
            )
            window_ok = (
                math.isfinite(invariant.get("window_4s_vs_10s_r", float("nan")))
                and invariant["window_4s_vs_10s_r"] >= 0.7
            )
            split_ok = (
                split_r >= 0.7
                if proxy in (
                    "partition_irreducibility",
                    "partition_irreducibility_anatomical",
                )
                else True
            )
            group_rows.append(
                {
                    "result_level": "subject_category",
                    "invariance_status": (
                        "pass" if reference_ok and window_ok and split_ok else "exploratory"
                    ),
                    "subject": subject,
                    "category": category,
                    "proxy": proxy,
                    "window_s": width,
                    "n_awakenings": len(values),
                    "mean_value": float(np.mean(values)),
                    "sd_value": float(np.std(values, ddof=1))
                    if len(values) > 1
                    else float("nan"),
                }
            )
    artifact_rows = artifact_awakening_rows(long_rows, records)
    for width in (PRIMARY_WINDOW_SECONDS, SECONDARY_WINDOW_SECONDS):
        summaries = paired_stats(artifact_rows, "value", width)
        for row in summaries:
            row["result_level"] = "artifact_group_paired"
        group_rows.extend(summaries)
        by_subject_category = defaultdict(list)
        for row in artifact_rows:
            if row["window_s"] == width:
                by_subject_category[(row["subject"], row["category"])].append(
                    row["value"]
                )
        for (subject, category), values in by_subject_category.items():
            group_rows.append(
                {
                    "result_level": "artifact_subject_category",
                    "proxy": "artifact_window_variance_v2",
                    "window_s": width,
                    "subject": subject,
                    "category": category,
                    "n_awakenings": len(values),
                    "mean_value": float(np.mean(values)),
                    "sd_value": float(np.std(values, ddof=1))
                    if len(values) > 1
                    else float("nan"),
                }
            )
    write_rows(GROUP_CSV, group_rows)
    create_category_figure(all_awakening_rows)
    create_example_trace()

    lines = [
        "# DREAM Kumral fallback analysis",
        "",
        "## Status and scope",
        "",
        "This analysis uses the accessible Kumral et al. 2023 DREAM Set 19 archive, not Tononi. "
        "The full 46.6 GB archive was not stored locally; at most two EDF members were fetched "
        "concurrently using HTTP byte ranges and deleted after processing.",
        "The category labels had been read during the access audit before this feature extraction. "
        "Therefore the processing was not fully label-blind; the features themselves were computed "
        "without selecting parameters by category.",
        "",
        "## Parameters fixed before proxy computation",
        "",
        f"- Source rate 1000 Hz; notch {LINE_HZ} Hz; high-pass {HIGH_PASS_HZ} Hz; resample {TARGET_SFREQ} Hz; "
        f"band-pass {HIGH_PASS_HZ}–{LOW_PASS_HZ} Hz.",
        f"- Gate after notch/high-pass/demean, estimated on the terminal 123 s needed for the "
        f"anchored windows: flat variance <= max({BAD_FLAT_FLOOR_V2} V², "
        "1e-12 × median) or variance > 10× median; report counts per awakening.",
        f"- Use the terminal 120 s and terminal 30 s windows, each ending {END_BUFFER_SECONDS} s before "
        "the EDF file end, as an approximation only. The dataset does not provide exact awakening onset "
        "timestamps in Records.csv.",
        "- Non-overlapping subwindows: 30×4 s in a complete 120 s window; 7×4 s and 3×10 s "
        "in the 30 s secondary window (the latter uses 30 s, with a final incomplete segment discarded).",
        f"- Delay embedding m={EMBED_M}, tau={EMBED_TAU} samples at 500 Hz; AR(5) error normalized by "
        "mean channel variance. Individual metrics only; no binding composite.",
        "- References: common-average and Cz, using the same quality-gated channel set. If Cz is excluded, "
        "the Cz variant is unavailable for that record.",
        "- Anatomical split: standard 10-20 montage coordinates where channel names match; x<0 left, "
        "x>0 right, midline/unknown channels excluded. The parity split is also computed by the established proxy.",
        "- Global synchrony: mean absolute off-diagonal channel correlation. Global PC1: first eigenvalue "
        "fraction of standardized channel covariance.",
        "- Primary inference: subject-level paired Experience vs No experience tests, two-sided paired t-test "
        "and Cohen dz; per-awakening proxy means are equally weighted within subject.",
        "",
        "## Data limitations",
        "",
        "- Records.csv has 66 records and 19 subjects; categories are 0 No experience, 1 Experience without "
        "recall, 2 Experience. The actual table contains codes 0 and 2 only. The dataset description says "
        "the files end before awakening but up to 60 s may be missing due to sleep-stage scoring. The "
        "requested exact 1.5 s end buffer cannot be verified.",
        "- Perception/Thought 0–5 ratings and an awake/eyes-open reference are absent. The 30-training/9-test "
        "classifier is impossible with 19 subjects. No-recall category count is zero in this dataset.",
        "- F1's comparison to a genuinely unbound/wake state, F3's wake sensitivity check, and F6 replication "
        "are not estimable in this dataset alone.",
        "",
        "## Quality gate",
        "",
        "| Subject | Records | Usable channels (range) | Below 32-channel threshold |",
        "|---|---:|---:|---:|",
    ]
    gate_by_subject = defaultdict(list)
    for gate in gates:
        gate_by_subject[gate["subject"]].append(gate)
    for subject in sorted(gate_by_subject):
        items = gate_by_subject[subject]
        counts = [item["channels_usable"] for item in items]
        lines.append(
            f"| {subject} | {len(items)} | {min(counts)}–{max(counts)} | "
            f"{sum(count < 32 for count in counts)} |"
        )
    lines.extend(["", "## Paired Experience vs No experience results", ""])
    lines.extend(
        [
            "| Window (s) | Proxy | Paired subjects | Experience mean (SD) | No-experience mean (SD) | "
            "Experience − no-experience | dz | t | p | Invariance |",
            "|---:|---|---:|---:|---:|---:|---:|---:|---:|---|",
        ]
    )
    for row in group_rows:
        if row.get("result_level") != "group_paired":
            continue

        def fmt(key):
            try:
                value = float(row[key])
                return f"{value:.5g}" if math.isfinite(value) else "NA"
            except (TypeError, ValueError):
                return "NA"

        lines.append(
            f"| {row['window_s']} | {row['proxy']} | {row['n_paired_subjects']} | "
            f"{fmt('experience_mean')} ({fmt('experience_sd')}) | "
            f"{fmt('no_experience_mean')} ({fmt('no_experience_sd')}) | "
            f"{fmt('paired_experience_minus_no_experience')} | {fmt('paired_dz')} | "
            f"{fmt('paired_t')} | {fmt('paired_p')} | {row['invariance_status']} |"
        )
    lines.extend(
        [
            "",
            "Subject/category awakening-level means and SDs are included in dream_group.csv "
            "with `result_level=subject_category`; paired group tests use "
            "`result_level=group_paired`.",
        ]
    )
    primary_rows = [
        row for row in group_rows
        if row.get("result_level") == "group_paired"
        and row["window_s"] == PRIMARY_WINDOW_SECONDS
        and row["invariance_status"] == "pass"
    ]
    binding_names = {
        "participation_ratio",
        "top5_variance_fraction",
        "ar5_prediction_error",
        "partition_irreducibility",
        "partition_irreducibility_anatomical",
        "global_synchrony",
        "global_pc1_variance",
    }
    complexity_names = {
        "lempel_ziv",
        "permutation_entropy_n5",
        "spectral_entropy_0_5_45",
        "integrated_information_proxy",
    }
    binding_significant = [
        row for row in primary_rows
        if row["proxy"] in binding_names and row["paired_p"] < 0.05
    ]
    complexity_significant = [
        row for row in primary_rows
        if row["proxy"] in complexity_names and row["paired_p"] < 0.05
    ]

    def named_effects(rows):
        return "; ".join(
            f"{row['proxy']}: Experience−No-experience="
            f"{row['paired_experience_minus_no_experience']:.5g}, "
            f"p={row['paired_p']:.5g}"
            for row in rows
        ) or "none"

    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "At 120 s, nominal uncorrected paired tests among invariance-passing binding candidates "
            f"with p<0.05: {named_effects(binding_significant)}.",
            "Among invariance-passing complexity proxies with p<0.05: "
            f"{named_effects(complexity_significant)}.",
            "This does not establish P1: a nonsignificant difference is not an equivalence or "
            "non-inferiority test, and no awake/genuinely-unbound reference is present. The "
            "invariance-passing binding measures are not directionally uniform; significant "
            "effects do not justify treating binding as one validated scalar. Complexity-category "
            "effects are not significant on the invariance-passing measures, which does not establish "
            "that complexity tracks report. P3 cannot be tested because Perception/Thought ratings "
            "are absent. Overall, this fallback dataset does not provide decisive support for the "
            "binding–folding dissociation; it yields mixed proxy-specific associations, not a robust "
            "demonstration of preserved binding without experience.",
            "P-values are nominal and uncorrected across the multiple proxies and windows.",
        ]
    )
    lines.extend(
        [
            "",
            "## Invariance and confound checks",
            "",
            "A proxy is marked `pass` for the main interpretation only if its common-average/Cz "
            "and 4 s/10 s correlations are each >=0.7; partition proxies also require odd/even vs "
            "anatomical r>=0.7. The 0.7 screen is the task's reference-dependence cutoff applied "
            "consistently across the other invariance dimensions. Failed measures remain reported as exploratory.",
        ]
    )
    lines.extend(
        [
            "| Proxy | Common-average vs Cz r | 4 s vs 10 s mean r | Paired windows (ref/length) |",
            "|---|---:|---:|---:|",
        ]
    )
    for row in invariance:
        lines.append(
            f"| {row['proxy']} | {row['reference_r']:.5g} | "
            f"{row['window_4s_vs_10s_r']:.5g} | "
            f"{row['n_reference_pairs']}/{row['n_window_pairs']} |"
        )
    lines.extend(
        [
            "",
            f"Odd/even vs anatomical partition correlation: r={split_r:.5g} "
            f"across {split_n} paired 4 s windows.",
            "",
            "Median conditioned channel variance by category (artifact proxy, not a motion measure):",
            "",
            "| Category | n | Mean variance (V²) | SD |",
            "|---|---:|---:|---:|",
        ]
    )
    artifact_by_category = defaultdict(list)
    artifact_by_subject_category = defaultdict(list)
    for gate in gates:
        category = {
            "2": "experience",
            "1": "without_recall",
            "0": "no_experience",
        }.get(gate["experience_code"], "other")
        artifact_by_category[category].append(
            float(gate["median_conditioned_variance_v2"])
        )
        artifact_by_subject_category[(gate["subject"], category)].append(
            float(gate["median_conditioned_variance_v2"])
        )
    for category in ("experience", "no_experience", "without_recall"):
        vals = artifact_by_category[category]
        mean = float(np.mean(vals)) if vals else float("nan")
        sd = float(np.std(vals, ddof=1)) if len(vals) > 1 else float("nan")
        lines.append(
            f"| {category} | {len(vals)} | {mean:.5g} | "
            f"{sd:.5g}" if math.isfinite(sd)
            else f"| {category} | {len(vals)} | {mean:.5g} | NA |"
        )
    artifact_paired = [
        (
            float(np.mean(artifact_by_subject_category[(subject, "experience")])),
            float(np.mean(artifact_by_subject_category[(subject, "no_experience")])),
        )
        for subject in sorted({subject for subject, _ in artifact_by_subject_category})
        if artifact_by_subject_category[(subject, "experience")]
        and artifact_by_subject_category[(subject, "no_experience")]
    ]
    if len(artifact_paired) >= 2:
        artifact_test = ttest_rel(
            [pair[0] for pair in artifact_paired],
            [pair[1] for pair in artifact_paired],
        )
        artifact_comparison = (
            f"Subject-paired Experience−No-experience median variance difference: "
            f"{np.mean([p[0] - p[1] for p in artifact_paired]):.5g} V² "
            f"(n={len(artifact_paired)}, t={artifact_test.statistic:.5g}, "
            f"p={artifact_test.pvalue:.5g}; unadjusted)."
        )
    else:
        artifact_comparison = "No paired subject-level artifact comparison could be computed."
    lines.extend(
        [
            "",
            artifact_comparison,
            "",
            "Per-subwindow artifact index (mean channel variance in each conditioned 4 s window), "
            "aggregated to awakening before subject-paired tests:",
            "",
            "| Window (s) | Experience mean (SD) | No-experience mean (SD) | Paired difference | n subjects | t | p |",
            "|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for row in group_rows:
        if row.get("result_level") != "artifact_group_paired":
            continue
        lines.append(
            f"| {row['window_s']} | {row['experience_mean']:.5g} "
            f"({row['experience_sd']:.5g}) | "
            f"{row['no_experience_mean']:.5g} ({row['no_experience_sd']:.5g}) | "
            f"{row['paired_experience_minus_no_experience']:.5g} | "
            f"{row['n_paired_subjects']} | {row['paired_t']:.5g} | "
            f"{row['paired_p']:.5g} |"
        )
    lines.extend(
        [
            "",
            "Channel-quality gate counts and retained-channel variance are available per record in "
            "dream_windows.csv. Excluded channels are defined by the pre-specified flat/>10× median "
            "variance rule. The label field was known before computation, so these checks are not fully blinded.",
            "",
            "## Falsifier status",
            "",
            "- F1: not testable against a genuinely unbound/wake reference; within-sleep category contrast reported.",
            "- F2: compare binding and complexity category effects in the group table; this is descriptive.",
            "- F3: not testable; no awake EEG reference.",
            "- F4: check the direction of each paired Experience − No-experience effect; positive means higher Experience.",
            "- F5: channel variance is a coarse artifact proxy, not a motion measure; compare the category means and paired test above. This cannot rule out motion/artifact confounding.",
            "- F6: not testable; Tononi raw EEG was inaccessible and Aamodt/Zhang EEG endpoints returned 403.",
            "",
            "## Processing errors",
            "",
        ]
    )
    lines.extend([f"- {error}" for error in errors] if errors else ["None."])
    lines.extend(
        [
            "",
            "## Outputs",
            "",
            "- `dream_windows.csv`: per-awakening, per-subwindow, per-proxy values, gate counts, and per-window variance.",
            "- `dream_group.csv`: subject/category awakening-level means and paired group contrasts for both widths.",
            "- `dream_example_trace.png`: one common-average tail trace; exact awakening time is unavailable.",
            "- `dream_categories.png`: within-proxy standardized category means for binding and complexity candidates.",
            "- Perception/Thought scatter not generated: those ratings are absent from this dataset.",
        ]
    )
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(
        f"Completed {len(gates)}/{len(records)} records; "
        f"{len(long_rows)} window-proxy rows; errors={len(errors)}",
        flush=True,
    )


if __name__ == "__main__":
    main()
