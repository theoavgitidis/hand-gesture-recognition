"""Checks for leakage, colour handling and frozen-feature training."""
import copy
import hashlib
import io
import json
import zipfile
from collections import Counter

import numpy as np
import pytest
import torch
from PIL import Image

from gesture.common import load_config
from gesture.context import CONTEXT_SQUARES, TRAIN_POSITION_SQUARES, CameraContextDataset
from gesture.data import ImageTransform, camera_image, padded_box, validate_manifest
from gesture.model import GestureModel, load_checkpoint
from gesture.prepare import background_box, restore_crops, subject_split
from gesture.train import TrainingPoolSampler


def manifest_fixture():
    classes = load_config()["classes"]
    rows = []
    for split in ("train", "val", "test"):
        for label in classes:
            for kind in (["other_hand", "background"] if label == "no_gesture" else [""]):
                identifier = f"{split}-{label}-{kind}"
                rows.append({"sample_id": identifier, "user_id": identifier, "source_image_id": identifier,
                             "source_sha256": identifier, "split": split, "label": label, "negative_type": kind})
    return classes, rows


@pytest.mark.parametrize("key", ["user_id", "source_image_id", "source_sha256"])
def test_manifest_rejects_leakage(key):
    classes, rows = manifest_fixture()
    validate_manifest(rows, classes)
    rows[-1][key] = rows[0][key]
    with pytest.raises(ValueError, match="leakage"):
        validate_manifest(rows, classes)


def test_manifest_requires_both_negative_types():
    classes, rows = manifest_fixture()
    rows = [row for row in rows if not (row["split"] == "test" and row["negative_type"] == "background")]
    with pytest.raises(ValueError, match="negative subtype"):
        validate_manifest(rows, classes)


def test_rgb_camera_contract_and_padding():
    config = load_config()["preprocessing"]
    transform = ImageTransform(config)
    rgb = np.zeros((40, 80, 3), dtype=np.uint8)
    rgb[:, :, 0] = 255
    from_file = transform(Image.fromarray(rgb))
    from_camera = transform(camera_image(rgb[:, :, ::-1]))
    torch.testing.assert_close(from_file, from_camera, rtol=0, atol=0)
    expected = torch.tensor([(1 - config["mean"][0]) / config["std"][0],
                             -config["mean"][1] / config["std"][1], -config["mean"][2] / config["std"][2]])
    torch.testing.assert_close(from_file[:, 112, 112], expected)
    assert from_file.shape == (3, 224, 224)
    assert padded_box([0.25, 0.25, 0.5, 0.5], 100, 100, 0.2) == (15, 15, 85, 85)


def test_background_regions_and_subject_groups():
    assert background_box(200, 200, [(0, 0, 200, 200)], "seed") is None
    assert background_box(200, 200, [], "seed") is not None
    ratios = [0.7, 0.15, 0.15]
    for index in range(100):
        user = f"user{index}"
        assert subject_split(user, 42, ratios) == subject_split(user, 42, ratios)
        assert subject_split(user, 42, ratios, {user}) != "test"


@pytest.mark.parametrize("hidden_size", [0, 128])
def test_frozen_features_and_checkpoint_roundtrip(tmp_path, hidden_size):
    torch.set_num_threads(2)
    torch.manual_seed(42)
    model = GestureModel(pretrained=False, hidden_size=hidden_size)
    before = {name: value.clone() for name, value in model.features.state_dict().items()}
    model.train()
    inputs = torch.rand(2, 3, 64, 64)
    torch.nn.functional.cross_entropy(model(inputs), torch.tensor([0, 1])).backward()
    assert all(parameter.grad is not None for parameter in model.head.parameters())
    assert all(parameter.grad is None for parameter in model.features.parameters())
    assert not model.features.training
    for name, value in model.features.state_dict().items():
        torch.testing.assert_close(value, before[name], rtol=0, atol=0)
    config = load_config()
    if hidden_size:
        config["model"]["hidden_size"] = hidden_size
    path = tmp_path / "model.pt"
    payload = {"format_version": 1, "state_dict": copy.deepcopy(model.state_dict()), "classes": config["classes"],
               "preprocessing": config["preprocessing"]}
    if hidden_size:
        payload["config"] = config
    torch.save(payload, path)
    restored, checkpoint = load_checkpoint(path, torch.device("cpu"))
    assert checkpoint["classes"] == config["classes"]
    torch.testing.assert_close(model.eval()(inputs), restored(inputs), rtol=0, atol=0)


