"""Read stored video frames and apply the same fixed region used by the webcam recorder."""
import json
import math
from pathlib import Path

import cv2

from .roi import DEFAULT_FRACTION, square


def parse_region(value):
    try:
        x, y, side = map(int, value.split(","))
        return x, y, side
    except ValueError as error:
        raise ValueError("A region must be x,y,side in pixels") from error


def validate_region(region, width, height):
    x, y, side = region
    if not (x >= 0 and y >= 0 and side > 0 and x + side <= width and y + side <= height):
        raise ValueError(f"Square {region} is outside the {width}x{height} video")
    return region


def crop_region(frame, region):
    x, y, side = validate_region(region, frame.shape[1], frame.shape[0])
    return frame[y:y + side, x:x + side]


class VideoReader:
    """Decode in frame order. Recording timestamps take precedence over the nominal video FPS."""
    def __init__(self, path):
        self.path = Path(path).expanduser()
        self.capture = cv2.VideoCapture(str(self.path))
        try:
            if not self.capture.isOpened():
                raise ValueError(f"Could not open video: {self.path}")
            self.width = int(self.capture.get(cv2.CAP_PROP_FRAME_WIDTH))
            self.height = int(self.capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
            self.fps = self.capture.get(cv2.CAP_PROP_FPS)
            self.frame_count = int(self.capture.get(cv2.CAP_PROP_FRAME_COUNT))
            if min(self.width, self.height, self.frame_count) <= 0 or not math.isfinite(self.fps) or self.fps <= 0:
                raise ValueError(f"Invalid video dimensions, duration or frame rate: {self.path}")
            self.recorded_region, self.recorded_times = None, None
            sidecar = self.path.with_suffix(".json")
            if sidecar.exists():
                info = json.loads(sidecar.read_text())
                if "frame_times_ms" in info:
                    times = info["frame_times_ms"]
                    if (info["video"] != self.path.name or info["width"] != self.width or info["height"] != self.height
                            or len(times) != self.frame_count or not all(math.isfinite(time) for time in times)
                            or times[0] != 0 or any(a >= b for a, b in zip(times, times[1:]))):
                        raise ValueError(f"Recording sidecar does not match the video: {sidecar}")
                    self.recorded_times = times
                    roi = info["roi"]
                    self.recorded_region = validate_region((roi["x"], roi["y"], roi["side"]), self.width, self.height)
            self.next_frame = 0
        except BaseException:
            self.capture.release()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *error):
        self.capture.release()

    def region(self, explicit=None, fraction=None):
        if explicit is not None:
            return validate_region(explicit, self.width, self.height)
        if fraction is None and self.recorded_region is not None:
            return self.recorded_region
        return square(self.width, self.height, DEFAULT_FRACTION if fraction is None else fraction)

    def time_ms(self, index):
        return self.recorded_times[index] if self.recorded_times is not None else index * 1000 / self.fps

    def frames(self, start=0, end=None):
        end = self.frame_count - 1 if end is None else end
        if not self.next_frame <= start <= end < self.frame_count:
            raise ValueError(f"Invalid or backward frame interval {start}..{end} for {self.path}")
        # Sequential grabbing avoids codec-dependent random seek offsets.
        while self.next_frame < start:
            if not self.capture.grab():
                raise ValueError(f"Video ended before frame {start}: {self.path}")
            self.next_frame += 1
        while self.next_frame <= end:
            index = self.next_frame
            ok, frame = self.capture.read()
            if not ok or frame.shape[:2] != (self.height, self.width):
                raise ValueError(f"Could not decode frame {index}: {self.path}")
            self.next_frame += 1
            yield index, self.time_ms(index), frame
