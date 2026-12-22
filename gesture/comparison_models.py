"""Map the two systems to the shared task: a number or no number from one RGB region."""
import json
from dataclasses import dataclass
from pathlib import Path

import cv2
import mediapipe as mp

from .common import choose_device, download, project_path, sha256_file
from .data import ImageTransform, camera_image
from .finger_count import DEFAULT_THRESHOLDS, MODEL_SHA256, MODEL_URL, FingerThresholds, detect
from .model import load_checkpoint
from .predict import classify


LABELS = ("fist", "one", "peace", "three", "four", "palm")
DEFAULT_SELECTION = "results/comparison_selection.json"
DEFAULT_LANDMARKER = "data/weights/hand_landmarker.task"


def gesture_number(label):
    if label in LABELS:
        return LABELS.index(label)
    if label in ("no_gesture", "empty"):
        return None
    raise ValueError(f"Unknown gesture label: {label}")


@dataclass(frozen=True)
class Prediction:
    count: int | None
    state: str
    score: float | None = None
    extended: tuple[str, ...] | None = None


class MobileNetRunner:
    def __init__(self, path, device="cpu"):
        self.path = project_path(path)
        self.device = choose_device(device)
        self.model, self.checkpoint = load_checkpoint(self.path, self.device)
        if self.checkpoint["classes"] != [*LABELS, "no_gesture"]:
            raise ValueError("The checkpoint does not use the seven comparison classes")
        self.transform = ImageTransform(self.checkpoint["preprocessing"])

    def predict(self, crop):
        result = classify(camera_image(crop), self.model, self.transform, self.device, self.checkpoint["classes"])
        return Prediction(gesture_number(result["label"]), result["label"], result["score"])


def landmarker_file(path=DEFAULT_LANDMARKER):
    return download(MODEL_URL, project_path(Path(path).expanduser()), MODEL_SHA256, 7_819_105)


def create_landmarker(path, video):
    vision = mp.tasks.vision
    options = vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(path), delegate=mp.tasks.BaseOptions.Delegate.CPU),
        running_mode=vision.RunningMode.VIDEO if video else vision.RunningMode.IMAGE,
        num_hands=2, min_hand_detection_confidence=0.5, min_hand_presence_confidence=0.5, min_tracking_confidence=0.5,
    )
    return vision.HandLandmarker.create_from_options(options)


class MediaPipeRunner:
    def __init__(self, model_path, video, thresholds=DEFAULT_THRESHOLDS):
        self.detector = create_landmarker(model_path, video)
        self.thresholds = thresholds
        self.last_timestamp = -1

    def __enter__(self):
        return self

    def __exit__(self, *error):
        self.detector.close()

    def predict(self, crop, timestamp_ms=None):
        if timestamp_ms is not None:
            timestamp_ms = max(self.last_timestamp + 1, round(timestamp_ms))
            self.last_timestamp = timestamp_ms
        _, reading = detect(mp, cv2, self.detector, crop, timestamp_ms, self.thresholds)
        return Prediction(reading.count, reading.state, extended=reading.extended)


def load_selection(path=DEFAULT_SELECTION):
    selection = json.loads(project_path(path).read_text())
    selected = selection["mobilenet"]["selected"]
    if sha256_file(project_path(selected["checkpoint"])) != selected["sha256"]:
        raise ValueError("The selected MobileNet checkpoint checksum differs")
    return selection, selected["checkpoint"], FingerThresholds(**selection["mediapipe"]["selected"]["thresholds"])
