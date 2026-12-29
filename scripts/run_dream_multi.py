#!/usr/bin/env python3
"""Run the pre-specified DREAM report-category analysis across accessible cohorts."""

import csv
import io
import json
import math
import os
import re
import tempfile
import zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mne
import numpy as np
from scipy.stats import pearsonr, ttest_rel
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from run_ds004541_sharp import logdet, window_metrics


ROOT = Path(__file__).resolve().parents[1]
SCRATCH = Path("/tmp/dream_replication")
TONONI = SCRATCH / "tononi"
DATASETS = (
    "tononi",
    "aamodt_evening",
    "aamodt_morning",
    "zhang_wamsley",
)
ARCHIVES = {
    "aamodt_evening": SCRATCH / "aamodt_evening" / "Aamodt_evening_sleep.zip",
    "aamodt_morning": SCRATCH / "aamodt_morning" / "Aamodt_morning_sleep.zip",
    "zhang_wamsley": SCRATCH / "zhang_wamsley" / "Zhang_Wamsley_2019.zip",
}
WINDOW_CSV = ROOT / "dream_multi_windows.csv"
GROUP_CSV = ROOT / "dream_multi_group.csv"
REPORT = ROOT / "DREAM_MULTI_REPORT.md"
CHECKPOINT_CSV = ROOT / "dream_multi_checkpoint.csv"
LINE_HZ = 50
HIGH_PASS = 0.5
LOW_PASS = 45
TARGET_SFREQ = 500
END_BUFFER = 1.5
WINDOW_WIDTHS = (120, 30)
SEGMENT_LENGTHS = {
    "tononi": (4, 10),
    "aamodt_evening": (4,),
    "aamodt_morning": (4,),
    "zhang_wamsley": (4,),
}
GATE_RATIO = 10
FLAT_FLOOR = 1e-24
MIN_WINDOW_FRACTION = 0.9


def load_csv_bytes(data):
    return list(csv.DictReader(io.TextIOWrapper(io.BytesIO(data), encoding="utf-8-sig")))


def read_dataset_records(dataset):
    if dataset == "tononi":
        with (TONONI / "Records.csv").open(encoding="utf-8-sig", newline="") as stream:
            records = list(csv.DictReader(stream))
        with (TONONI / "AdditionalData.csv").open(
            encoding="utf-8-sig", newline=""
        ) as stream:
            ratings = {
                row["Filename"]: row
                for row in csv.DictReader(stream)
            }
        category_field = next(key for key in records[0] if key.startswith("Experience "))
        for row in records:
            row["Experience"] = row[category_field].strip()
            row.update(
                {
                    f"rating_{key}": value
                    for key, value in ratings.get(row["Filename"], {}).items()
                    if key not in ("Filename", "Case ID", "Subject ID")
                }
            )
        return records
    with zipfile.ZipFile(ARCHIVES[dataset]) as archive:
        record_name = next(name for name in archive.namelist() if name.endswith("/Records.csv"))
        with archive.open(record_name) as stream:
            return load_csv_bytes(stream.read())


def category_name(value):
    return {
        "0": "no_experience",
        "1": "without_recall",
        "2": "experience",
        "-1": "ambiguous",
        "-2": "ambiguous",
        "-3": "ambiguous",
        "-4": "unknown",
    }.get(str(value).strip(), "unknown")


def read_tononi_coordinates():
    rows = (TONONI / "HydroCelGSN256v10.sfp").read_text(
        encoding="utf-8"
    ).splitlines()[1:]
    output = {}
    for row in rows:
        parts = row.split()
        if len(parts) == 4:
            try:
                output[parts[0].casefold()] = np.asarray(
                    [float(value) for value in parts[1:]], dtype=float
                )
            except ValueError:
                continue
    return output


def standard_name(name):
    value = name.strip()
    value = re.sub(r"^EEG\s+", "", value, flags=re.IGNORECASE)
    value = re.sub(r"-(REF|Ref|A1|A2)$", "", value, flags=re.IGNORECASE)
    return value.casefold()


def select_channels(raw, dataset):
    names = list(raw.ch_names)
    if dataset == "tononi":
        reference = next((name for name in names if name.casefold() == "cz"), None)
        eeg = [name for name in names if name != reference]
    elif dataset.startswith("aamodt"):
        eeg = [name for name in names if name.casefold().startswith("eeg ")]
        reference = next(
            (name for name in eeg if standard_name(name) == "cz"), None
        )
        eeg = [name for name in eeg if name != reference]
    else:
        eeg = [
            name for name in names
            if name.upper().endswith("-REF")
            and standard_name(name) not in ("a1", "a2")
        ]
        reference = next(
            (name for name in names if standard_name(name) == "cz"), None
        )
        eeg = [name for name in eeg if name != reference]
    if not eeg:
        raise ValueError(f"No EEG channels identified for {dataset}")
    return eeg, reference


def anatomical_indices(names, dataset):
    if dataset == "tononi":
        coordinates = read_tononi_coordinates()
        left, right = [], []
        for index, name in enumerate(names):
            position = coordinates.get(name.casefold())
            if position is None or abs(position[0]) < 1e-9:
                continue
            (left if position[0] < 0 else right).append(index)
        return left, right
    montage = mne.channels.make_standard_montage("colin27_1020")
    positions = {
        name.casefold(): xyz
        for name, xyz in montage.get_positions()["ch_pos"].items()
    }
    left, right = [], []
    for index, name in enumerate(names):
        position = positions.get(standard_name(name))
        if position is None or abs(float(position[0])) < 1e-6:
            continue
        (left if float(position[0]) < 0 else right).append(index)
    return left, right


