import json
import time
from types import SimpleNamespace

import numpy as np
import pytest

from gesture import finger_count
from gesture.count_trials import COMBINATIONS, FINGERS, CountTrials
from gesture.finger_count import FingerReading, classify_fingers


def hand_points(extended):
    points = np.zeros((21, 3))
    for offset, x, name in zip((5, 9, 13, 17), (0.75, 0.25, -0.25, -0.75), FINGERS[1:], strict=True):
        joint = (x, 1.0, 0)
        pip = (x, 1.35, 0)
        end = ((x, 1.60, 0), (x, 1.90, 0)) if name in extended else ((x, 1.27, 0.20), (x, 1.10, 0.23))
        points[offset:offset + 4] = (joint, pip, *end)
    if "thumb" in extended:
        points[1:5] = ((0.5, 0.2, 0), (1.0, 0.4, 0), (1.35, 0.53, 0), (1.70, 0.66, 0))
    else:
        points[1:5] = ((0.5, 0.2, 0), (0.65, 0.50, 0), (0.48, 0.65, 0.1), (0.36, 0.67, 0.2))
    return points


@pytest.mark.parametrize("extended", [(), ("thumb",), ("index", "pinky"), ("thumb", "index", "middle"), FINGERS])
def test_counts_finger_combinations_independently_of_position_scale_and_rotation(extended):
    points = hand_points(extended)
    rotated = points @ np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]])
    assert classify_fingers(rotated * 0.2 + [5, 7, -3]) == FingerReading("hand", extended)


def test_pinched_thumb_needs_close_tips_in_the_image():
    points = hand_points(("thumb", "middle", "ring", "pinky"))
    visible = points[:, :2].copy()
    assert classify_fingers(points, visible).count == 4
    visible[8] = visible[4]
    assert classify_fingers(points, visible) == FingerReading("hand", ("middle", "ring", "pinky"))


def test_trials_treat_no_hand_and_fist_separately_and_check_exact_combinations(tmp_path):
    assert len(set(COMBINATIONS)) == len(COMBINATIONS) == 32
    report_file = tmp_path / "webcam.json"
    trials = CountTrials(report_file)
    trials.record(FingerReading("no_hand"))    # Expected closed fist.
    trials.record(FingerReading("hand", ("pinky",)))  # Expected thumb, correct count but wrong finger.
    trials.record(None)                      # Skip one pose.
    for _ in COMBINATIONS[3:]:
        trials.record(None)
    trials.record(FingerReading("no_hand"))   # Correct empty frame.
    data = json.loads(report_file.read_text())
    assert data["finished"]
    assert data["summary"] == {"attempted": 2, "skipped": 30, "correct_count": 1,
                               "correct_fingers": 0, "empty_frame_correct": True}
    assert data["trials"][0]["count_correct"] is False
    assert data["trials"][1]["count_correct"] is True
    assert data["trials"][1]["fingers_correct"] is False
    with pytest.raises(FileExistsError):
        CountTrials(report_file)


def test_guided_camera_samples_after_countdown_and_can_skip_during_it(monkeypatch, tmp_path):
    timestamps = iter((0, 900, 1000, 1100, 1250, 1300))
    keys = iter((ord(" "), -1, -1, ord(" "), ord("s"), ord("q")))
    readings = iter((FINGERS, ("index",), (), FINGERS, ("thumb",), FINGERS))
    capture = SimpleNamespace(isOpened=lambda: True, read=lambda: (True, None), release=lambda: None)
    cv2 = SimpleNamespace(VideoCapture=lambda _: capture, imshow=lambda *_: None,
                          waitKey=lambda _: next(keys), destroyAllWindows=lambda: None)
    monkeypatch.setattr(time, "monotonic_ns", lambda: next(timestamps) * 1_000_000)
    monkeypatch.setattr(finger_count, "detect", lambda *_: (None, FingerReading("hand", next(readings))))
    monkeypatch.setattr(finger_count, "draw_overlay", lambda *_: None)

    report = finger_count.run_camera(None, cv2, None, 0, False, 0, tmp_path / "trial.json")

    assert report["summary"]["correct_count"] == 1
    assert report["trials"][0]["observed"]["count"] == 0
    assert report["trials"][1]["skipped"]
    assert len(report["trials"]) == 2
