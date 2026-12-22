"""Compact, vector-ready figures and tables for the common model comparison."""
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .benchmark_metrics import METHODS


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
            ax.bar(x + offset, values, width=0.34, color=COLORS[method], label=TITLES[method], edgecolor="white", linewidth=0.3)
        ax.set(title=f"{'HaGRID images' if group == 'hagrid_holdout' else 'External videos'} (n={report['positive_cases']})",
               ylim=(0, 105), xticks=x, xticklabels=[f"{label}\n({report['class_counts'][str(label)]})" for label in labels],
               xlabel="Gesture (number of trials)", yticks=[0, 25, 50, 75, 100])
        ax.grid(axis="y", alpha=0.25)
        ax.set_axisbelow(True)
        ax.tick_params(labelsize=8)
    axes[0, 0].set_ylabel("Recall (%)")
    axes[0, -1].legend(loc="lower right", fontsize=7, frameon=True)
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
