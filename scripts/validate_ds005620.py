import argparse
import csv
import json
from pathlib import Path

import mne


def validate(dataset_dir: Path, subject: str, recording: str) -> None:
    eeg_dir = dataset_dir / f"sub-{subject}" / "eeg"
    stem = f"sub-{subject}_task-sed_acq-tms_{recording}_eeg"
    vhdr = eeg_dir / f"{stem}.vhdr"
    events_path = eeg_dir / f"sub-{subject}_task-sed_acq-tms_{recording}_events.tsv"
    json_path = eeg_dir / f"sub-{subject}_task-sed_acq-tms_{recording}_eeg.json"

    for path in (vhdr, events_path, json_path):
        if not path.is_file():
            raise FileNotFoundError(path)

    raw = mne.io.read_raw_brainvision(vhdr, preload=False, verbose="ERROR")
    raw.get_data(start=0, stop=1)

    with json_path.open(encoding="utf-8") as f:
        sidecar = json.load(f)

    r128 = []
    with events_path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row["trial_type"] == "Response/R128":
                r128.append((float(row["onset"]), int(row["sample"])))

    sfreq = raw.info["sfreq"]
    channel_count = len(raw.ch_names)

    assert channel_count == sidecar["EEGChannelCount"] == 64
    assert sfreq == sidecar["SamplingFrequency"] == 5000.0
    assert r128

    for onset, sample in r128:
        if abs(sample - round(onset * sfreq)) > 1:
            raise AssertionError(
                f"Inconsistent R128 timing: onset={onset}, sample={sample}"
            )

    print(f"MNE {mne.__version__}")
    print(f"Recording: {vhdr}")
    print(f"Channels: {channel_count}")
    print(f"Sampling frequency: {sfreq:.1f} Hz")
    print(f"Samples: {raw.n_times}")
    print(f"Duration: {raw.n_times / sfreq:.3f} s")
    print(f"Response/R128 events: {len(r128)}")
    print(f"First R128: onset={r128[0][0]:.4f} s, sample={r128[0][1]}")
    print(f"Last R128: onset={r128[-1][0]:.4f} s, sample={r128[-1][1]}")
    print("GATE=PASS")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate the ds005620 BrainVision load gate"
    )
    parser.add_argument("dataset_dir", type=Path)
    parser.add_argument("--subject", default="1036")
    parser.add_argument("--recording", default="run-1")
    args = parser.parse_args()
    validate(args.dataset_dir, args.subject, args.recording)


if __name__ == "__main__":
    main()
