"""Check paired metrics, frame alignment, new-subject splits, and fine-tuning."""
import csv
import json

import cv2
import numpy as np
import pytest
import torch

from gesture.benchmark import read_segments
from gesture.benchmark_data import hand_square, validate_holdout, validate_validation
from gesture.benchmark_metrics import summarize, summarize_interval
from gesture.common import load_config, project_path, sha256_file
from gesture.data import load_manifest
from gesture.model import GestureModel
from gesture.video import VideoReader, crop_region


def frame(sample_id, expected, mediapipe, mobilenet, index=0, time_ms=0):
    return {"sample_id": sample_id, "group": "webcam", "source": "camera", "person": sample_id,
            "expected": expected, "frame": index, "time_ms": time_ms, "mediapipe": mediapipe,
            "mediapipe_state": "no_hand" if mediapipe is None else "hand", "mediapipe_ms": 4.0,
            "mobilenet": mobilenet, "mobilenet_state": "no_gesture" if mobilenet is None else "pose",
            "mobilenet_score": .9, "mobilenet_ms": 6.0}


def test_midpoint_is_temporal_and_empty_is_distinct_from_fist():
    frames = [frame("a", 4, 4, 4, 0, 0), frame("a", 4, 4, 4, 1, 40), frame("a", 4, None, 4, 2, 80),
              frame("a", 4, 4, 4, 3, 350), frame("a", 4, 4, 4, 4, 400),
              frame("b", 0, 0, None), frame("c", None, 0, None)]
    cases = [summarize_interval(frames[:5]), summarize_interval(frames[5:6]), summarize_interval(frames[6:])]
    assert cases[0]["frame"] == 2
    assert cases[0]["mediapipe_frame_accuracy"] == pytest.approx(4 / 5)
    assert cases[0]["mediapipe_switches_per_s"] == pytest.approx(5)
    report = summarize(cases, frames)
    assert report["mediapipe"]["positive_accuracy"] == .5
    assert report["mobilenet"]["positive_accuracy"] == .5
    assert report["mediapipe"]["empty_false_positive_rate"] == 1
    assert report["mobilenet"]["empty_false_positive_rate"] == 0
    assert report["mediapipe"]["confusion_matrix"][6][0] == 1
    assert report["paired_positive"]["only_mediapipe"] == report["paired_positive"]["only_mobilenet"] == 1
    # Short intervals still have midpoint decisions but yield no unstable per-second estimate.
    assert cases[1]["mediapipe_switches_per_s"] is None


def make_video(tmp_path):
    path = tmp_path / "clip.mp4"
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 25, (96, 64))
    assert writer.isOpened()
    for index in range(6):
        writer.write(np.full((64, 96, 3), index * 35, dtype=np.uint8))
    writer.release()
    path.with_suffix(".json").write_text(json.dumps({"video": path.name, "width": 96, "height": 64,
                                                   "frame_times_ms": [0, 39, 82, 125, 190, 240],
                                                   "roi": {"x": 9, "y": 5, "side": 50}}))
    return path


def test_video_interval_uses_recorded_square_and_exact_frame_times(tmp_path):
    path = make_video(tmp_path)
    with VideoReader(path) as reader:
        assert reader.region() == (9, 5, 50)
        assert reader.region(fraction=.5) == (32, 16, 32)
        frames = list(reader.frames(2, 3))
        assert [index for index, _, _ in frames] == [2, 3]
        assert [time for _, time, _ in frames] == [82, 125]
        assert crop_region(frames[0][2], reader.region()).shape == (50, 50, 3)
        assert frames[0][2].mean() == pytest.approx(70, abs=5)
        assert next(reader.frames(5, 5))[0] == 5
        with pytest.raises(ValueError, match="backward"):
            list(reader.frames(2, 3))


def test_video_manifest_rejects_overlapping_intervals(tmp_path):
    path = make_video(tmp_path)
    row = {"sample_id": "one", "source": "camera", "group": "webcam", "person": "p1", "file": path.name,
           "expected": "fist", "start_frame": 0, "end_frame": 2, "roi_x": 9, "roi_y": 5, "roi_side": 50,
           "sha256": sha256_file(path)}
    manifest = tmp_path / "segments.csv"
    with manifest.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=row.keys())
        writer.writeheader()
        writer.writerow(row)
        writer.writerow({**row, "sample_id": "two", "start_frame": 2, "end_frame": 5})
    with pytest.raises(ValueError, match="overlapping"):
        read_segments([manifest])


def test_common_square_keeps_full_hand_and_avoids_second_hand():
    box = [.3, .1, .4, .8]
    # A portrait-shaped hand in a narrow image needs horizontal neutral padding.
    assert hand_square(box, [], 80, 160) == (-24, 16, 104, 144)
    assert hand_square(box, [[.72, .2, .2, .4]], 80, 160) is None


def test_frozen_comparison_indices_are_disjoint():
    config = load_config()
    base = load_manifest(config["paths"]["manifest"])
    extra = load_manifest("metadata/training_expansion.csv")
    validation = load_manifest("metadata/comparison_validation.csv")
    holdout = load_manifest("metadata/comparison_holdout.csv")
    sources = json.loads(project_path(config["dataset"]["documentation_sources"]).read_text())["images"]
    validate_validation(validation, base)
    validate_holdout(holdout, base + extra, sources)
    assert len(holdout) == len({row["user_id"] for row in holdout}) == 490
    assert {label: sum(row["label"] == label for row in holdout) for label in config["classes"]} == dict.fromkeys(config["classes"], 70)
    with pytest.raises(ValueError, match="overlap"):
        validate_holdout(holdout + holdout[:1], base + extra, sources)


def test_fine_tuning_only_updates_selected_block_and_preserves_bn_statistics():
    torch.set_num_threads(2)
    model = GestureModel(pretrained=False, hidden_size=128)
    model.unfreeze_last(2)
    model.train()
    buffers = {name: value.clone() for name, value in model.features.named_buffers()}
    inputs = torch.rand(2, 3, 64, 64)
    torch.nn.functional.cross_entropy(model(inputs), torch.tensor([0, 1])).backward()
    for block in model.features[:-2]:
        assert all(parameter.grad is None for parameter in block.parameters())
    for block in model.features[-2:]:
        assert all(parameter.grad is not None for parameter in block.parameters())
    for name, value in model.features.named_buffers():
        torch.testing.assert_close(value, buffers[name], rtol=0, atol=0)
    assert not model.features.training
