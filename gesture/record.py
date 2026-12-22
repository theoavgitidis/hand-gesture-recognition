"""Record clean webcam clips with the MobileNet square in the preview only."""
import argparse
import math
import tempfile
import time
from datetime import datetime
from pathlib import Path

import cv2

from .common import project_path, write_json
from .roi import DEFAULT_FRACTION, draw_square, square, validate_fraction

LABELS = {ord(key): label for key, label in zip("012345n", (
    "fist", "one", "peace", "three", "four", "palm", "empty"
), strict=True)}
WINDOW = "Gesten aufnehmen"


class Clip:
    def __init__(self, path, size, fps, region, label):
        self.path = path
        self.size = size
        self.fps = fps
        self.region = region
        self.label = label
        self.timestamps = []
        self.writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, size)
        if not self.writer.isOpened():
            self.writer.release()
            raise RuntimeError(f"MP4-Aufnahme konnte nicht gestartet werden: {path}")

    def append(self, frame, timestamp):
        if frame.shape[:2] != self.size[::-1]:
            raise RuntimeError("Bildgröße hat sich während der Aufnahme geändert.")
        if not self.timestamps:
            self.start = timestamp
        self.writer.write(frame)
        self.timestamps.append(round((timestamp - self.start) / 1e6, 3))

    def finish(self, *, interrupted=False):
        self.writer.release()
        # VideoWriter.write does not report dropped frames. Keep labels and times aligned.
        video = cv2.VideoCapture(str(self.path))
        try:
            if (not self.timestamps or not video.isOpened()
                    or video.get(cv2.CAP_PROP_FRAME_COUNT) != len(self.timestamps)
                    or (video.get(cv2.CAP_PROP_FRAME_WIDTH), video.get(cv2.CAP_PROP_FRAME_HEIGHT)) != self.size):
                raise RuntimeError(f"Aufnahme unvollständig oder Bildgröße verändert: {self.path}")
        finally:
            video.release()
        x, y, side = self.region
        write_json(self.path.with_suffix(".json"), {
            "video": self.path.name, "expected": self.label, "interrupted": interrupted,
            "width": self.size[0], "height": self.size[1], "fps": self.fps,
            "roi": {"x": x, "y": y, "side": side},
            "frame_times_ms": self.timestamps,
        })
        print(f"Gespeichert: {self.path} ({len(self.timestamps)} Bilder)")


def preview(frame, region, label, clip):
    view = frame.copy()
    draw_square(view, region)
    if clip is None:
        lines = ["0-5: Pose | n: leeres Bild | Leertaste: Start | q: Ende",
                 f"Vorgabe: {label or 'ohne Label'}"]
    else:
        lines = [f"REC  {clip.timestamps[-1] / 1000:.1f} s  |  {label or 'ohne Label'}",
                 "Leertaste: Speichern | q: Speichern und beenden"]
    for i, line in enumerate(lines):
        pos = (12, 28 + i * 26)
        cv2.putText(view, line, pos, cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4, cv2.LINE_AA)
        cv2.putText(view, line, pos, cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.imshow(WINDOW, view)


def record(index, output, fraction=DEFAULT_FRACTION):
    validate_fraction(fraction)
    camera = cv2.VideoCapture(index)
    session = clip = label = None
    number = 0
    interrupted = True
    try:
        if not camera.isOpened():
            raise RuntimeError("Kamera nicht verfügbar. Kamerafreigabe und --camera prüfen.")
        while True:
            ok, frame = camera.read()
            timestamp = time.monotonic_ns()
            if not ok:
                raise RuntimeError("Kein Kamerabild empfangen.")
            height, width = frame.shape[:2]
            region = square(width, height, fraction)
            if clip is not None:
                clip.append(frame, timestamp)
            preview(frame, region, label, clip)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q") or cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                interrupted = False
                break
            if clip is None and key in LABELS:
                label = LABELS[key]
            if key != ord(" "):
                continue
            if clip is not None:
                finished, clip = clip, None
                finished.finish()
                label = None
                continue
            if session is None:
                output.mkdir(parents=True, exist_ok=True)
                session = Path(tempfile.mkdtemp(prefix=datetime.now().strftime("%Y%m%d-%H%M%S-"), dir=output))
            number += 1
            path = session / f"{number:03d}-{label or 'clip'}.mp4"
            fps = camera.get(cv2.CAP_PROP_FPS)
            if not math.isfinite(fps) or fps <= 0:
                fps = 30.0
            clip = Clip(path, (width, height), fps, region, label)
            clip.append(frame, timestamp)
    finally:
        camera.release()
        try:
            if clip is not None:
                clip.finish(interrupted=interrupted)
        finally:
            cv2.destroyAllWindows()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--output", type=Path, default=project_path("captures"), help="Directory for new sessions")
    parser.add_argument("--roi-fraction", type=float, default=DEFAULT_FRACTION)
    args = parser.parse_args()
    try:
        record(args.camera, args.output.expanduser(), args.roi_fraction)
    except KeyboardInterrupt:
        return
    except (OSError, RuntimeError, ValueError, cv2.error) as error:
        raise SystemExit(str(error)) from error


if __name__ == "__main__":
    main()
