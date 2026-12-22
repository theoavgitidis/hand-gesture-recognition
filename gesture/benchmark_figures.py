"""Compact, vector-ready figures and tables for the common model comparison."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .benchmark_metrics import METHODS
from .common import project_path, sha256_file


TITLES = {"mediapipe": "MediaPipe", "mobilenet": "MobileNet"}
COLORS = {"mediapipe": "#356b9a", "mobilenet": "#d77b32"}
GROUP_TITLES = {"hagrid_holdout": "HaGRID — unseen subjects", "external_standard": "External videos — reference poses",
                "external_variant": "External videos — four-finger variant", "webcam": "Webcam — repeated 4"}


def save(figure, path):
    figure.savefig(path.with_suffix(".pdf"), bbox_inches="tight")
    figure.savefig(path.with_suffix(".png"), dpi=220, bbox_inches="tight")
    plt.close(figure)


def confusion_figure(path, report, group):
    labels = [str(i) for i in range(6)] + ["Empty"]
    row_indices = [i for i in range(7) if report["class_counts"][str(i)]]
    max_count = max(report["class_counts"].values())
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 3.2), layout="constrained")
    for ax, method in zip(axes, METHODS, strict=True):
        matrix = np.array(report[method]["confusion_matrix"])[row_indices, :]
        ax.imshow(matrix, cmap="Blues", vmin=0, vmax=max_count, aspect="equal")
        for r, c in np.ndindex(matrix.shape):
            value = matrix[r, c]
            ax.text(c, r, str(value), ha="center", va="center", fontsize=8,
                    color="white" if value > max_count * 0.55 else "#172b3b")
        ax.set(title=TITLES[method], xlabel="Predicted", xticks=range(7),
               xticklabels=[*labels[:6], "None"], yticks=range(len(row_indices)),
               yticklabels=[labels[i] for i in row_indices])
        ax.tick_params(length=0, labelsize=8)
    axes[0].set_ylabel("Expected")
    fig.suptitle(f"{GROUP_TITLES[group]} (n={report['cases']})", fontsize=10)
    save(fig, path)


def recall_figure(path, groups):
    keys = [key for key in ("hagrid_holdout", "external_standard") if key in groups]
    if not keys:
        return
    fig, axes = plt.subplots(1, len(keys), figsize=(3.55 * len(keys), 2.65), layout="constrained", squeeze=False)
    for ax, group in zip(axes[0], keys, strict=True):
        report = groups[group]
        labels = [label for label in range(6) if report["class_counts"][str(label)]]
        x = np.arange(len(labels))
        for offset, method in zip((-0.18, 0.18), METHODS, strict=True):
            recall = report[method]["class_recall"]
            values = [100 * recall[str(label)]["correct"] / recall[str(label)]["samples"] for label in labels]
            ax.bar(x + offset, values, width=0.34, color=COLORS[method], label=TITLES[method],
                   edgecolor="white", linewidth=0.3, hatch="//" if method == "mobilenet" else None)
        ax.set(title=f"{'HaGRID images' if group == 'hagrid_holdout' else 'External videos'} (n={report['positive_cases']})",
               ylim=(0, 105), xticks=x, xticklabels=[f"{label}\n({report['class_counts'][str(label)]})" for label in labels],
               xlabel="Gesture (number of trials)", yticks=[0, 25, 50, 75, 100])
        ax.grid(axis="y", alpha=0.25)
        ax.set_axisbelow(True)
        ax.tick_params(labelsize=8)
    axes[0, 0].set_ylabel("Recall (%)")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside upper center", fontsize=8, ncols=2, frameon=False)
    save(fig, path)


def export_figures(output, groups):
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})
    folder = output / "figures"
    folder.mkdir(exist_ok=True)
    for group in ("hagrid_holdout", "external_standard"):
        if group in groups:
            confusion_figure(folder / f"confusion_{group}", groups[group], group)
    recall_figure(folder / "recall_by_pose", groups)

    summary, per_class = [], []
    for group, report in groups.items():
        for method in METHODS:
            values = report[method]
            summary.append({"group": group, "method": method, "positive_trials": report["positive_cases"],
                            "correct": values["positive_correct"], "accuracy": values["positive_accuracy"],
                            "macro_recall": values["macro_recall"], "macro_f1": values["macro_f1_present_classes"],
                            "empty_trials": report["empty_cases"], "empty_false_positives": values["empty_false_positives"],
                            "empty_false_positive_rate": values["empty_false_positive_rate"],
                            "mean_frame_accuracy": values["case_mean_frame_accuracy"], "stability_trials": values["stability_cases"],
                            "mean_switches_per_s": values["mean_switches_per_s"], "median_ms": values["latency_ms"]["median"],
                            "p95_ms": values["latency_ms"]["p95"]})
            for label, item in values["class_recall"].items():
                if item["samples"]:
                    per_class.append({"group": group, "method": method, "pose": label, **item,
                                      "recall": item["correct"] / item["samples"]})
    for name, rows in (("summary", summary), ("per_class", per_class)):
        if rows:
            with (output / f"{name}.csv").open("w", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
                writer.writeheader()
                writer.writerows(rows)


def export_selection_figure(output, selection):
    """Show the development on the common validation set, before any held-out evaluation."""
    mobile = selection["mobilenet"]
    short_names = {"baseline": "Baseline", "augmentation": "Augm.", "linear-30": "Linear 30",
                   "mlp-30": "MLP 30", "camera-context-30": "Context", "camera-position-30": "Position",
                   "camera-position-expanded-30": "More data", "camera-position-expanded-without-extra-three-30": "More data (−3)",
                   "comparison-finetune-last6": "Fine-tune 6", "comparison-finetune-all": "Fine-tune 13"}
    candidates = mobile["candidates"]
    titles = [short_names.get(item["run_name"], item["run_name"]) for item in candidates] + ["MediaPipe"]
    values = [100 * item["macro_f1"] for item in candidates] + [100 * selection["mediapipe"]["selected"]["macro_f1"]]
    selected = mobile["selected"]["run_name"]
    colors = [COLORS["mobilenet"] if item["run_name"] == selected else "#a5b2bd" for item in candidates] + [COLORS["mediapipe"]]
    fig, ax = plt.subplots(figsize=(7.1, 2.85), layout="constrained")
    bars = ax.bar(range(len(titles)), values, color=colors, width=0.73)
    ax.bar_label(bars, fmt="%.1f", padding=2, fontsize=8)
    ax.set(title=f"Common validation set (n={selection['validation_samples']})", ylabel="Macro-F1 (%)",
           ylim=(0, 108), xticks=range(len(titles)), xticklabels=titles, yticks=[0, 25, 50, 75, 100])
    plt.setp(ax.get_xticklabels(), rotation=35, ha="right", rotation_mode="anchor", fontsize=8)
    ax.grid(axis="y", alpha=0.25)
    ax.set_axisbelow(True)
    save(fig, output / "figures" / "validation_development")

    histories = []
    for candidate in candidates:
        path = project_path("results") / candidate["run_name"] / "history.csv"
        if candidate["run_name"].startswith("comparison-finetune-") and path.exists():
            with path.open(newline="") as handle:
                histories.append((candidate, list(csv.DictReader(handle))))
    if histories:
        fig, ax = plt.subplots(figsize=(4.1, 2.55), layout="constrained")
        for candidate, history in histories:
            epochs = [int(row["epoch"]) for row in history]
            scores = [100 * float(row["val_macro_f1"]) for row in history]
            ax.plot(epochs, scores, marker="o", markersize=3,
                    linestyle="-" if candidate["run_name"] == selected else "--",
                    label=short_names.get(candidate["run_name"], candidate["run_name"]))
            ax.scatter(candidate["best_epoch"], candidate["macro_f1"] * 100, marker="*", s=75, zorder=3)
        ax.set(xlabel="Epoch", ylabel="Validation Macro-F1 (%)", xticks=range(2, 13, 2), ylim=(75, 100))
        ax.grid(alpha=0.25)
        ax.legend(fontsize=8, loc="lower right", frameon=False)
        save(fig, output / "figures" / "fine_tuning_curves")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--selection", type=Path, default=Path("results/comparison_selection.json"))
    args = parser.parse_args()
    output = project_path(args.results)
    report = json.loads((output / "metrics.json").read_text())
    if report["selection_sha256"] != sha256_file(project_path(args.selection)):
        raise ValueError("The selection must match the measured results")
    selection = json.loads(project_path(args.selection).read_text())
    export_figures(output, report["groups"])
    export_selection_figure(output, selection)


if __name__ == "__main__":
    main()
