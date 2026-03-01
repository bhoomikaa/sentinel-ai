"""
Auto-download real-world anomaly detection datasets.

Datasets:
- PSM (Pooled Server Metrics) from eBay
- SMD (Server Machine Dataset) from OmniAnomaly
- NAB (Numenta Anomaly Benchmark)
"""

import os
import zipfile
import shutil
import urllib.request
import hashlib
from pathlib import Path

BASE_DIR = Path(__file__).parent
RAW_DIR = BASE_DIR / "raw"

DATASETS = {
    "psm": {
        "url": "https://github.com/eBay/RANSynCoders/raw/main/data/PSM/train.csv",
        "files": {
            "train": "https://raw.githubusercontent.com/eBay/RANSynCoders/main/data/PSM/train.csv",
            "test": "https://raw.githubusercontent.com/eBay/RANSynCoders/main/data/PSM/test.csv",
            "test_label": "https://raw.githubusercontent.com/eBay/RANSynCoders/main/data/PSM/test_label.csv",
        },
        "description": "eBay Pooled Server Metrics — 25 dimensions of production server metrics with labeled anomalies",
    },
    "smd": {
        "url": "https://github.com/NetManAIOps/OmniAnomaly",
        "archive_url": "https://github.com/NetManAIOps/OmniAnomaly/archive/refs/heads/master.zip",
        "description": "Server Machine Dataset — 5 weeks of data from 28 server machines",
    },
    "nab": {
        "url": "https://github.com/numenta/NAB",
        "archive_url": "https://github.com/numenta/NAB/archive/refs/heads/master.zip",
        "description": "Numenta Anomaly Benchmark — real AWS CloudWatch and known-cause anomalies",
    },
}


def download_file(url: str, dest: Path, desc: str = "") -> Path:
    """Download a file with progress indication."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        print(f"  [skip] {dest.name} already exists")
        return dest
    print(f"  Downloading {desc or dest.name}...")
    try:
        urllib.request.urlretrieve(url, str(dest))
        size_mb = dest.stat().st_size / (1024 * 1024)
        print(f"  [done] {dest.name} ({size_mb:.1f} MB)")
    except Exception as e:
        print(f"  [error] Failed to download {url}: {e}")
        if dest.exists():
            dest.unlink()
        raise
    return dest


def download_psm():
    """Download PSM dataset files directly."""
    print("\n[1/3] PSM (eBay Pooled Server Metrics)")
    psm_dir = RAW_DIR / "psm"
    psm_dir.mkdir(parents=True, exist_ok=True)

    for name, url in DATASETS["psm"]["files"].items():
        download_file(url, psm_dir / f"{name}.csv", desc=f"PSM {name}")

    # Verify
    for f in ["train.csv", "test.csv", "test_label.csv"]:
        fp = psm_dir / f
        if fp.exists():
            lines = sum(1 for _ in open(fp)) - 1
            print(f"  {f}: {lines:,} rows")


def download_smd():
    """Download SMD dataset from OmniAnomaly repo."""
    print("\n[2/3] SMD (Server Machine Dataset)")
    smd_dir = RAW_DIR / "smd"
    smd_dir.mkdir(parents=True, exist_ok=True)

    # Check if already extracted
    if (smd_dir / "train").exists() and len(list((smd_dir / "train").glob("*.txt"))) > 0:
        print("  [skip] SMD already downloaded")
        return

    zip_path = RAW_DIR / "omni_master.zip"
    download_file(DATASETS["smd"]["archive_url"], zip_path, desc="OmniAnomaly repo")

    print("  Extracting SMD data...")
    with zipfile.ZipFile(zip_path, "r") as zf:
        smd_prefix = "OmniAnomaly-master/ServerMachineDataset/"
        for member in zf.namelist():
            if member.startswith(smd_prefix) and not member.endswith("/"):
                rel_path = member[len(smd_prefix):]
                dest = smd_dir / rel_path
                dest.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(member) as src, open(dest, "wb") as dst:
                    dst.write(src.read())

    zip_path.unlink()
    train_files = list((smd_dir / "train").glob("*.txt")) if (smd_dir / "train").exists() else []
    print(f"  Extracted {len(train_files)} machine datasets")


def download_nab():
    """Download NAB dataset."""
    print("\n[3/3] NAB (Numenta Anomaly Benchmark)")
    nab_dir = RAW_DIR / "nab"
    nab_dir.mkdir(parents=True, exist_ok=True)

    # Check if already extracted
    if (nab_dir / "realAWSCloudwatch").exists():
        print("  [skip] NAB already downloaded")
        return

    zip_path = RAW_DIR / "nab_master.zip"
    download_file(DATASETS["nab"]["archive_url"], zip_path, desc="NAB repo")

    print("  Extracting NAB data...")
    target_dirs = ["data/realAWSCloudwatch", "data/realKnownCause", "labels"]
    with zipfile.ZipFile(zip_path, "r") as zf:
        for member in zf.namelist():
            for td in target_dirs:
                prefix = f"NAB-master/{td}/"
                if member.startswith(prefix) and not member.endswith("/"):
                    rel_path = member[len(f"NAB-master/data/"):] if "/data/" in member else member[len("NAB-master/"):]
                    dest = nab_dir / rel_path
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    with zf.open(member) as src, open(dest, "wb") as dst:
                        dst.write(src.read())

    zip_path.unlink()
    aws_files = list((nab_dir / "realAWSCloudwatch").glob("*.csv")) if (nab_dir / "realAWSCloudwatch").exists() else []
    cause_files = list((nab_dir / "realKnownCause").glob("*.csv")) if (nab_dir / "realKnownCause").exists() else []
    print(f"  Extracted {len(aws_files)} AWS CloudWatch files, {len(cause_files)} known-cause files")


def print_summary():
    """Print dataset statistics."""
    print("\n" + "=" * 60)
    print("DATASET SUMMARY")
    print("=" * 60)

    # PSM
    psm_train = RAW_DIR / "psm" / "train.csv"
    if psm_train.exists():
        import csv
        with open(psm_train) as f:
            reader = csv.reader(f)
            header = next(reader)
            rows = sum(1 for _ in reader)
        print(f"\nPSM: {rows:,} training rows, {len(header)} features")

    # SMD
    smd_train = RAW_DIR / "smd" / "train"
    if smd_train.exists():
        machines = list(smd_train.glob("*.txt"))
        print(f"SMD: {len(machines)} machines")

    # NAB
    nab_aws = RAW_DIR / "nab" / "realAWSCloudwatch"
    nab_cause = RAW_DIR / "nab" / "realKnownCause"
    if nab_aws and nab_aws.exists():
        print(f"NAB: {len(list(nab_aws.glob('*.csv')))} AWS files, ", end="")
    if nab_cause and nab_cause.exists():
        print(f"{len(list(nab_cause.glob('*.csv')))} known-cause files")

    print("=" * 60)


def main():
    print("Sentinel AI — Dataset Downloader")
    print("=" * 60)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    download_psm()
    download_smd()
    download_nab()
    print_summary()
    print("\nAll datasets downloaded to data/raw/")


if __name__ == "__main__":
    main()
