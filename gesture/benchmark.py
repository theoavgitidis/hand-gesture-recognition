"""Evaluate both selected models on the same held-out images and annotated video intervals."""
import argparse
import csv
import json
import platform
import sys
import time
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
import torch
import torchvision

from .benchmark_data import load_square_images, validate_holdout
from .benchmark_metrics import METHODS, summarize, summarize_interval
from .common import download, load_config, project_path, sha256_file, write_json
from .comparison_models import (DEFAULT_LANDMARKER, DEFAULT_SELECTION, MediaPipeRunner, MobileNetRunner,
                                gesture_number, landmarker_file, load_selection)
from .data import load_manifest
from .video import VideoReader, crop_region


@dataclass(frozen=True)
class Segment:
    sample_id: str
    source: str
    group: str
    person: str
    file: Path
    expected: int | None
    start: int
    end: int
    region: tuple[int, int, int]


def read_segments(paths, download_missing=False):
    segments, checks, intervals = [], {}, defaultdict(list)
    sample_ids = set()
    for path in paths:
        manifest = project_path(Path(path).expanduser())
        for row in load_manifest(manifest):
            video = (manifest.parent / Path(row["file"]).expanduser()).resolve()
            sample_id = row["sample_id"]
            if sample_id in sample_ids:
                raise ValueError(f"Duplicate video interval: {sample_id}")
            checksum = row["sha256"]
            if video not in checks:
                if download_missing and not video.exists() and row.get("source_url"):
                    download(row["source_url"], video, checksum)
                checks[video] = sha256_file(video)
            if checks[video] != checksum:
                raise ValueError(f"Video checksum differs: {video}")
            start, end = int(row["start_frame"]), int(row["end_frame"])
            if not 0 <= start <= end or any(start <= last and end >= first for first, last in intervals[video]):
                raise ValueError(f"Invalid or overlapping interval: {sample_id}")
            region = int(row["roi_x"]), int(row["roi_y"]), int(row["roi_side"])
            if row["group"] not in ("external_standard", "external_variant", "webcam") or not row["person"] or not row["source"]:
                raise ValueError(f"Invalid group, source or person: {sample_id}")
            segments.append(Segment(sample_id, row["source"], row["group"], row["person"], video,
                                    gesture_number(row["expected"]), start, end, region))
            sample_ids.add(sample_id)
            intervals[video].append((start, end))
    return segments


def timed_prediction(predict, crop):
    start = time.perf_counter_ns()
    result = predict(crop)
    return result, (time.perf_counter_ns() - start) / 1e6


def measure_frame(crop, metadata, mobile, mediapipe, timestamp=None, mp_first=True):
    if mp_first:
        mp_result, mp_ms = timed_prediction(lambda image: mediapipe.predict(image, timestamp), crop)
        mobile_result, mobile_ms = timed_prediction(mobile.predict, crop)
    else:
        mobile_result, mobile_ms = timed_prediction(mobile.predict, crop)
        mp_result, mp_ms = timed_prediction(lambda image: mediapipe.predict(image, timestamp), crop)
    return {**metadata, "mediapipe": mp_result.count, "mediapipe_state": mp_result.state,
            "mediapipe_extended": ",".join(mp_result.extended) if mp_result.extended is not None else None,
            "mediapipe_ms": mp_ms, "mobilenet": mobile_result.count, "mobilenet_state": mobile_result.state,
            "mobilenet_score": mobile_result.score, "mobilenet_ms": mobile_ms}


def evaluate_images(rows, archive, mobile, task, rules):
    cases, frames = [], []
    with MediaPipeRunner(task, video=False, thresholds=rules) as mediapipe:
        for i, (row, image) in enumerate(zip(rows, load_square_images(archive, rows), strict=True)):
            crop = cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2BGR)
            meta = {"sample_id": row["sample_id"], "group": "hagrid_holdout", "source": "hagrid", "person": row["user_id"],
                    "expected": gesture_number(row["label"]), "frame": 0, "time_ms": 0.0}
            frame = measure_frame(crop, meta, mobile, mediapipe, mp_first=i % 2 == 0)
            cases.append(summarize_interval([frame]))
            frames.append(frame)
    print(f"Measured {len(cases)} held-out images", flush=True)
    return cases, frames


def evaluate_videos(segments, mobile, task, rules):
    cases, frames = [], []
    files = defaultdict(list)
    for segment in segments:
        files[segment.file].append(segment)
    for path, group in files.items():
        with VideoReader(path) as video:
            for segment in sorted(group, key=lambda row: row.start):
                interval = []
                region = video.region(segment.region)
                if segment.group == "webcam" and video.recorded_region is not None and region != video.recorded_region:
                    raise ValueError("The webcam interval does not use its recorded square")
                # Reset tracking for each labelled interval. Both systems see only the same valid pose frames.
                with MediaPipeRunner(task, video=True, thresholds=rules) as mediapipe:
                    for index, timestamp, frame in video.frames(segment.start, segment.end):
                        meta = {"sample_id": segment.sample_id, "group": segment.group, "source": segment.source,
                                "person": segment.person, "expected": segment.expected, "frame": index, "time_ms": timestamp}
                        interval.append(measure_frame(crop_region(frame, region), meta, mobile, mediapipe,
                                                      timestamp - video.time_ms(segment.start), mp_first=len(cases) % 2 == 0))
                cases.append(summarize_interval(interval))
                frames.extend(interval)
                print(f"Measured {segment.sample_id}: {len(interval)} frames", flush=True)
    return cases, frames


