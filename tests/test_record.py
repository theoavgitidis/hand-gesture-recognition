"""Simulate the webcam and keyboard, but encode and decode actual MP4 files."""
import json
from unittest.mock import Mock

import cv2
import numpy as np
import pytest

from gesture import record
from gesture.roi import square


def test_mobilenet_square():
    assert square(1280, 720) == (406, 126, 468)
    assert square(720, 1280) == (126, 406, 468)
    assert square(101, 80, 0.5) == (30, 20, 40)
    for value in (0, 0.001, 1.01):
        with pytest.raises(ValueError):
            square(640, 480, value)


def fake_camera(monkeypatch, keys):
    camera = Mock()
    camera.isOpened.return_value = True
    camera.get.return_value = 0
    camera.read.side_effect = [(True, np.zeros((240, 320, 3), dtype=np.uint8)) for _ in keys]
    times = iter(i * 40_000_000 for i in range(len(keys)))
    monkeypatch.setattr(record.time, "monotonic_ns", lambda: next(times))
    capture = cv2.VideoCapture
    monkeypatch.setattr(cv2, "VideoCapture", lambda source: camera if source == 0 else capture(source))
    monkeypatch.setattr(cv2, "waitKey", Mock(side_effect=list(map(ord, keys))))
    monkeypatch.setattr(cv2, "getWindowProperty", lambda *_: 1)
    monkeypatch.setattr(cv2, "imshow", Mock())
    monkeypatch.setattr(cv2, "destroyAllWindows", Mock())
    return camera


def test_record_multiple_clips_without_overlays(monkeypatch, tmp_path):
    capture = cv2.VideoCapture
    camera = fake_camera(monkeypatch, "3 5 n q")
    record.record(0, tmp_path)
    camera.release.assert_called_once()
    cv2.destroyAllWindows.assert_called_once()
    assert tuple(cv2.imshow.call_args.args[1][42, 82]) == (0, 220, 0)

    files = sorted(tmp_path.glob("*/*.json"))
    assert len(files) == 2
    for path, label, times in zip(files, ("three", "empty"), ([0, 40, 80], [0, 40]), strict=True):
        info = json.loads(path.read_text())
        assert info["expected"] == label
        assert not info["interrupted"]
        assert info["roi"] == {"x": 82, "y": 42, "side": 156}
        assert info["frame_times_ms"] == times
        assert info["fps"] == 30
        video = capture(str(path.parent / info["video"]))
        try:
            for _ in times:
                ok, frame = video.read()
                assert ok and frame.shape == (240, 320, 3)
                assert frame.max() < 10
            assert not video.read()[0]
        finally:
            video.release()


def test_preview_does_not_save(monkeypatch, tmp_path):
    camera = fake_camera(monkeypatch, "0q")
    record.record(0, tmp_path)
    assert not list(tmp_path.iterdir())
    camera.release.assert_called_once()


def test_camera_failure_closes_active_clip(monkeypatch, tmp_path):
    camera = fake_camera(monkeypatch, "  ")
    camera.read.side_effect = [(True, np.zeros((240, 320, 3), dtype=np.uint8)), (False, None)]
    with pytest.raises(RuntimeError, match="Kein Kamerabild"):
        record.record(0, tmp_path)
    camera.release.assert_called_once()
    info = json.loads(next(tmp_path.glob("*/*.json")).read_text())
    assert info["expected"] is None
    assert info["interrupted"]
    assert info["frame_times_ms"] == [0]


def test_invalid_region_rejected_before_opening_camera(monkeypatch, tmp_path):
    monkeypatch.setattr(cv2, "VideoCapture", Mock())
    with pytest.raises(ValueError, match="roi-fraction"):
        record.record(0, tmp_path, 1.1)
    cv2.VideoCapture.assert_not_called()
