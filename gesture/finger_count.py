"""Count extended fingers on one hand with MediaPipe image or webcam input."""
import argparse
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .common import download, project_path
from .count_trials import CountTrials, FINGERS


MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
MODEL_SHA256 = "fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1"
CHAINS = ((0, 1, 2, 3, 4), (5, 6, 7, 8), (9, 10, 11, 12), (13, 14, 15, 16), (17, 18, 19, 20))
PALM = (0, 5, 9, 13, 17, 0)
CAPTURE_DELAY_MS = 1000


@dataclass(frozen=True)
class FingerThresholds:
    pip_angle: float = 145
    dip_angle: float = 128
    long_reach: float = 1.10
    thumb_angle: float = 138
    thumb_distance: float = 0.62
    thumb_side: float = 0.10
    thumb_direction: float = 0.15


DEFAULT_THRESHOLDS = FingerThresholds()


@dataclass(frozen=True)
class FingerReading:
    state: str
    extended: tuple[str, ...] | None = None

    @property
    def count(self):
        return len(self.extended) if self.extended is not None else None

    def as_json(self):
        return {"state": self.state, "count": self.count, "extended": self.extended}


def angle(a, b, c):
    first, second = a - b, c - b
    denominator = np.linalg.norm(first) * np.linalg.norm(second)
    if denominator <= 1e-8:
        return float("nan")
    return np.degrees(np.arccos(np.clip(np.dot(first, second) / denominator, -1.0, 1.0)))


def image_pinch(pixels):
    pixels = np.asarray(pixels, dtype=float)
    if pixels.shape != (21, 2) or not np.isfinite(pixels).all():
        return False
    scale = max(np.linalg.norm(pixels[5] - pixels[17]), np.linalg.norm(pixels[9] - pixels[0]))
    return scale > 1e-8 and np.linalg.norm(pixels[4] - pixels[8]) <= 0.24 * scale


def classify_fingers(points, image_points=None, thresholds=DEFAULT_THRESHOLDS):
    """Use normalized 3D geometry with separate rules for the thumb."""
    points = np.asarray(points, dtype=float)
    if points.shape != (21, 3) or not np.isfinite(points).all():
        return FingerReading("uncertain")
    width = np.linalg.norm(points[5] - points[17])
    if width <= 1e-8:
        return FingerReading("uncertain")
    points = (points - points[0]) / width

    long_fingers = []
    for index in (5, 9, 13, 17):
        mcp, pip, dip, tip = points[index:index + 4]
        first_bend, second_bend = angle(mcp, pip, dip), angle(pip, dip, tip)
        reach = np.linalg.norm(pip)
        if reach <= 1e-8 or not np.isfinite([first_bend, second_bend]).all():
            return FingerReading("uncertain")
        long_fingers.append(first_bend >= thresholds.pip_angle and second_bend >= thresholds.dip_angle
                            and np.linalg.norm(tip) >= thresholds.long_reach * reach)

    thumb_angle = angle(*points[2:5])
    if not np.isfinite(thumb_angle):
        return FingerReading("uncertain")
    thumb, index_base, pinky_base = points[[4, 5, 17]]
    thumb_side = index_base - pinky_base
    thumb_extended = (thumb_angle >= thresholds.thumb_angle and np.linalg.norm(thumb - index_base) >= thresholds.thumb_distance
                      and np.dot(thumb - index_base, thumb_side) >= thresholds.thumb_side
                      and np.dot(thumb - points[2], thumb_side) >= thresholds.thumb_direction)
    # Confirm a pinch in the image as well as in 3D to avoid suppressing an extended thumb nearby.
    pinch = (not long_fingers[0] and image_points is not None
             and np.linalg.norm(thumb - points[8]) < 0.76 and image_pinch(image_points))
    votes = (thumb_extended and not pinch, *long_fingers)
    return FingerReading("hand", tuple(name for name, extended in zip(FINGERS, votes, strict=True) if extended))


def reading_from_detection(result, width, height, thresholds=DEFAULT_THRESHOLDS):
    hands = result.hand_world_landmarks
    if len(hands) > 1:
        return FingerReading("multiple_hands")
    if len(hands) == 1:
        pixels = [(p.x * width, p.y * height) for p in result.hand_landmarks[0]] if result.hand_landmarks else None
        return classify_fingers([(p.x, p.y, p.z) for p in hands[0]], pixels, thresholds)
    return FingerReading("uncertain" if result.hand_landmarks else "no_hand")


