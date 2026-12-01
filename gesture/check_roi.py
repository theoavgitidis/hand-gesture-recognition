"""Compare matched HaGRID validation crops with more background around the hand."""
import argparse
import json
from collections import Counter

import torch

from .common import choose_device, load_config, project_path, sha256_file, write_json
from .context import VIEWS, WIDE_FACTOR, camera_views
from .data import ImageTransform, load_manifest
from .model import load_checkpoint


def evaluate_views(model, transform, device, samples, classes, batch_size):
    totals = Counter(label for label, _ in samples)
    results = {}
    with torch.inference_mode():
        for index, view in enumerate(VIEWS):
            correct = Counter()
            for start in range(0, len(samples), batch_size):
                batch = samples[start:start + batch_size]
                images = torch.stack([transform(images[index]) for _, images in batch]).to(device)
                predictions = model(images).argmax(1).tolist()
                correct.update(label for (label, _), prediction in zip(batch, predictions)
                               if label == classes[prediction])
            results[view] = {
                "correct": correct.total(), "accuracy": correct.total() / len(samples),
                "classes": {label: {"correct": correct[label], "samples": total}
                            for label, total in sorted(totals.items())},
            }
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", action="append", required=True, help="Repeat to compare multiple models")
    parser.add_argument("--device", choices=("auto", "cpu", "mps"), default="auto")
    parser.add_argument("--output", default="results/roi_check.json")
    args = parser.parse_args()
    torch.set_num_threads(4)
    config = load_config()
    archive = project_path(config["dataset"]["archive"])
    if sha256_file(archive) != config["dataset"]["archive_sha256"]:
        raise ValueError("Source archive differs from the pinned dataset")
    manifest_sha = sha256_file(project_path(config["paths"]["manifest"]))
    rows = [row for row in load_manifest(config["paths"]["manifest"])
            if row["split"] == "val" and row["label"] != "no_gesture"]
    samples = [(row["label"], views) for row, views in zip(rows, camera_views(archive, rows), strict=True)
               if views[1] is not None and views[2] is not None]
    if not samples:
        raise ValueError("No matching validation crops found")
    device = choose_device(args.device)
    runs = {}
    for path in args.checkpoint:
        model, checkpoint = load_checkpoint(project_path(path), device)
        if checkpoint["manifest_sha256"] != manifest_sha or checkpoint["classes"] != config["classes"]:
            raise ValueError("Checkpoint does not match the dataset")
        runs[checkpoint["run_name"]] = evaluate_views(
            model, ImageTransform(checkpoint["preprocessing"]), device, samples, checkpoint["classes"],
            config["training"]["batch_size"],
        )
    report = {
        "split": "val", "scope": "target gestures with both squares in frame and no second hand in the wide crop",
        "manifest_sha256": manifest_sha, "wide_square_factor": WIDE_FACTOR,
        "samples": len(samples), "eligible_before_crop_filter": len(rows), "runs": runs,
    }
    write_json(project_path(args.output), report)
    print(json.dumps({name: {view: result["accuracy"] for view, result in views.items()}
                      for name, views in runs.items()}, indent=2))


if __name__ == "__main__":
    main()
