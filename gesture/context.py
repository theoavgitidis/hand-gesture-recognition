"""Use real image context to vary how much of a square the hand occupies."""
import io
import json
import math
import zipfile
from pathlib import Path

from PIL import Image
from torch.utils.data import Dataset

from .data import ImageTransform, intersects, padded_box


WIDE_FACTOR = 1.7
POSITION_FACTOR = 1.35
POSITION_OFFSET = 0.1
CONTEXT_SQUARES = (("tight_square", 1, (0, 0)), ("wide_square", WIDE_FACTOR, (0, 0)))
TRAIN_POSITION_SQUARES = tuple(
    (name, POSITION_FACTOR, (x, y))
    for name, x, y in (("left", -POSITION_OFFSET, 0), ("right", POSITION_OFFSET, 0),
                      ("up", 0, -POSITION_OFFSET), ("down", 0, POSITION_OFFSET))
)
VALIDATION_POSITION_SQUARES = (("center", POSITION_FACTOR, (0, 0)),) + tuple(
    (name, POSITION_FACTOR, (x, y))
    for name, x, y in (("top_left", -POSITION_OFFSET, -POSITION_OFFSET),
                      ("top_right", POSITION_OFFSET, -POSITION_OFFSET),
                      ("bottom_left", -POSITION_OFFSET, POSITION_OFFSET),
                      ("bottom_right", POSITION_OFFSET, POSITION_OFFSET))
)


def square_crop(box, factor, offset):
    left, top, right, bottom = box
    side = math.ceil(factor * max(right - left, bottom - top))
    x = (left + right - side) // 2 + round(offset[0] * side)
    y = (top + bottom - side) // 2 + round(offset[1] * side)
    return x, y, x + side, y + side


def camera_views(archive, rows, squares=CONTEXT_SQUARES):
    """Yield the original crop and valid square views for each row in order."""
    with zipfile.ZipFile(archive) as source:
        names = {Path(name).stem: name for name in source.namelist() if name.endswith(".jpg")}
        annotations = {}
        for label in {row["source_label"] for row in rows if row["negative_type"] != "background"}:
            path = next(name for name in source.namelist() if name.endswith(f"/ann_train_val/{label}.json"))
            annotations[label] = json.loads(source.read(path))
        for row in rows:
            image_id = row["source_image_id"]
            original = json.loads(row["crop_box"])
            with Image.open(io.BytesIO(source.read(names[image_id]))) as image:
                rgb = image.convert("RGB")
            training_crop = rgb.crop(original)
            if row["negative_type"] == "background":
                yield training_crop, *((None,) * len(squares))
                continue
            width, height = rgb.size
            hand = int(row["sample_id"].rsplit("-hand", 1)[1])
            boxes = annotations[row["source_label"]][image_id]["bboxes"]
            other_hands = [padded_box(box, width, height, 0) for index, box in enumerate(boxes) if index != hand]
            views = []
            for _, factor, offset in squares:
                box = square_crop(original, factor, offset)
                inside = box[0] >= 0 and box[1] >= 0 and box[2] <= width and box[3] <= height
                contains_hand = (box[0] <= original[0] and box[1] <= original[1]
                                 and box[2] >= original[2] and box[3] >= original[3])
                valid = inside and contains_hand and all(not intersects(box, other) for other in other_hands)
                views.append(rgb.crop(box) if valid else None)
            yield training_crop, *views


class CameraContextDataset(Dataset):
    def __init__(self, archive, rows, classes, preprocessing, squares=CONTEXT_SQUARES, augment=False):
        indices = {label: index for index, label in enumerate(classes)}
        self.samples = []
        view_names = ("training_crop", *(name for name, _, _ in squares))
        self.view_counts = dict.fromkeys(view_names, 0)
        self.transform = ImageTransform(preprocessing, augment=augment, flip=augment)
        for row, views in zip(rows, camera_views(archive, rows, squares), strict=True):
            target = indices[row["label"]]
            for name, image in zip(view_names, views, strict=True):
                self.view_counts[name] += image is not None
                self.samples.append((views[0] if image is None else image, target))

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, index):
        image, target = self.samples[index]
        return self.transform(image), target