def draw_overlay(cv2, frame, result, reading, trial, remaining_ms=None):
    if len(result.hand_landmarks) == 1:
        height, width = frame.shape[:2]
        points = [(round(point.x * width), round(point.y * height)) for point in result.hand_landmarks[0]]
        for chain, name in zip(CHAINS, FINGERS, strict=True):
            color = (60, 170, 245)
            if trial is None and name in (reading.extended or ()):
                color = (90, 225, 75)
            for start, end in zip(chain, chain[1:]):
                cv2.line(frame, points[start], points[end], color, 3, cv2.LINE_AA)
            for idx in chain:
                cv2.circle(frame, points[idx], 4, color, -1, cv2.LINE_AA)
        for start, end in zip(PALM, PALM[1:]):
            cv2.line(frame, points[start], points[end], (220, 210, 170), 2, cv2.LINE_AA)
    frame = cv2.flip(frame, 1)
    if reading.state == "hand":
        label = "0 - closed fist" if reading.count == 0 else f"{reading.count} - " + ", ".join(reading.extended)
    else:
        label = reading.state.replace("_", " ")
    lines = [label, "q: quit"]
    if trial is not None:
        action = ("Space: start capture" if remaining_ms is None
                  else f"Hold the pose: {remaining_ms / 1000:.1f} s")
        lines = [trial.prompt(), action, "s: skip this pose  |  q: save and quit"]
    for i, line in enumerate(lines, start=1):
        org = (14, i * 32)
        cv2.putText(frame, line, org, cv2.FONT_HERSHEY_SIMPLEX, 0.62, (0, 0, 0), 4, cv2.LINE_AA)
        cv2.putText(frame, line, org, cv2.FONT_HERSHEY_SIMPLEX, 0.62, (248, 248, 248), 1, cv2.LINE_AA)
    return frame


def detect(mp, cv2, detector, frame, timestamp=None, thresholds=DEFAULT_THRESHOLDS):
    data = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    image = mp.Image(image_format=mp.ImageFormat.SRGB, data=data)
    result = detector.detect(image) if timestamp is None else detector.detect_for_video(image, timestamp)
    height, width = frame.shape[:2]
    return result, reading_from_detection(result, width, height, thresholds)


def run_camera(mp, cv2, detector, index, headless, max_frames, benchmark):
    import time

    capture = cv2.VideoCapture(index)
    window = "Finger count"
    try:
        if not capture.isOpened():
            raise RuntimeError("Could not open the camera. Check the index and macOS camera permission.")
        trial = CountTrials(benchmark) if benchmark is not None else None
        frames, timestamp = 0, -1
        capture_at = None
        while True:
            ok, frame = capture.read()
            if not ok:
                raise RuntimeError("The camera returned no frame.")
            timestamp = max(timestamp + 1, time.monotonic_ns() // 1_000_000)
            result, reading = detect(mp, cv2, detector, frame, timestamp)
            frames += 1
            if not headless:
                remaining = max(0, capture_at - timestamp) if capture_at is not None else None
                cv2.imshow(window, draw_overlay(cv2, frame, result, reading, trial, remaining))
                key = cv2.waitKey(1) & 0xFF
                if key == ord("q"):
                    break
                if trial is not None:
                    if key == ord("s") or remaining == 0:
                        trial.record(None if key == ord("s") else reading)
                        capture_at = None
                        if trial.complete:
                            break
                    elif key == ord(" ") and capture_at is None:
                        capture_at = timestamp + CAPTURE_DELAY_MS
            if max_frames and frames >= max_frames:
                break
        return trial.report() if trial is not None else reading.as_json()
    finally:
        capture.release()
        if not headless:
            cv2.destroyAllWindows()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--camera", type=int)
    source.add_argument("--image", type=Path)
    parser.add_argument("--model-path", type=Path, default=project_path("data/weights/hand_landmarker.task"),
                        help="Cache path for the pinned MediaPipe model")
    parser.add_argument("--benchmark", type=Path, help="Record a guided 32-combination webcam session to a new JSON file")
    parser.add_argument("--headless", action="store_true")
    parser.add_argument("--max-frames", type=int, default=0)
    args = parser.parse_args()
    if args.max_frames < 0 or (args.headless and args.max_frames < 1):
        parser.error("--headless requires a positive --max-frames")
    if args.camera is None and (args.benchmark or args.headless or args.max_frames):
        parser.error("Benchmark and frame settings require --camera")
    if args.benchmark and args.headless:
        parser.error("The guided benchmark requires the camera window")

    import cv2
    import mediapipe as mp

    model = download(MODEL_URL, args.model_path.expanduser(), MODEL_SHA256, 7_819_105)
    vision = mp.tasks.vision
    mode = vision.RunningMode.IMAGE if args.image is not None else vision.RunningMode.VIDEO
    opts = vision.HandLandmarkerOptions(base_options=mp.tasks.BaseOptions(model_asset_path=str(model)),
                                        running_mode=mode, num_hands=2)
    try:
        with vision.HandLandmarker.create_from_options(opts) as detector:
            if args.image is not None:
                frame = cv2.imread(str(args.image))
                if frame is None:
                    raise ValueError(f"Unable to read image: {args.image}")
                _, reading = detect(mp, cv2, detector, frame)
                result = reading.as_json()
            else:
                result = run_camera(mp, cv2, detector, args.camera, args.headless, args.max_frames, args.benchmark)
            print(json.dumps(result, indent=2))
    except KeyboardInterrupt:
        return
    except (OSError, RuntimeError, ValueError, cv2.error) as error:
        raise SystemExit(str(error)) from error


if __name__ == "__main__":
    main()
