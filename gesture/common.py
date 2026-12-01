"""Shared configuration, provenance and reproducibility helpers."""
import hashlib
import json
import random
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def project_path(path):
    return ROOT / path


def load_config(path="configs/experiment.json"):
    config = json.loads(project_path(path).read_text())
    if len(config["classes"]) != 7 or len(set(config["classes"])) != 7:
        raise ValueError("Exactly seven unique classes are required")
    if config["dataset"]["negative_hand_samples"] + config["dataset"]["negative_background_samples"] != config["dataset"]["samples_per_class"]:
        raise ValueError("Negative subtype quotas must sum to samples_per_class")
    if abs(sum(config["dataset"]["split_ratios"]) - 1) > 1e-8:
        raise ValueError("Split ratios must sum to one")
    return config


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def download(url, destination, expected_sha256=None, expected_bytes=None):
    """Use curl's verified native TLS; resume a partial download without a second cache."""
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists():
        partial = destination.with_suffix(destination.suffix + ".part")
        if not partial.exists() or expected_bytes is None or partial.stat().st_size != expected_bytes:
            subprocess.run(["curl", "-fL", "--retry", "3", "--connect-timeout", "30", "--max-time", "1800", "--continue-at", "-", "--output", str(partial), url], check=True)
        if expected_bytes is not None and partial.stat().st_size != expected_bytes:
            raise ValueError("Downloaded file has unexpected size")
        if expected_sha256 and not sha256_file(partial).startswith(expected_sha256):
            raise ValueError("Downloaded file checksum does not match the pinned source")
        partial.replace(destination)
    if expected_bytes is not None and destination.stat().st_size != expected_bytes:
        raise ValueError(f"Unexpected file size: {destination}")
    if expected_sha256 and not sha256_file(destination).startswith(expected_sha256):
        raise ValueError(f"Checksum mismatch: {destination}")
    return destination


def set_seed(seed):
    import numpy as np
    import torch
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def choose_device(name="auto"):
    import torch
    if name == "auto":
        name = "mps" if torch.backends.mps.is_available() else "cpu"
    if name == "mps" and not torch.backends.mps.is_available():
        raise RuntimeError("MPS is unavailable; use --device cpu")
    return torch.device(name)
