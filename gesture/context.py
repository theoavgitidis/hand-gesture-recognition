"""Use real image context to vary how much of a square the hand occupies."""
import io
import json
import math
import zipfile
from pathlib import Path

from PIL import Image
from torch.utils.data import Dataset

from .data import ImageTransform, intersects, padded_box


VIEWS = ("training_crop", "tight_square", "wide_square")
WIDE_FACTOR = 1.7


def centered_square(box, factor):
    left, top, right, bottom = box
    side = math.ceil(factor * max(right - left, bottom - top))
    x = (left + right - side) // 2
    y = (top + bottom - side) // 2
    return x, y, x + side, y + side


def camera_views(archive, rows):
    """Yield the original crop and any valid centered squares for each row in order."""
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
                yield training_crop, None, None
                continue
            width, height = rgb.size
            hand = int(row["sample_id"].rsplit("-hand", 1)[1])
            boxes = annotations[row["source_label"]][image_id]["bboxes"]
            other_hands = [padded_box(box, width, height, 0) for index, box in enumerate(boxes) if index != hand]
            squares = []
            for factor in (1, WIDE_FACTOR):
                box = centered_square(original, factor)
                inside = box[0] >= 0 and box[1] >= 0 and box[2] <= width and box[3] <= height
                valid = inside and all(not intersects(box, other) for other in other_hands)
                squares.append(rgb.crop(box) if valid else None)
            yield training_crop, *squares


class CameraContextDataset(Dataset):
    def __init__(self, archive, rows, classes, preprocessing):
        indices = {label: index for index, label in enumerate(classes)}
        self.samples = []
        self.view_counts = dict.fromkeys(VIEWS, 0)
        self.transform = ImageTransform(preprocessing)
        for row, views in zip(rows, camera_views(archive, rows), strict=True):
            target = indices[row["label"]]
            for name, image in zip(VIEWS, views, strict=True):
                self.view_counts[name] += image is not None
                self.samples.append((views[0] if image is None else image, target))

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, index):
        image, target = self.samples[index]
        return self.transform(image), target