def window_proxies(data, names, sample_rate, anatomy):
    result, correlation = window_metrics(
        data,
        names,
        sample_rate,
        return_covariance=True,
    )
    signal_variance = float(np.mean(np.var(data, axis=1)))
    result["artifact_window_variance_v2"] = signal_variance
    result["ar5_prediction_error"] = (
        float(result["ar5_prediction_error_v2"]) / signal_variance
        if signal_variance > 0
        else float("nan")
    )
    left, right = anatomy
    result["partition_irreducibility_anatomical"] = (
        0.5
        * (
            logdet(correlation[np.ix_(left, left)])
            + logdet(correlation[np.ix_(right, right)])
            - logdet(correlation[np.ix_(left + right, left + right)])
        )
        if left and right
        else float("nan")
    )
    upper = np.triu_indices(len(names), 1)
    result["global_synchrony"] = float(np.mean(np.abs(correlation[upper])))
    eigenvalues = np.maximum(np.linalg.eigvalsh(correlation), 0)
    total_variance = float(eigenvalues.sum())
    largest_eigenvalue = float(eigenvalues[-1])
    result["global_pc1_variance"] = (
        largest_eigenvalue / total_variance
        if total_variance > 0
        else float("nan")
    )
    return result


def load_record_file(dataset, record):
    filename = record["Filename"]
    if dataset == "tononi":
        path = TONONI / filename
        if not path.is_file():
            raise FileNotFoundError(path)
        return path, None
    archive_path = ARCHIVES[dataset]
    archive = zipfile.ZipFile(archive_path)
    member = next(
        (
            name for name in archive.namelist()
            if name.endswith("/Data/PSG/" + Path(filename).name)
        ),
        None,
    )
    if member is None:
        archive.close()
        raise FileNotFoundError(f"{filename} is absent from {archive_path}")
    temporary = tempfile.NamedTemporaryFile(
        prefix=f"{dataset}_", suffix=".edf", delete=False
    )
    temp_path = Path(temporary.name)
    try:
        with archive.open(member) as source, temporary:
            while True:
                block = source.read(8 * 1024 * 1024)
                if not block:
                    break
                temporary.write(block)
    finally:
        archive.close()
    return temp_path, temp_path


