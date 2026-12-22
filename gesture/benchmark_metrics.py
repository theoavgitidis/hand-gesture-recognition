"""Paired metrics with one primary decision per image or annotated video interval."""
import math
from collections import Counter

import numpy as np
from scipy.stats import binomtest
from sklearn.metrics import confusion_matrix, f1_score


METHODS = ("mediapipe", "mobilenet")
MIN_STABILITY_SECONDS = 0.25


def index(value):
    return 6 if value is None else value


def summarize_interval(frames):
    """Use the frame nearest the temporal midpoint. Retain all frames for secondary metrics."""
    if not frames:
        raise ValueError("An annotated interval must contain at least one frame")
    truth = frames[0]["expected"]
    duration = (frames[-1]["time_ms"] - frames[0]["time_ms"]) / 1000
    middle = (frames[0]["time_ms"] + frames[-1]["time_ms"]) / 2
    chosen = min(frames, key=lambda row: abs(row["time_ms"] - middle))
    row = {key: chosen[key] for key in ("sample_id", "group", "source", "person", "expected", "frame", "time_ms",
                                       "mediapipe", "mediapipe_state", "mobilenet", "mobilenet_state", "mobilenet_score")}
    row.update(frames=len(frames), duration_s=duration)
    for method in METHODS:
        answers = [frame[method] for frame in frames]
        row[f"{method}_frame_accuracy"] = sum(answer == truth for answer in answers) / len(answers)
        changes = sum(first != second for first, second in zip(answers, answers[1:]))
        row[f"{method}_switches"] = changes
        row[f"{method}_switches_per_s"] = (changes / duration if duration >= MIN_STABILITY_SECONDS and len(frames) >= 5 else None)
    return row


def proportion(correct, total):
    return correct / total if total else None


def wilson(correct, total):
    if not total:
        return None
    z = 1.959963984540054
    value = correct / total
    denominator = 1 + z * z / total
    center = (value + z * z / (2 * total)) / denominator
    margin = z * math.sqrt(value * (1 - value) / total + z * z / (4 * total * total)) / denominator
    return [max(0.0, center - margin), min(1.0, center + margin)]


def paired_interval(rows, seed=42, draws=10000):
    """Stratified paired bootstrap for the independent, one-person-per-image holdout."""
    rng = np.random.default_rng(seed)
    differences = np.zeros(draws)
    for label in range(6):
        paired = np.array([int(row["mediapipe"] == label) - int(row["mobilenet"] == label)
                           for row in rows if row["expected"] == label], dtype=float)
        if paired.size:
            differences += rng.choice(paired, (draws, paired.size), replace=True).sum(axis=1)
    return (np.percentile(differences / len(rows), [2.5, 97.5])).tolist()


def summarize(cases, frames, independent_images=False):
    if not cases:
        raise ValueError("Cannot summarize an empty set of cases")
    positive = [row for row in cases if row["expected"] is not None]
    empty = [row for row in cases if row["expected"] is None]
    counts = Counter(index(row["expected"]) for row in cases)
    report = {"cases": len(cases), "positive_cases": len(positive), "empty_cases": len(empty),
              "persons": len({(row["source"], row["person"]) for row in cases}),
              "frames": len(frames), "class_counts": {str(label): counts[label] for label in range(7)}}
    for method in METHODS:
        correct = sum(row[method] == row["expected"] for row in positive)
        false_positives = sum(row[method] is not None for row in empty)
        recall = {str(label): {"correct": sum(row[method] == label for row in positive if row["expected"] == label),
                              "samples": counts[label]} for label in range(6)}
        stability = [row[f"{method}_switches_per_s"] for row in positive if row[f"{method}_switches_per_s"] is not None]
        latency = np.array([row[f"{method}_ms"] for row in frames], dtype=float)
        true = [index(row["expected"]) for row in cases]
        predictions = [index(row[method]) for row in cases]
        item = {
            "positive_correct": correct, "positive_accuracy": proportion(correct, len(positive)),
            "macro_recall": float(np.mean([value["correct"] / value["samples"] for value in recall.values() if value["samples"]])) if positive else None,
            "macro_f1_present_classes": float(f1_score(true, predictions, labels=sorted(counts), average="macro", zero_division=0)),
            "class_recall": recall, "confusion_matrix": confusion_matrix(true, predictions, labels=list(range(7))).tolist(),
            "empty_false_positives": false_positives, "empty_false_positive_rate": proportion(false_positives, len(empty)),
            "empty_output_states": dict(Counter(row[f"{method}_state"] for row in empty)),
            "case_mean_frame_accuracy": float(np.mean([row[f"{method}_frame_accuracy"] for row in positive])) if positive else None,
            "empty_mean_frame_false_positive_rate": 1 - float(np.mean([row[f"{method}_frame_accuracy"] for row in empty])) if empty else None,
            "stability_cases": len(stability), "mean_switches_per_s": float(np.mean(stability)) if stability else None,
            "median_switches_per_s": float(np.median(stability)) if stability else None,
            "positive_no_number": sum(row[method] is None for row in positive),
            "latency_ms": {"median": float(np.median(latency)), "p95": float(np.percentile(latency, 95)), "mean": float(np.mean(latency))},
        }
        if independent_images:
            item["positive_accuracy_ci95"] = wilson(correct, len(positive))
            item["empty_false_positive_rate_ci95"] = wilson(false_positives, len(empty))
        report[method] = item
    paired = Counter((row["mediapipe"] == row["expected"], row["mobilenet"] == row["expected"]) for row in positive)
    report["paired_positive"] = {"both_correct": paired[True, True], "only_mediapipe": paired[True, False],
                                 "only_mobilenet": paired[False, True], "both_wrong": paired[False, False],
                                 "accuracy_difference_mp_minus_mobilenet": proportion(paired[True, False] - paired[False, True], len(positive))}
    if independent_images and positive:
        discordant = paired[True, False] + paired[False, True]
        report["paired_positive"]["mcnemar_exact_p"] = float(binomtest(paired[True, False], discordant).pvalue) if discordant else 1.0
        report["paired_positive"]["difference_ci95_bootstrap"] = paired_interval(positive)
    return report
