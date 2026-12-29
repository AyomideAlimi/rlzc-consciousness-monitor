#!/usr/bin/env python3
"""Download the public Tononi serial-awakening files with size verification."""

import concurrent.futures
import json
import subprocess
from pathlib import Path


ROOT = Path("/tmp/dream_replication/tononi")
MANIFEST = ROOT / "article.json"
METADATA_URL = "https://api.figshare.com/v2/articles/18282836"


def load_manifest():
    if not MANIFEST.exists():
        result = subprocess.run(
            ["curl", "-fsSL", "--max-time", "60", METADATA_URL],
            check=True,
            capture_output=True,
            text=True,
        )
        MANIFEST.write_text(result.stdout, encoding="utf-8")
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def download_file(file_info):
    destination = ROOT / file_info["name"]
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() and destination.stat().st_size == file_info["size"]:
        return file_info["name"], "present", file_info["size"]
    temporary = destination.with_suffix(destination.suffix + ".part")
    temporary.unlink(missing_ok=True)
    result = subprocess.run(
        [
            "curl",
            "-fLsS",
            "--retry",
            "1",
            "--connect-timeout",
            "30",
            "--max-time",
            "240",
            "--output",
            str(temporary),
            "--write-out",
            "%{http_code}",
            file_info["download_url"],
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode:
        temporary.unlink(missing_ok=True)
        return file_info["name"], f"curl exit {result.returncode}: {result.stderr.strip()}", 0
    status = result.stdout.strip()
    size = temporary.stat().st_size if temporary.exists() else 0
    if status not in ("200", "206") or size != file_info["size"]:
        temporary.unlink(missing_ok=True)
        return file_info["name"], f"HTTP {status}, size {size}/{file_info['size']}", size
    temporary.replace(destination)
    return file_info["name"], "downloaded", size


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    files = load_manifest()["files"]
    selected = [
        item
        for item in files
        if item["name"].lower().endswith(".edf")
        or item["name"].lower() in ("records.csv", "additionaldata.csv")
        or item["name"].lower().endswith((".sfp", ".xlsx"))
    ]
    failures = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(download_file, item) for item in selected]
        for index, future in enumerate(concurrent.futures.as_completed(futures), 1):
            name, status, size = future.result()
            print(f"{index}/{len(selected)} {name} {status} {size}", flush=True)
            if status not in ("downloaded", "present"):
                failures.append((name, status))
    print(f"Finished {len(selected)} files; failures={len(failures)}", flush=True)
    if failures:
        print("Failures:", failures, flush=True)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