def test_comparison_rejects_different_datasets(tmp_path):
    from gesture.evaluate import export_comparison
    config = load_config()
    config["paths"]["results"] = str(tmp_path)
    for name in config["variants"]:
        folder = tmp_path / name
        folder.mkdir()
        (folder / "training.json").write_text(json.dumps({"manifest_sha256": name, "initial_head_sha256": "same"}))
    with pytest.raises(ValueError, match="different manifests"):
        export_comparison(config)


def test_frozen_crops_can_be_restored_without_reselecting(tmp_path):
    content = io.BytesIO()
    Image.new("RGB", (40, 30), (200, 30, 20)).save(content, format="JPEG")
    data = content.getvalue()
    archive = tmp_path / "source.zip"
    with zipfile.ZipFile(archive, "w") as source:
        source.writestr("dataset/source-image.jpg", data)
    destination = tmp_path / "restored.png"
    row = {"source_image_id": "source-image", "source_sha256": hashlib.sha256(data).hexdigest(),
           "path": str(destination), "crop_box": "[5,5,25,20]"}
    assert restore_crops(archive, [row]) == 1
    assert Image.open(destination).size == (20, 15)
    assert restore_crops(archive, [row]) == 0


def test_camera_context_keeps_second_hands_out_and_preserves_background(tmp_path):
    photo = io.BytesIO()
    Image.new("RGB", (100, 100), "green").save(photo, format="JPEG")
    archive = tmp_path / "source.zip"
    with zipfile.ZipFile(archive, "w") as source:
        for stem in ("one-hand", "two-hands"):
            source.writestr(f"dataset/{stem}.jpg", photo.getvalue())
        source.writestr("dataset/ann_train_val/peace.json", json.dumps({
            "one-hand": {"bboxes": [[0.45, 0.45, 0.1, 0.1]]},
            "two-hands": {"bboxes": [[0.45, 0.45, 0.1, 0.1], [0.65, 0.45, 0.1, 0.1]]},
        }))
    rows = [{"sample_id": f"{stem}-hand0", "source_image_id": stem, "crop_box": "[40,40,60,60]",
             "label": "peace", "source_label": "peace", "negative_type": ""}
            for stem in ("one-hand", "two-hands")]
    rows.append({"sample_id": "one-hand-background", "source_image_id": "one-hand", "crop_box": "[5,5,25,25]",
                 "label": "no_gesture", "source_label": "peace", "negative_type": "background"})
    config = load_config()
    dataset = CameraContextDataset(archive, rows, config["classes"], config["preprocessing"])
    assert dataset.view_counts == {"training_crop": 3, "tight_square": 2, "wide_square": 1}
    assert [target for _, target in dataset.samples] == [config["classes"].index("peace")] * 6 + [6] * 3
    shifted = CameraContextDataset(archive, rows, config["classes"], config["preprocessing"],
                                   (*CONTEXT_SQUARES, *TRAIN_POSITION_SQUARES))
    assert shifted.view_counts["left"] == 2
    assert shifted.view_counts["right"] == 1
    assert len(shifted) == 7 * len(rows)


def test_training_pool_keeps_original_class_and_subtype_counts_per_epoch():
    base = [{"label": label, "negative_type": subtype}
            for label, subtype in (("peace", ""), ("four", ""), ("no_gesture", "other_hand"),
                                   ("no_gesture", "background"))]
    pool = base + [base[0]] * 4 + [base[2]] * 2
    sampler = TrainingPoolSampler(base, pool, views_per_row=3, seed=42)
    repeat = TrainingPoolSampler(base, pool, views_per_row=3, seed=42)
    expected = Counter({(row["label"], row["negative_type"]): 3 for row in base})
    for _ in range(4):
        indices = list(sampler)
        assert indices == list(repeat)
        assert len(indices) == len(set(indices)) == len(sampler) == 12
        rows = [pool[index // 3] for index in indices]
        assert Counter((row["label"], row["negative_type"]) for row in rows) == expected
