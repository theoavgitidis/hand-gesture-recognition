"""Open a video and run MediaPipe and MobileNet on the same square in every frame."""
import argparse
import csv
import json
import time
from pathlib import Path

import cv2
import torch

from .comparison_models import (DEFAULT_LANDMARKER, DEFAULT_SELECTION, MediaPipeRunner, MobileNetRunner,
                                landmarker_file, load_selection)
from .roi import draw_square
from .video import VideoReader, crop_region, parse_region


def draw_predictions(frame, region, mediapipe, mobilenet):
    draw_square(frame, region)
    for i, text in enumerate((f"MediaPipe: {mediapipe.count if mediapipe.count is not None else mediapipe.state}",
                              f"MobileNet: {mobilenet.count if mobilenet.count is not None else 'no gesture'}  ({mobilenet.score:.2f})",
                              "Space: pause   q: exit")):
        pos = 12, 24 + i * 26
        cv2.putText(frame, text, pos, cv2.FONT_HERSHEY_SIMPLEX, 0.62, (0, 0, 0), 4, cv2.LINE_AA)
        cv2.putText(frame, text, pos, cv2.FONT_HERSHEY_SIMPLEX, 0.62, (255, 255, 255), 1, cv2.LINE_AA)
    return frame


def play(path, mobile, task, rules, region=None, fraction=None, headless=False, max_frames=0):
    if max_frames < 0:
        raise ValueError("--max-frames must be nonnegative")
    rows = []
    try:
        with VideoReader(path) as video, MediaPipeRunner(task, video=True, thresholds=rules) as mediapipe:
            region = video.region(region, fraction)
            for index, timestamp, frame in video.frames():
                start = time.perf_counter()
                crop = crop_region(frame, region)
                mp_result = mediapipe.predict(crop, timestamp)
                net_result = mobile.predict(crop)
                rows.append({"frame": index, "time_ms": timestamp, "mediapipe": mp_result.count,
                             "mediapipe_state": mp_result.state, "mobilenet": net_result.count,
                             "mobilenet_state": net_result.state, "mobilenet_score": net_result.score})
                if not headless:
                    cv2.imshow("MediaPipe / MobileNet", draw_predictions(frame, region, mp_result, net_result))
                    delay = (video.time_ms(index + 1) - timestamp if index + 1 < video.frame_count else 1000 / video.fps)
                    key = cv2.waitKey(max(1, round(delay - 1000 * (time.perf_counter() - start)))) & 0xFF
                    if key == ord(" "):
                        key = cv2.waitKey(0) & 0xFF
                    if key == ord("q") or cv2.getWindowProperty("MediaPipe / MobileNet", cv2.WND_PROP_VISIBLE) < 1:
                        break
                if max_frames and len(rows) >= max_frames:
                    break
    finally:
        if not headless:
            cv2.destroyAllWindows()
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", type=Path, required=True)
    parser.add_argument("--selection", default=DEFAULT_SELECTION)
    parser.add_argument("--model-path", default=DEFAULT_LANDMARKER)
    parser.add_argument("--device", choices=("cpu", "mps", "auto"), default="auto")
    crop = parser.add_mutually_exclusive_group()
    crop.add_argument("--roi", help="Explicit square x,y,side in pixels")
    crop.add_argument("--roi-fraction", type=float, help="Override the recording region with a centered square")
    parser.add_argument("--headless", action="store_true", help="Process a stored video without a preview window")
    parser.add_argument("--max-frames", type=int, default=0)
    parser.add_argument("--output", type=Path, help="Write the predictions to a new CSV file")
    args = parser.parse_args()
    if args.output and args.output.exists():
        parser.error("--output already exists; choose a new file")
    torch.set_num_threads(4)
    try:
        _, checkpoint, rules = load_selection(args.selection)
        rows = play(args.video, MobileNetRunner(checkpoint, args.device), landmarker_file(args.model_path), rules,
                    parse_region(args.roi) if args.roi else None, args.roi_fraction, args.headless, args.max_frames)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
                writer.writeheader()
                writer.writerows(rows)
        print(json.dumps({"frames": len(rows), "last_prediction": rows[-1]}, indent=2))
    except KeyboardInterrupt:
        return
    except (OSError, RuntimeError, ValueError, cv2.error) as error:
        raise SystemExit(str(error)) from error


if __name__ == "__main__":
    main()
