"""One image contract shared by datasets, files and webcam frames."""
import csv
import math
from collections import defaultdict

import torch
from PIL import Image, ImageOps
from torch.utils.data import Dataset
from torchvision import transforms

from .common import project_path


def padded_box(box, width, height, margin):
    x, y, w, h = box
    if not all(math.isfinite(v) for v in box) or w <= 0 or h <= 0:
        raise ValueError("Invalid hand box")
    if min(x, y) < 0 or x + w > 1.001 or y + h > 1.001:
        raise ValueError("Hand box outside image")
    return (max(0, math.floor((x - margin * w) * width)),
            max(0, math.floor((y - margin * h) * height)),
            min(width, math.ceil((x + w * (1 + margin)) * width)),
            min(height, math.ceil((y + h * (1 + margin)) * height)))


def intersects(a, b):
    return max(a[0], b[0]) < min(a[2], b[2]) and max(a[1], b[1]) < min(a[3], b[3])


def square_image(image, fill):
    image = image.convert("RGB")
    width, height = image.size
    side = max(width, height)
    return ImageOps.expand(image, ((side - width) // 2, (side - height) // 2,
                                  (side - width + 1) // 2, (side - height + 1) // 2), fill=tuple(fill))


class ImageTransform:
    def __init__(self, config, augment=False, flip=False):
        self.config = config
        augmentations = [
            transforms.RandomRotation(config["rotation_degrees"], interpolation=transforms.InterpolationMode.BILINEAR, fill=tuple(config["fill"])),
            transforms.ColorJitter(brightness=config["brightness"], contrast=config["contrast"]),
        ]
        if flip:
            augmentations.append(transforms.RandomHorizontalFlip())
        self.augmentation = transforms.Compose(augmentations) if augment else None
        self.tensor = transforms.Compose([transforms.ToTensor(), transforms.Normalize(config["mean"], config["std"])])

    def __call__(self, image):
        image = square_image(image, self.config["fill"])
        if self.augmentation:
            image = self.augmentation(image)
        image = image.resize((self.config["image_size"], self.config["image_size"]), Image.Resampling.BILINEAR)
        return self.tensor(image)


def camera_image(frame):
    """OpenCV BGR to Pillow RGB; no horizontal reflection is applied."""
    return Image.fromarray(frame[:, :, ::-1].copy())


def load_manifest(path):
    with project_path(path).open(newline="") as handle:
        return list(csv.DictReader(handle))


def validate_manifest(rows, classes):
    """Catch leakage even when different crops of one image have different IDs."""
    if not rows:
        raise ValueError("Empty manifest")
    owners = {key: {} for key in ("user_id", "source_image_id", "source_sha256")}
    sample_ids = set()
    counts = defaultdict(lambda: defaultdict(int))
    subtypes = defaultdict(set)
    for row in rows:
        split = row["split"]
        if split not in ("train", "val", "test") or row["label"] not in classes:
            raise ValueError("Unknown split or label")
        if row["sample_id"] in sample_ids:
            raise ValueError("Duplicate sample ID")
        sample_ids.add(row["sample_id"])
        for key, mapping in owners.items():
            value = row[key]
            if not value:
                raise ValueError(f"Missing {key}")
            if value in mapping and mapping[value] != split:
                raise ValueError(f"Cross-split leakage: {key}")
            mapping[value] = split
        counts[split][row["label"]] += 1
        if row["label"] == "no_gesture":
            subtypes[split].add(row["negative_type"])
    for split in ("train", "val", "test"):
        if set(counts[split]) != set(classes):
            raise ValueError(f"Missing classes in {split}")
        if subtypes[split] != {"other_hand", "background"}:
            raise ValueError(f"Missing negative subtype in {split}")
    return {split: dict(values) for split, values in counts.items()}


class GestureDataset(Dataset):
    def __init__(self, rows, classes, preprocessing, augment=False):
        self.rows = rows
        self.class_indices = {name: index for index, name in enumerate(classes)}
        self.transform = ImageTransform(preprocessing, augment)

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, index):
        row = self.rows[index]
        with Image.open(project_path(row["path"])) as image:
            tensor = self.transform(image)
        return tensor, torch.tensor(self.class_indices[row["label"]], dtype=torch.long)
