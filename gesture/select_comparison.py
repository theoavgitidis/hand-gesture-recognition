"""Select the comparison models using only the frozen HaGRID validation squares."""
import argparse
import itertools
import json
from dataclasses import asdict

import cv2
import mediapipe as mp
import numpy as np
import torch
from sklearn.metrics import accuracy_score, f1_score

from .benchmark_data import SquareImageDataset, load_square_images, validate_validation
from .common import choose_device, load_config, project_path, sha256_file, write_json
from .comparison_models import DEFAULT_LANDMARKER, DEFAULT_SELECTION, create_landmarker, gesture_number, landmarker_file
from .data import load_manifest
from .finger_count import FingerThresholds, detect, reading_from_detection
from .model import load_checkpoint


def output_index(count):
    return 6 if count is None else count


def metrics(targets, predictions):
    return {"accuracy": float(accuracy_score(targets, predictions)),
            "macro_f1": float(f1_score(targets, predictions, labels=list(range(7)), average="macro", zero_division=0))}


def ranking(candidate):
    return candidate["macro_f1"], candidate["accuracy"]


def mobilenet_candidates(paths, rows, archive, config, device):
    results = []
    manifest_hash = sha256_file(project_path(config["paths"]["manifest"]))
    dataset = SquareImageDataset(archive, rows, config["classes"], config["preprocessing"])
    loader = torch.utils.data.DataLoader(dataset, batch_size=32, shuffle=False)
    for path in paths:
        model, ckpt = load_checkpoint(project_path(path), device)
        if (ckpt["classes"] != config["classes"] or ckpt["manifest_sha256"] != manifest_hash
                or ckpt["preprocessing"] != config["preprocessing"]):
            raise ValueError(f"Incompatible comparison candidate: {path}")
        if ckpt.get("extra_train_manifest_sha256") not in (None, sha256_file(project_path("metadata/training_expansion.csv"))):
            raise ValueError(f"Unknown expansion manifest in {path}")
        predictions = []
        with torch.inference_mode():
            for inputs, _ in loader:
                predictions.extend(model(inputs.to(device)).argmax(1).cpu().tolist())
        candidate = {"run_name": ckpt["run_name"], "best_epoch": ckpt["best_epoch"], "checkpoint": str(path),
                     "sha256": sha256_file(project_path(path)), **metrics(dataset.targets, predictions)}
        results.append(candidate)
        print(json.dumps(candidate), flush=True)
    return results


def rule_candidates():
    # A small predeclared grid around the original, geometry-based rules.
    long_fingers = (("original", 145, 128, 1.10), ("relaxed", 135, 120, 1.05), ("strict", 155, 140, 1.15))
    thumbs = (("original", 138, 0.62, 0.10, 0.15), ("relaxed", 130, 0.56, 0.05, 0.10),
              ("strict", 145, 0.68, 0.18, 0.20))
    for long, thumb in itertools.product(long_fingers, thumbs):
        yield f"fingers_{long[0]}_thumb_{thumb[0]}", FingerThresholds(*long[1:], *thumb[1:])


def mediapipe_candidates(rows, archive, task):
    targets = [output_index(gesture_number(row["label"])) for row in rows]
    candidates = [(name, rules, []) for name, rules in rule_candidates()]
    with create_landmarker(task, video=False) as detector:
        for image in load_square_images(archive, rows):
            bgr = cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2BGR)
            result, _ = detect(mp, cv2, detector, bgr)
            for _, rules, predictions in candidates:
                reading = reading_from_detection(result, image.width, image.height, rules)
                predictions.append(output_index(reading.count))
    results = [{"name": name, "thresholds": asdict(rules), **metrics(targets, predictions)}
               for name, rules, predictions in candidates]
    for candidate in results:
        print(json.dumps(candidate), flush=True)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", action="append", required=True)
    parser.add_argument("--device", choices=("cpu", "mps", "auto"), default="auto")
    parser.add_argument("--model-path", default=DEFAULT_LANDMARKER)
    parser.add_argument("--output", default=DEFAULT_SELECTION)
    args = parser.parse_args()
    output = project_path(args.output)
    if output.exists():
        raise FileExistsError(f"Selection already exists: {output}; use a new --output")
    torch.set_num_threads(4)
    config = load_config()
    validation = project_path("metadata/comparison_validation.csv")
    rows = load_manifest(validation)
    validate_validation(rows, load_manifest(config["paths"]["manifest"]))
    archive = project_path(config["dataset"]["archive"])
    if sha256_file(archive) != config["dataset"]["archive_sha256"]:
        raise ValueError("The source archive has changed")
    task = landmarker_file(args.model_path)
    device = choose_device(args.device)
    mobile = mobilenet_candidates(args.checkpoint, rows, archive, config, device)
    mediapipe = mediapipe_candidates(rows, archive, task)
    selection = {
        "criterion": "validation macro-F1 over 0–5 and no number, then accuracy, then first candidate",
        "validation_sha256": sha256_file(validation), "validation_samples": len(rows),
        "mobilenet": {"validation_device": str(device), "candidates": mobile, "selected": max(mobile, key=ranking)},
        "mediapipe": {"model_sha256": sha256_file(task), "candidates": mediapipe, "selected": max(mediapipe, key=ranking)},
    }
    write_json(output, selection)
    print(json.dumps({"selected_mobilenet": selection["mobilenet"]["selected"],
                      "selected_mediapipe": selection["mediapipe"]["selected"]}, indent=2), flush=True)


if __name__ == "__main__":
    main()