def export_rows(path, rows):
    if not rows:
        return
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            values = dict(row)
            if "expected" in values:
                values["expected"] = "empty" if values["expected"] is None else values["expected"]
            for method in METHODS:
                if method in values and values[method] is None:
                    values[method] = "no_number"
            writer.writerow(values)


def create_report(cases, frames):
    reports, sources = {}, {}
    for group in dict.fromkeys(row["group"] for row in cases):
        selected = [row for row in cases if row["group"] == group]
        selected_frames = [row for row in frames if row["group"] == group]
        reports[group] = summarize(selected, selected_frames, independent_images=group == "hagrid_holdout")
        if group != "hagrid_holdout":
            sources[group] = {source: summarize([row for row in selected if row["source"] == source],
                                                [row for row in selected_frames if row["source"] == source])
                              for source in dict.fromkeys(row["source"] for row in selected)}
    return reports, sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selection", default=DEFAULT_SELECTION)
    parser.add_argument("--model-path", default=DEFAULT_LANDMARKER)
    parser.add_argument("--video-manifest", action="append", default=[])
    parser.add_argument("--download-missing", action="store_true", help="Download missing videos named by their public manifest URLs")
    parser.add_argument("--skip-images", action="store_true")
    parser.add_argument("--device", choices=("cpu", "mps", "auto"), default="cpu")
    parser.add_argument("--output", required=True, help="New results directory")
    args = parser.parse_args()
    output = project_path(args.output)
    if output.exists():
        parser.error("The results directory already exists; choose a new --output")
    if args.skip_images and not args.video_manifest:
        parser.error("No evaluation data specified")
    torch.set_num_threads(4)
    selection, checkpoint, rules = load_selection(args.selection)
    mobile = MobileNetRunner(checkpoint, args.device)
    task = landmarker_file(args.model_path)
    if sha256_file(task) != selection["mediapipe"]["model_sha256"]:
        raise ValueError("Hand Landmarker differs from the selected model")
    segments = read_segments(args.video_manifest, args.download_missing)
    config = load_config()
    holdout = project_path("metadata/comparison_holdout.csv")
    archive = project_path(config["dataset"]["archive"])
    if not args.skip_images:
        summary = json.loads(project_path("metadata/comparison_squares.json").read_text())
        if (sha256_file(holdout) != summary["comparison_holdout"]["sha256"]
                or sha256_file(archive) != summary["archive_sha256"]):
            raise ValueError("The frozen test data have changed")
        rows = load_manifest(holdout)
        documentation = json.loads(project_path(config["dataset"]["documentation_sources"]).read_text())["images"]
        validate_holdout(rows, load_manifest(config["paths"]["manifest"]) + load_manifest("metadata/training_expansion.csv"), documentation)

    # Warm up both implementations before timing. Each labelled video interval still starts with fresh tracking.
    blank = np.full((224, 224, 3), 127, dtype=np.uint8)
    with MediaPipeRunner(task, video=True, thresholds=rules) as mediapipe:
        for i in range(5):
            mobile.predict(blank)
            mediapipe.predict(blank, i * 33)

    cases, frames = [], []
    if not args.skip_images:
        cases, frames = evaluate_images(rows, archive, mobile, task, rules)
    if segments:
        video_cases, video_frames = evaluate_videos(segments, mobile, task, rules)
        cases.extend(video_cases)
        frames.extend(video_frames)
    groups, sources = create_report(cases, frames)
    report = {"selection_sha256": sha256_file(project_path(args.selection)),
              "mobilenet": selection["mobilenet"]["selected"], "mediapipe": selection["mediapipe"]["selected"],
              "mediapipe_model_sha256": sha256_file(task),
              "environment": {"python": sys.version.split()[0], "torch": str(torch.__version__), "torchvision": str(torchvision.__version__),
                              "mediapipe": mp.__version__, "opencv": cv2.__version__, "platform": platform.platform(),
                              "mobilenet_device": str(mobile.device), "torch_threads": torch.get_num_threads(), "mediapipe_device": "CPU"},
              "image_manifest_sha256": None if args.skip_images else sha256_file(holdout),
              "video_manifest_sha256": [sha256_file(project_path(Path(path).expanduser())) for path in args.video_manifest],
              "groups": groups, "video_sources": sources}
    output.mkdir(parents=True, exist_ok=False)
    export_rows(output / "decisions.csv", cases)
    export_rows(output / "frame_predictions.csv", frames)
    write_json(output / "metrics.json", report)
    from .benchmark_figures import export_figures, export_selection_figure
    export_figures(output, groups)
    export_selection_figure(output, selection)
    print(json.dumps({group: {"cases": metrics["cases"], **{method: metrics[method]["positive_accuracy"] for method in METHODS}}
                      for group, metrics in groups.items()}, indent=2), flush=True)


if __name__ == "__main__":
    main()