def process_record(dataset, record):
    path = None
    cleanup = None
    raw = None
    try:
        path, cleanup = load_record_file(dataset, record)
        raw = mne.io.read_raw_edf(path, preload=True, verbose="ERROR")
        eeg_names, reference_name = select_channels(raw, dataset)
        missing = set(eeg_names) - set(raw.ch_names)
        if missing:
            raise ValueError(f"EEG channels absent from EDF: {sorted(missing)}")
        raw.pick(eeg_names + ([reference_name] if reference_name else []))
        names = list(eeg_names)
        raw.notch_filter(freqs=[LINE_HZ], verbose="ERROR")
        raw.filter(l_freq=HIGH_PASS, h_freq=None, verbose="ERROR")
        raw._data -= raw._data.mean(axis=1, keepdims=True)
        all_data = raw.get_data()
        eeg_positions = [raw.ch_names.index(name) for name in eeg_names]
        eeg_data = all_data[eeg_positions]
        raw_names = list(raw.ch_names)
        reference_data = (
            all_data[raw_names.index(reference_name)]
            if reference_name
            else None
        )
        reference_variance = (
            float(np.var(reference_data)) if reference_data is not None else float("nan")
        )
        variance = eeg_data.var(axis=1)
        median_variance = float(np.median(variance))
        flat = variance <= max(FLAT_FLOOR, median_variance * 1e-12)
        high = variance > GATE_RATIO * median_variance
        usable = ~(flat | high)
        usable_names = [name for name, keep in zip(names, usable) if keep]
        usable_data = eeg_data[usable]
        if usable_data.shape[0] < 32:
            raise ValueError(
                f"Only {usable_data.shape[0]} channels passed the quality gate"
            )
        if reference_data is not None:
            if reference_variance <= max(FLAT_FLOOR, median_variance * 1e-12):
                reference_data = None
        anatomy = anatomical_indices(usable_names, dataset)
        synthetic_names = [str(index + 1) for index in range(len(usable_names))]
        source_rate = float(raw.info["sfreq"])
        duration = float(raw.n_times / source_rate)
        info = mne.create_info(
            usable_names,
            source_rate,
            ch_types=["eeg"] * len(usable_names),
        )
        references = {
            "common_average": usable_data
            - usable_data.mean(axis=0, keepdims=True)
        }
        if reference_data is not None:
            references["Cz"] = usable_data - reference_data[np.newaxis, :]
        output = []
        gate = {
            "channels_total": len(names),
            "channels_usable": len(usable_names),
            "channels_flat": int(flat.sum()),
            "channels_high_variance": int(high.sum()),
            "median_conditioned_variance_v2": median_variance,
            "reference_channel": reference_name or "",
            "reference_variance_v2": reference_variance,
            "reference_variant_available": reference_data is not None,
            "source_rate": source_rate,
            "duration_s": duration,
        }
        for reference, referenced_data in references.items():
            conditioned = mne.io.RawArray(
                referenced_data,
                info.copy(),
                verbose="ERROR",
            )
            conditioned.resample(TARGET_SFREQ, npad="auto", verbose="ERROR")
            conditioned.filter(
                l_freq=HIGH_PASS,
                h_freq=LOW_PASS,
                verbose="ERROR",
            )
            data = conditioned.get_data()
            rate = float(conditioned.info["sfreq"])
            for width in WINDOW_WIDTHS:
                end_s = max(0.0, duration - END_BUFFER)
                start_s = max(0.0, end_s - width)
                actual_duration = end_s - start_s
                begin = int(round(start_s * rate))
                stop = int(round(end_s * rate))
                window = data[:, begin:stop]
                for segment_seconds in SEGMENT_LENGTHS[dataset]:
                    segment_samples = segment_seconds * TARGET_SFREQ
                    count = window.shape[1] // segment_samples
                    for index in range(count):
                        segment = window[
                            :, index * segment_samples : (index + 1) * segment_samples
                        ]
                        values = window_proxies(
                            segment,
                            synthetic_names,
                            TARGET_SFREQ,
                            anatomy,
                        )
                        values["partition_irreducibility_odd_even"] = values[
                            "partition_irreducibility"
                        ]
                        row_base = {
                            "dataset": dataset,
                            "filename": record["Filename"],
                            "subject": record["Subject ID"],
                            "category": category_name(record.get("Experience", "")),
                            "experience_code": str(record.get("Experience", "")).strip(),
                            "reference": reference,
                            "requested_window_s": width,
                            "actual_window_s": actual_duration,
                            "window_usable_fraction": actual_duration / width,
                            "window_eligible_90pct": actual_duration
                            >= width * MIN_WINDOW_FRACTION,
                            "segment_s": segment_seconds,
                            "subwindow_index": index,
                            "n_subwindows": count,
                            "channels_total": len(names),
                            "channels_usable": len(usable_names),
                            "channels_flat": int(flat.sum()),
                            "channels_high_variance": int(high.sum()),
                            "median_conditioned_variance_v2": median_variance,
                            "artifact_window_variance_v2": values[
                                "artifact_window_variance_v2"
                            ],
                            "perception": record.get(
                                "rating_Perception (0: no perception, 5: maximum perception)",
                                "",
                            ),
                            "thought": record.get(
                                "rating_Thought (0:no thought, 5: maximum thought)",
                                "",
                            ),
                            "proportion_artifacts": record.get(
                                "Proportion artifacts", ""
                            ),
                        }
                        for proxy, value in values.items():
                            output.append(
                                {
                                    **row_base,
                                    "proxy": proxy,
                                    "value": value,
                                }
                            )
            conditioned.close()
        return output, gate, None
    except Exception as error:
        return [], None, f"{dataset}/{record.get('Filename')}: {type(error).__name__}: {error}"
    finally:
        if raw is not None:
            raw.close()
        if cleanup is not None:
            cleanup.unlink(missing_ok=True)


