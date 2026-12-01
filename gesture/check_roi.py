"""Compare matched HaGRID validation crops with more background around the hand."""
import argparse
import json
from collections import Counter

import torch

from .common import choose_device, load_config, project_path, sha256_file, write_json
from .context import CONTEXT_SQUARES, VALIDATION_POSITION_SQUARES, WIDE_FACTOR, camera_views
from .data import ImageTransform, load_manifest
from .model import load_checkpoint


def evaluate_views(model, transform, device, samples, classes, batch_size, view_names):
    totals = Counter(label for label, _ in samples)
    results, labels_by_view = {}, {}
    with torch.inference_mode():
        for index, view in enumerate(view_names):
            correct = Counter()
            labels_by_view[view] = []
            for start in range(0, len(samples), batch_size):
                batch = samples[start:start + batch_size]
                images = torch.stack([transform(images[index]) for _, images in batch]).to(device)
                predictions = model(images).argmax(1).tolist()
                labels_by_view[view].extend(classes[prediction] for prediction in predictions)
                correct.update(label for (label, _), prediction in zip(batch, predictions)
                               if label == classes[prediction])
            results[view] = {
                "correct": correct.total(), "accuracy": correct.total() / len(samples),
                "classes": {label: {"correct": correct[label], "samples": total}
                            for label, total in sorted(totals.items())},
            }
    return results, labels_by_view


def position_summary(samples, labels_by_view, shifted_views):
    targets = [label for label, _ in samples]
    center = labels_by_view["center"]
    pairs = [(truth, original, shifted)
             for view in shifted_views
             for truth, original, shifted in zip(targets, center, labels_by_view[view], strict=True)]
    shifted_correct = sum(truth == shifted for truth, _, shifted in pairs)
    center_disagreements = sum(original != shifted for _, original, shifted in pairs)
    return {
        "shift_comparisons": len(pairs),
        "shifted_accuracy": shifted_correct / len(pairs),
        "changed_from_center": center_disagreements / len(pairs),
        "four_as_palm_shifted": sum(truth == "four" and shifted == "palm" for truth, _, shifted in pairs),
        "four_shifted_views": sum(truth == "four" for truth, _, _ in pairs),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", action="append", required=True, help="Repeat to compare multiple models")
    parser.add_argument("--device", choices=("auto", "cpu", "mps"), default="auto")
    parser.add_argument("--positions", action="store_true", help="Compare centered and diagonally shifted camera crops")
    parser.add_argument("--output")
    args = parser.parse_args()
    torch.set_num_threads(4)
    config = load_config()
    archive = project_path(config["dataset"]["archive"])
    if sha256_file(archive) != config["dataset"]["archive_sha256"]:
        raise ValueError("Source archive differs from the pinned dataset")
    manifest_sha = sha256_file(project_path(config["paths"]["manifest"]))
    rows = [row for row in load_manifest(config["paths"]["manifest"])
            if row["split"] == "val" and row["label"] != "no_gesture"]
    squares = VALIDATION_POSITION_SQUARES if args.positions else CONTEXT_SQUARES
    view_names = ("training_crop", *(name for name, _, _ in squares))
    samples = [(row["label"], views) for row, views in zip(rows, camera_views(archive, rows, squares), strict=True)
               if all(view is not None for view in views)]
    if not samples:
        raise ValueError("No matching validation crops found")
    device = choose_device(args.device)
    runs, positions = {}, {}
    for path in args.checkpoint:
        model, checkpoint = load_checkpoint(project_path(path), device)
        if checkpoint["manifest_sha256"] != manifest_sha or checkpoint["classes"] != config["classes"]:
            raise ValueError("Checkpoint does not match the dataset")
        name = checkpoint["run_name"]
        runs[name], predicted = evaluate_views(
            model, ImageTransform(checkpoint["preprocessing"]), device, samples, checkpoint["classes"],
            config["training"]["batch_size"], view_names,
        )
        if args.positions:
            positions[name] = position_summary(samples, predicted, view_names[2:])
    report = {
        "split": "val", "scope": "target gestures with both squares in frame and no second hand in the wide crop",
        "manifest_sha256": manifest_sha, "wide_square_factor": WIDE_FACTOR,
        "samples": len(samples), "eligible_before_crop_filter": len(rows), "runs": runs,
    }
    output = args.output or ("results/position_check.json" if args.positions else "results/roi_check.json")
    if args.positions:
        report.pop("wide_square_factor")
        report["scope"] = "target gestures with all tested squares in frame and a single annotated hand in each"
        report["squares"] = squares
        report["position_summary"] = positions
    write_json(project_path(output), report)
    print(json.dumps({name: {view: result["accuracy"] for view, result in views.items()}
                      for name, views in runs.items()}, indent=2))
    if args.positions:
        print(json.dumps(positions, indent=2))


if __name__ == "__main__":
    main()
