"""Evaluate frozen runs and export figures for the paper."""
import argparse
import csv
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
from sklearn.metrics import ConfusionMatrixDisplay, accuracy_score, classification_report, confusion_matrix, f1_score
from torch.utils.data import DataLoader

from .common import choose_device, load_config, project_path, sha256_file, write_json
from .data import GestureDataset, load_manifest, validate_manifest
from .model import load_checkpoint


def save_figure(figure, prefix):
    figure.savefig(prefix.with_suffix(".png"), dpi=200)
    svg = prefix.with_suffix(".svg")
    figure.savefig(svg)
    # Matplotlib emits trailing spaces inside multiline SVG paths.
    svg.write_text("\n".join(line.rstrip() for line in svg.read_text().splitlines()) + "\n")


def export_comparison(config):
    root = project_path(config["paths"]["results"])
    trained = []
    for name in config["variants"]:
        path = root / name / "training.json"
        if path.exists():
            trained.append(json.loads(path.read_text()))
    if len({row["manifest_sha256"] for row in trained}) > 1:
        raise ValueError("Cannot compare runs trained on different manifests")
    if len({row["initial_head_sha256"] for row in trained}) > 1:
        raise ValueError("Paired runs must use the same head initialization")
    if trained:
        best = max(trained, key=lambda row: (row["best_val_macro_f1"], -row["best_val_loss"]))
        write_json(root / "selected_model.json", {"selection_criterion": "validation macro-F1, then validation loss; never test score",
                   "run_name": best["run_name"], "checkpoint": f'{config["paths"]["runs"]}/{best["run_name"]}/best.pt',
                   "validation_macro_f1": best["best_val_macro_f1"], "manifest_sha256": best["manifest_sha256"]})
    rows = []
    for name in config["variants"]:
        path = root / name / "metrics.json"
        if path.exists():
            report = json.loads(path.read_text())
            rows.append({key: report[key] for key in ("run_name", "split", "samples", "accuracy", "macro_f1", "manifest_sha256")})
    if rows:
        with (root / "comparison.csv").open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.5))
    for run in trained:
        with (root / run["run_name"] / "history.csv").open() as handle:
            history = list(csv.DictReader(handle))
        epochs = [int(row["epoch"]) for row in history]
        axes[0].plot(epochs, [float(row["train_loss"]) for row in history], label=run["run_name"] + " train")
        axes[0].plot(epochs, [float(row["val_loss"]) for row in history], linestyle="--", label=run["run_name"] + " val")
        axes[1].plot(epochs, [float(row["val_macro_f1"]) for row in history], label=run["run_name"])
    for ax, title in zip(axes, ("Cross-entropy loss", "Validation macro-F1")):
        ax.set(xlabel="Epoch", title=title)
        ax.grid(alpha=0.25)
        if trained:
            ax.legend(fontsize=7)
    fig.tight_layout()
    save_figure(fig, root / "learning_curves")
    plt.close(fig)


def evaluate(config, checkpoint_path, split="test", device_name="auto"):
    torch.set_num_threads(4)
    device = choose_device(device_name)
    model, checkpoint = load_checkpoint(project_path(checkpoint_path), device)
    rows = load_manifest(config["paths"]["manifest"])
    validate_manifest(rows, config["classes"])
    digest = sha256_file(project_path(config["paths"]["manifest"]))
    if checkpoint["manifest_sha256"] != digest or checkpoint["classes"] != config["classes"]:
        raise ValueError("Checkpoint does not match the frozen dataset")
    selected = [row for row in rows if row["split"] == split]
    data = GestureDataset(selected, checkpoint["classes"], checkpoint["preprocessing"])
    loader = DataLoader(data, batch_size=config["training"]["batch_size"], shuffle=False)
    scores = []
    with torch.inference_mode():
        for inputs, _ in loader:
            scores.extend(model(inputs.to(device)).softmax(1).cpu().tolist())
    scores = np.asarray(scores)
    predictions = scores.argmax(1)
    targets = np.asarray([config["classes"].index(row["label"]) for row in selected])
    indices = list(range(len(config["classes"])))
    matrix = confusion_matrix(targets, predictions, labels=indices)
    negative_index = config["classes"].index("no_gesture")
    negative = {}
    for subtype in ("other_hand", "background"):
        mask = np.asarray([row["negative_type"] == subtype for row in selected])
        negative[subtype] = {"samples": int(mask.sum()), "false_target_predictions": int((predictions[mask] != negative_index).sum()),
                             "false_positive_rate": float((predictions[mask] != negative_index).mean())}
    report = {"run_name": checkpoint["run_name"], "split": split, "samples": len(targets),
              "accuracy": float(accuracy_score(targets, predictions)), "macro_f1": float(f1_score(targets, predictions, labels=indices, average="macro", zero_division=0)),
              "classification_report": classification_report(targets, predictions, labels=indices, target_names=config["classes"], output_dict=True, zero_division=0),
              "confusion_matrix": matrix.tolist(), "negative_subtypes": negative, "manifest_sha256": digest,
              "checkpoint_sha256": sha256_file(project_path(checkpoint_path)), "device": str(device)}
    out = project_path(config["paths"]["results"]) / checkpoint["run_name"]
    if split != "test":
        out = out / split
    out.mkdir(parents=True, exist_ok=True)
    write_json(out / "metrics.json", report)
    with (out / "predictions.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["sample_id", "label", "prediction", "negative_type"] + config["classes"])
        for row, predicted, probabilities in zip(selected, predictions, scores):
            writer.writerow([row["sample_id"], row["label"], config["classes"][predicted], row["negative_type"]] + [round(float(value), 7) for value in probabilities])
    fig, ax = plt.subplots(figsize=(7, 6))
    ConfusionMatrixDisplay(matrix, display_labels=config["classes"]).plot(ax=ax, cmap="Blues", colorbar=False, xticks_rotation=45, values_format="d")
    ax.set_title(f'{checkpoint["run_name"]} — {split} (n={len(targets)})')
    fig.tight_layout()
    save_figure(fig, out / "confusion_matrix")
    plt.close(fig)
    if split == "test":
        export_comparison(config)
    print(json.dumps({key: report[key] for key in ("run_name", "split", "samples", "accuracy", "macro_f1", "negative_subtypes")}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/experiment.json")
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--split", choices=("val", "test"), default="test")
    parser.add_argument("--device", choices=("auto", "cpu", "mps"), default="auto")
    args = parser.parse_args()
    evaluate(load_config(args.config), args.checkpoint, args.split, args.device)


if __name__ == "__main__":
    main()