def write_rows(path, rows):
    if not rows:
        return
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def append_rows(path, rows):
    if not rows:
        return
    fields = list(rows[0])
    is_new = not path.exists()
    with path.open("a", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        if is_new:
            writer.writeheader()
        writer.writerows(rows)


def load_complete_checkpoint():
    if not WINDOW_CSV.exists():
        return []
    with WINDOW_CSV.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    by_record = defaultdict(list)
    for row in rows:
        by_record[(row["dataset"], row["filename"])].append(row)
    complete = []
    for record_rows in by_record.values():
        count_by_ref = defaultdict(set)
        for row in record_rows:
            count_by_ref[row["reference"]].add(
                (
                    row["requested_window_s"],
                    row["segment_s"],
                    row["subwindow_index"],
                    row["proxy"],
                )
            )
        if count_by_ref and min(map(len, count_by_ref.values())) >= 50:
            complete.extend(record_rows)
    return complete


def load_run_state():
    if not WINDOW_CSV.exists() or not CHECKPOINT_CSV.exists():
        WINDOW_CSV.unlink(missing_ok=True)
        CHECKPOINT_CSV.unlink(missing_ok=True)
        return [], {}

    with CHECKPOINT_CSV.open(encoding="utf-8", newline="") as stream:
        completed = {
            (row["dataset"], row["filename"]): json.loads(row["gate_json"])
            for row in csv.DictReader(stream)
        }
    descriptor, temporary_name = tempfile.mkstemp(
        prefix="dream_multi_resume_", suffix=".csv", dir=WINDOW_CSV.parent
    )
    os.close(descriptor)
    temporary_path = Path(temporary_name)
    with WINDOW_CSV.open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        with temporary_path.open("w", encoding="utf-8", newline="") as target:
            writer = csv.DictWriter(
                target, fieldnames=reader.fieldnames, lineterminator="\n"
            )
            writer.writeheader()
            raw_rows = []
            for row in reader:
                if (row["dataset"], row["filename"]) in completed:
                    writer.writerow(row)
                    raw_rows.append(row)
    os.replace(temporary_path, WINDOW_CSV)
    return raw_rows, completed


def correlate(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    valid = np.isfinite(x) & np.isfinite(y)
    if valid.sum() < 3 or np.std(x[valid]) == 0 or np.std(y[valid]) == 0:
        return float("nan")
    return float(pearsonr(x[valid], y[valid]).statistic)


def is_eligible(row):
    return row["window_eligible_90pct"] in (True, "True", 1, "1")


def summarise_awakenings(rows):
    values = defaultdict(list)
    metadata = {}
    for row in rows:
        if int(row["segment_s"]) != 4:
            continue
        if row["reference"] != "common_average":
            continue
        if int(row["requested_window_s"]) not in (120, 30):
            continue
        key = (
            row["dataset"],
            row["filename"],
            row["subject"],
            row["category"],
            row["requested_window_s"],
            row["proxy"],
        )
        values[key].append(float(row["value"]))
        metadata[key] = row
    output = []
    for key, measurements in values.items():
        dataset, filename, subject, category, width, proxy = key
        details = metadata[key]
        output.append(
            {
                "dataset": dataset,
                "filename": filename,
                "subject": subject,
                "category": category,
                "requested_window_s": int(width),
                "proxy": proxy,
                "value": float(np.mean(measurements)),
                "n_subwindows": len(measurements),
                "actual_window_s": float(details["actual_window_s"]),
                "window_eligible_90pct": details["window_eligible_90pct"],
                "perception": details["perception"],
                "thought": details["thought"],
                "proportion_artifacts": details["proportion_artifacts"],
            }
        )
    return output


def paired_results(awakenings):
    output = []
    proxies = sorted({row["proxy"] for row in awakenings})
    for dataset in DATASETS:
        for width in (120, 30):
            for proxy in proxies:
                by_subject = defaultdict(lambda: defaultdict(list))
                eligible_rows = [
                    row for row in awakenings
                    if row["dataset"] == dataset
                    and row["requested_window_s"] == width
                    and row["proxy"] == proxy
                    and is_eligible(row)
                ]
                for row in eligible_rows:
                    if row["category"] in ("experience", "no_experience"):
                        by_subject[row["subject"]][row["category"]].append(
                            float(row["value"])
                        )
                paired = [
                    (
                        float(np.mean(group["experience"])),
                        float(np.mean(group["no_experience"])),
                    )
                    for group in by_subject.values()
                    if group["experience"] and group["no_experience"]
                ]
                exp = np.asarray([pair[0] for pair in paired])
                noexp = np.asarray([pair[1] for pair in paired])
                if len(paired) >= 2:
                    test = ttest_rel(exp, noexp)
                    diff = exp - noexp
                    sd_diff = float(np.std(diff, ddof=1))
                    dz = float(np.mean(diff) / sd_diff) if sd_diff > 0 else float("nan")
                    statistic, pvalue = float(test.statistic), float(test.pvalue)
                    difference = float(np.mean(diff))
                else:
                    statistic = pvalue = difference = dz = float("nan")
                selected = [
                    row["value"] for row in eligible_rows
                    if row["category"] == "experience"
                ]
                no_selected = [
                    row["value"] for row in eligible_rows
                    if row["category"] == "no_experience"
                ]
                if not (selected or no_selected):
                    continue
                output.append(
                    {
                        "result_level": "group_paired",
                        "dataset": dataset,
                        "requested_window_s": width,
                        "proxy": proxy,
                        "n_paired_subjects": len(paired),
                        "n_experience_awakenings": len(selected),
                        "n_no_experience_awakenings": len(no_selected),
                        "experience_mean": float(np.mean(selected))
                        if selected else float("nan"),
                        "experience_sd": float(np.std(selected, ddof=1))
                        if len(selected) > 1 else float("nan"),
                        "no_experience_mean": float(np.mean(no_selected))
                        if no_selected else float("nan"),
                        "no_experience_sd": float(np.std(no_selected, ddof=1))
                        if len(no_selected) > 1 else float("nan"),
                        "experience_minus_no_experience": difference,
                        "paired_dz": dz,
                        "paired_t": statistic,
                        "paired_p": pvalue,
                    }
                )
    return output


def invariance_results(rows):
    output = []
    proxies = sorted({row["proxy"] for row in rows})
    for dataset in DATASETS:
        for proxy in proxies:
            by_variant = defaultdict(dict)
            for row in rows:
                if (
                    row["dataset"] == dataset
                    and row["proxy"] == proxy
                    and int(row["requested_window_s"]) == 120
                    and int(row["segment_s"]) == 4
                ):
                    key = (row["filename"], row["subwindow_index"])
                    by_variant[key][row["reference"]] = float(row["value"])
            pairs = [
                values for values in by_variant.values()
                if "common_average" in values and "Cz" in values
            ]
            reference_r = correlate(
                [pair["common_average"] for pair in pairs],
                [pair["Cz"] for pair in pairs],
            )
            by_length = defaultdict(lambda: defaultdict(list))
            for row in rows:
                if (
                    row["dataset"] == dataset
                    and row["proxy"] == proxy
                    and row["reference"] == "common_average"
                    and int(row["requested_window_s"]) == 120
                ):
                    by_length[(row["filename"], row["segment_s"])][
                        row["segment_s"]
                    ].append(float(row["value"]))
            four, ten = {}, {}
            for (filename, seconds), measurements in by_length.items():
                average = float(np.nanmean(measurements[seconds]))
                if int(seconds) == 4:
                    four[filename] = average
                elif int(seconds) == 10:
                    ten[filename] = average
            shared = sorted(set(four) & set(ten))
            output.append(
                {
                    "dataset": dataset,
                    "proxy": proxy,
                    "reference_r": reference_r,
                    "n_reference_pairs": len(pairs),
                    "window_4s_vs_10s_r": correlate(
                        [four[name] for name in shared],
                        [ten[name] for name in shared],
                    ),
                    "n_window_pairs": len(shared),
                }
            )
    partition_pairs = defaultdict(dict)
    for row in rows:
        if (
            row["proxy"] in (
                "partition_irreducibility_odd_even",
                "partition_irreducibility_anatomical",
            )
            and row["reference"] == "common_average"
            and int(row["requested_window_s"]) == 120
            and int(row["segment_s"]) == 4
        ):
            partition_pairs[(row["dataset"], row["filename"], row["subwindow_index"])][
                row["proxy"]
            ] = float(row["value"])
    split_by_dataset = {}
    for dataset in DATASETS:
        pairs = [
            value for (ds, _, _), value in partition_pairs.items()
            if ds == dataset
            and "partition_irreducibility_odd_even" in value
            and "partition_irreducibility_anatomical" in value
        ]
        split_by_dataset[dataset] = (
            correlate(
                [pair["partition_irreducibility_odd_even"] for pair in pairs],
                [pair["partition_irreducibility_anatomical"] for pair in pairs],
            ),
            len(pairs),
        )
    return output, split_by_dataset


def tononi_classifier(awakenings, invariance, split_by_dataset):
    tononi_invariance = {
        row["proxy"]: row
        for row in invariance
        if row["dataset"] == "tononi"
    }
    split_r = split_by_dataset["tononi"][0]
    binding = (
        "participation_ratio",
        "top5_variance_fraction",
        "ar5_prediction_error",
        "partition_irreducibility_odd_even",
        "partition_irreducibility_anatomical",
        "global_synchrony",
        "global_pc1_variance",
    )
    complexity = (
        "lempel_ziv",
        "permutation_entropy_n5",
        "spectral_entropy_0_5_45",
        "integrated_information_proxy",
    )
    passing = set()
    for proxy, row in tononi_invariance.items():
        refs_ok = (
            row["n_reference_pairs"] == 0
            or (
                math.isfinite(row["reference_r"])
                and row["reference_r"] >= 0.7
            )
        )
        length_ok = (
            math.isfinite(row["window_4s_vs_10s_r"])
            and row["window_4s_vs_10s_r"] >= 0.7
        )
        split_ok = proxy not in (
            "partition_irreducibility_odd_even",
            "partition_irreducibility_anatomical",
        ) or (math.isfinite(split_r) and split_r >= 0.7)
        if refs_ok and length_ok and split_ok:
            passing.add(proxy)
    eligible_binding = [proxy for proxy in binding if proxy in passing]
    eligible_complexity = [proxy for proxy in complexity if proxy in passing]
    feature_rows = defaultdict(dict)
    for row in awakenings:
        if (
            row["dataset"] == "tononi"
            and row["requested_window_s"] == 120
            and is_eligible(row)
        ):
            feature_rows[row["filename"]][row["proxy"]] = row
    records = sorted(
        [
            (filename, next(iter(proxy_rows.values())))
            for filename, proxy_rows in feature_rows.items()
            if proxy_rows
            and next(iter(proxy_rows.values())).get("category")
            in ("experience", "no_experience")
        ],
        key=lambda item: (int(item[1]["subject"]), item[0]),
    )
    subjects = sorted({record["subject"] for _, record in records}, key=int)
    if len(subjects) < 39 or not eligible_binding or not eligible_complexity:
        return {
            "n_subjects": len(subjects),
            "n_binding_features": len(eligible_binding),
            "n_complexity_features": len(eligible_complexity),
            "binding_auc": float("nan"),
            "complexity_auc": float("nan"),
            "heldout_subjects": "",
            "training_subjects": len(subjects) - 9,
            "invariant_proxies": ",".join(sorted(passing)),
        }
    heldout = set(subjects[-9:])
    def fit_auc(proxies):
        train_x, train_y, test_x, test_y = [], [], [], []
        for filename, record in records:
            values = feature_rows[filename]
            vector = [float(values[proxy]["value"]) for proxy in proxies]
            label = 1 if record["category"] == "experience" else 0
            if record["subject"] in heldout:
                test_x.append(vector)
                test_y.append(label)
            else:
                train_x.append(vector)
                train_y.append(label)
        model = make_pipeline(
            StandardScaler(),
            LogisticRegression(max_iter=2000, random_state=0),
        )
        model.fit(np.asarray(train_x), np.asarray(train_y))
        probabilities = model.predict_proba(np.asarray(test_x))[:, 1]
        return float(roc_auc_score(test_y, probabilities))

    return {
        "n_subjects": len(subjects),
        "training_subjects": len(subjects) - len(heldout),
        "heldout_subjects": ",".join(sorted(heldout, key=int)),
        "n_binding_features": len(eligible_binding),
        "n_complexity_features": len(eligible_complexity),
        "binding_auc": fit_auc(eligible_binding),
        "complexity_auc": fit_auc(eligible_complexity),
        "invariant_proxies": ",".join(sorted(passing)),
    }


def subject_category_summaries(awakenings):
    grouped = defaultdict(list)
    for row in awakenings:
        grouped[
            (
                row["dataset"],
                row["requested_window_s"],
                row["subject"],
                row["category"],
                row["proxy"],
            )
        ].append(float(row["value"]))
    output = []
    for (dataset, width, subject, category, proxy), values in grouped.items():
        output.append(
            {
                "result_level": "subject_category",
                "dataset": dataset,
                "requested_window_s": width,
                "subject": subject,
                "category": category,
                "proxy": proxy,
                "n_awakenings": len(values),
                "mean_value": float(np.mean(values)),
                "sd_value": float(np.std(values, ddof=1))
                if len(values) > 1
                else float("nan"),
            }
        )
    return output


def tononi_rating_correlations(awakenings):
    output = []
    proxies = sorted({row["proxy"] for row in awakenings})
    for proxy in proxies:
        for rating in ("perception", "thought"):
            pairs_by_subject = defaultdict(list)
            for row in awakenings:
                if (
                    row["dataset"] == "tononi"
                    and row["requested_window_s"] == 120
                    and is_eligible(row)
                    and row["proxy"] == proxy
                    and row[rating] not in ("", "NA")
                ):
                    pairs_by_subject[row["subject"]].append(
                        (float(row["value"]), float(row[rating]))
                    )
            within = []
            pooled_x, pooled_y = [], []
            for subject, pairs in pairs_by_subject.items():
                x = [pair[0] for pair in pairs]
                y = [pair[1] for pair in pairs]
                pooled_x.extend(x)
                pooled_y.extend(y)
                if len(pairs) >= 3 and np.std(x) > 0 and np.std(y) > 0:
                    within.append(
                        (subject, float(pearsonr(x, y).statistic), len(pairs))
                    )
            pooled_r = pooled_p = float("nan")
            if len(pooled_x) >= 3 and np.std(pooled_x) > 0 and np.std(pooled_y) > 0:
                result = pearsonr(pooled_x, pooled_y)
                pooled_r, pooled_p = float(result.statistic), float(result.pvalue)
            output.append(
                {
                    "proxy": proxy,
                    "rating": rating,
                    "n": len(pooled_x),
                    "r": pooled_r,
                    "p": pooled_p,
                    "n_subjects_with_within_r": len(within),
                    "mean_within_subject_r": float(
                        np.mean([item[1] for item in within])
                    )
                    if within
                    else float("nan"),
                }
            )
            for subject, correlation, n in within:
                output.append(
                    {
                        "proxy": proxy,
                        "rating": rating,
                        "subject": subject,
                        "n": n,
                        "within_subject_r": correlation,
                    }
                )
    return output


def main():
    all_records = {}
    for dataset in DATASETS:
        records = read_dataset_records(dataset)
        all_records[dataset] = records
        counts = defaultdict(set)
        for row in records:
            counts[row["Subject ID"]].add(str(row.get("Experience", "")).strip())
        print(
            f"{dataset}: {len(records)} records, {len(counts)} subjects, "
            f"{sum({'0', '2'} <= values for values in counts.values())} subjects "
            "with both exact report categories",
            flush=True,
        )

    raw_rows, completed = load_run_state()
    gates = [
        {
            "dataset": dataset,
            "filename": record["Filename"],
            "subject": record["Subject ID"],
            "category": category_name(record.get("Experience", "")),
            **completed[(dataset, record["Filename"])],
        }
        for dataset, records in all_records.items()
        for record in records
        if (dataset, record["Filename"]) in completed
    ]
    errors = []
    done = len(completed)
    total = sum(len(records) for records in all_records.values())
    with threadpool_limits(limits=1), ThreadPoolExecutor(max_workers=2) as executor:
        futures = {}
        for dataset, records in all_records.items():
            for record in records:
                if (dataset, record["Filename"]) in completed:
                    continue
                futures[executor.submit(process_record, dataset, record)] = (
                    dataset,
                    record,
                )
        for future in as_completed(futures):
            dataset, record = futures[future]
            record_rows, gate, error = future.result()
            done += 1
            if error:
                errors.append(error)
                print(f"{done}/{total} ERROR {error}", flush=True)
                continue
            gates.append(
                {
                    "dataset": dataset,
                    "filename": record["Filename"],
                    "subject": record["Subject ID"],
                    "category": category_name(record.get("Experience", "")),
                    **gate,
                }
            )
            raw_rows.extend(record_rows)
            append_rows(WINDOW_CSV, record_rows)
            append_rows(
                CHECKPOINT_CSV,
                [
                    {
                        "dataset": dataset,
                        "filename": record["Filename"],
                        "gate_json": json.dumps(gate, sort_keys=True),
                    }
                ],
            )
            completed[(dataset, record["Filename"])] = gate
            print(
                f"{done}/{total} {dataset}/{record['Filename']} "
                f"{gate['channels_usable']}/{gate['channels_total']} usable, "
                f"{len(record_rows)} proxy rows",
                flush=True,
            )

    invariance, split_by_dataset = invariance_results(raw_rows)
    awakenings = summarise_awakenings(raw_rows)
    groups = paired_results(awakenings)
    classifier = tononi_classifier(awakenings, invariance, split_by_dataset)
    ratings = tononi_rating_correlations(awakenings)
    group_rows = list(groups)
    group_rows.extend(subject_category_summaries(awakenings))
    for row in ratings:
        level = (
            "rating_correlation"
            if "r" in row
            else "within_subject_rating_correlation"
        )
        group_rows.append({"result_level": level, **row})
    group_rows.append({"result_level": "heldout_classifier", **classifier})
    for dataset, (value, n) in split_by_dataset.items():
        group_rows.append(
            {
                "result_level": "partition_split_invariance",
                "dataset": dataset,
                "correlation": value,
                "n_subwindows": n,
            }
        )
    for item in invariance:
        group_rows.append({"result_level": "proxy_invariance", **item})
    for gate in gates:
        group_rows.append({"result_level": "channel_gate", **gate})
    write_rows(GROUP_CSV, group_rows)

    lines = [
        "# DREAM multi-cohort report-category analysis",
        "",
        "## Scope and acquisition",
        "",
        "All raw EEG was downloaded and processed inside this Codespace. Tononi is the primary rated cohort; "
        "Aamodt evening, Aamodt morning, and Zhang–Wamsley are separate replication cohorts. Kumral Set 19 "
        "is retained as the earlier fallback analysis in DREAM_REPORT.md, not pooled into these tests.",
        "",
        "| Dataset | DOI | Local source path | Records | Subjects |",
        "|---|---|---|---:|---:|",
        f"| Tononi Set 13 | 10.6084/m9.figshare.18282836.v5 | `{TONONI}` | "
        f"{len(all_records['tononi'])} | 39 |",
        f"| Aamodt evening Set 17 | 10.6084/m9.figshare.22085597.v1 | `{ARCHIVES['aamodt_evening']}` | "
        f"{len(all_records['aamodt_evening'])} | 27 |",
        f"| Aamodt morning Set 18 | 10.6084/m9.figshare.22085627.v1 | `{ARCHIVES['aamodt_morning']}` | "
        f"{len(all_records['aamodt_morning'])} | 16 |",
        f"| Zhang & Wamsley Set 1 | 10.6084/m9.figshare.22226692.v1 | `{ARCHIVES['zhang_wamsley']}` | "
        f"{len(all_records['zhang_wamsley'])} | 28 |",
        "",
        "The acquisition paths are temporary Codespace storage under `/tmp/dream_replication`; the analyzed "
        "CSV outputs are saved in the repository. Tononi’s EDFs, Records.csv, AdditionalData.csv, and "
        "HydroCelGSN256v10.sfp were downloaded individually and size-verified. Aamodt and Zhang–Wamsley "
        "ZIPs were downloaded at the API-reported full sizes; archive indexes, record counts, and sample EDFs "
        "were verified. Category metadata had already been read during prior access work, so this is not a "
        "label-blind analysis.",
        "",
        "## Fixed analysis settings and limits",
        "",
        f"- Notch {LINE_HZ} Hz; high-pass {HIGH_PASS} Hz; resample {TARGET_SFREQ} Hz; band-pass "
        f"{HIGH_PASS}–{LOW_PASS} Hz; demean after high-pass.",
        f"- Flat rule: variance <= max({FLAT_FLOOR} V², 1e-12 × median); high-variance rule: > "
        f"{GATE_RATIO}× median. Gate evaluated on each full recording before reference.",
        f"- Approximate awakening alignment: use the last window ending {END_BUFFER} s before the EDF file end. "
        "These datasets do not provide a common verified event onset in the EDF. Recordings shorter than a "
        "requested window are clipped, actual duration is in dream_multi_windows.csv, and the 120 s primary "
        "contrast requires at least 90% of the requested duration.",
        "- Common-average reference across usable scalp EEG channels and Cz reference when present; Cz is "
        "excluded from the scalp-channel set when used as the reference. Tononi channel Cz is the recorded "
        "reference; 256 numbered scalp channels are used for CAR.",
        "- Non-overlapping 4 s subwindows for all cohorts. Tononi also has 10 s subwindows for the 120 s "
        "window-length invariance check. 30 s windows use the complete 4 s segments (up to 28 s).",
        "- Binding proxies: participation ratio, top-five embedded variance, normalized and raw AR(5) error, "
        "odd/even and coordinate-based partition irreducibility, global synchrony, global PC1 variance. "
        "Complexity proxies: Lempel–Ziv, permutation entropy n=5, spectral entropy, integrated-information proxy.",
        "- Primary report-category comparison: subject-level paired Experience (2) vs No experience (0), "
        "two-sided paired t-test and dz. Ambiguous codes (-1 to -4) and without-recall (1) are not included "
        "in this binary primary contrast.",
        "- Invariance screen, fixed at r>=0.7: common-average vs Cz, 4 s vs 10 s at Tononi, and odd/even "
        "vs anatomical partition. Proxy correlations and passed/failed statuses are recorded in the group CSV.",
        "- No post-result parameter tuning. P-values are nominal and multiple proxy tests are reported; "
        "they are not family-wise corrected.",
        "",
        "## Report-category results",
        "",
        "| Dataset | Window | Proxy | Matched subjects | Experience mean (SD) | No-experience mean (SD) | Difference (Exp−NoExp) | dz | t | p |",
        "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in groups:
        if row.get("result_level") != "group_paired":
            continue
        def fmt(key):
            try:
                value = float(row[key])
                return f"{value:.5g}" if math.isfinite(value) else "NA"
            except (TypeError, ValueError):
                return "NA"
        lines.append(
            f"| {row['dataset']} | {row['requested_window_s']} | {row['proxy']} | "
            f"{row['n_paired_subjects']} | {fmt('experience_mean')} ({fmt('experience_sd')}) | "
            f"{fmt('no_experience_mean')} ({fmt('no_experience_sd')}) | "
            f"{fmt('experience_minus_no_experience')} | {fmt('paired_dz')} | "
            f"{fmt('paired_t')} | {fmt('paired_p')} |"
        )
    lines.extend(["", "## Tononi invariance results", ""])
    lines.extend(
        [
            "| Proxy | CAR vs Cz r | 4 s vs 10 s r | n refs | n widths |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    for row in invariance:
        if row["dataset"] != "tononi":
            continue
        lines.append(
            f"| {row['proxy']} | {row['reference_r']:.5g} | "
            f"{row['window_4s_vs_10s_r']:.5g} | {row['n_reference_pairs']} | "
            f"{row['n_window_pairs']} |"
        )
    lines.extend(
        [
            "",
            "Odd/even vs anatomical partition correlations:",
            "",
            "| Dataset | r | Paired subwindows |",
            "|---|---:|---:|",
        ]
    )
    for dataset, (value, count) in split_by_dataset.items():
        lines.append(f"| {dataset} | {value:.5g} | {count} |")
    lines.extend(
        [
            "",
            "## Tononi ratings and held-out validation",
            "",
            "| Proxy | Rating | n | Pearson r | p |",
            "|---|---|---:|---:|---:|",
        ]
    )
    for row in ratings:
        if "r" not in row:
            continue
        lines.append(
            f"| {row['proxy']} | {row['rating']} | {row['n']} | "
            f"{row['r']:.5g} | {row['p']:.5g} |"
        )
    lines.extend(
        [
            "",
            f"Subject-held-out classifier: training subjects={classifier['training_subjects']}; "
            f"held-out={classifier['heldout_subjects']}; binding features passing available "
            "invariance checks="
            f"{classifier['n_binding_features']}; invariant complexity features="
            f"{classifier['n_complexity_features']}; binding AUC={classifier['binding_auc']:.5g}; "
            f"complexity AUC={classifier['complexity_auc']:.5g}. This uses a fixed sorted-subject "
            "30/9 split, no record from held-out participants in training, and no tuning on held-out data.",
            "The Tononi EDF's separate Cz reference is constant (no signal variance), so its reference "
            "invariance check is unavailable; the fixed feature screen uses window-length and partition "
            "checks for Tononi and does not treat an unavailable reference check as a failure.",
            "",
            "## What these results can and cannot establish",
            "",
            "A No-experience report is not direct proof of absence of experience. A non-significant difference "
            "does not establish preservation; no equivalence/non-inferiority margin was specified. All Tononi "
            "records are N2, so the dataset has no awake/unbound baseline. Therefore the wake sensitivity test "
            "and F1’s genuine-unbound comparison remain unavailable. EEG variance is only a coarse artifact "
            "indicator, not a motion measure. Independent Aamodt and Zhang–Wamsley replication can test whether "
            "proxy/report associations recur, but it does not by itself establish the metaphysical framework or "
            "measure IIT Phi.",
            "",
            "## Channel gate and processing errors",
            "",
            f"Processed records with a quality-gate summary: {len(gates)}; per-record errors: {len(errors)}.",
            "",
        ]
    )
    for dataset in DATASETS:
        dataset_gates = [gate for gate in gates if gate["dataset"] == dataset]
        if dataset_gates:
            counts = [gate["channels_usable"] for gate in dataset_gates]
            failures = sum(count < 32 for count in counts)
            reference_count = sum(
                bool(gate["reference_variant_available"]) for gate in dataset_gates
            )
            lines.append(
                f"- {dataset}: {len(dataset_gates)} records; usable channels "
                f"{min(counts)}–{max(counts)}; <32 channels: {failures}; "
                f"usable recorded reference variants: {reference_count}."
            )
    lines.extend(["", "Errors:"])
    lines.extend([f"- {error}" for error in errors] if errors else ["- None."])
    lines.extend(
        [
            "",
            "## Output files",
            "",
            "- `dream_multi_windows.csv`: per-subwindow, per-proxy values with category, ratings, "
            "actual window length, channel gate, and artifact variance.",
            "- `dream_multi_group.csv`: paired group tests, invariance, rating correlations, classifier "
            "results, partition correlations, and channel-gate summaries.",
        ]
    )
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(
        f"Complete records={len(gates)}/{total}; rows={len(raw_rows)}; "
        f"awakenings={len(awakenings)}; errors={len(errors)}",
        flush=True,
    )


if __name__ == "__main__":
    main()
