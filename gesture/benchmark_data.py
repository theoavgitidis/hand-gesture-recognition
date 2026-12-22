"""Freeze common RGB squares for model selection and a new subject-disjoint test."""
import argparse
import csv
import hashlib
import io
import json
import math
import random
import zipfile
from collections import Counter
from pathlib import Path

import networkx as nx
from PIL import Image, UnidentifiedImageError
from torch.utils.data import Dataset

from .common import load_config, project_path, sha256_file, write_json
from .data import ImageTransform, intersects, load_manifest, padded_box, validate_manifest
from .prepare import background_box


FIELDS = ("sample_id", "source_image_id", "source_sha256", "user_id", "source_label",
          "label", "negative_type", "split", "crop_box")
HAND_SQUARE_FACTOR = 1.5
MIN_SHORT_SIDE = 24
MIN_LONG_SIDE = 48


class HaGRIDSource:
    def __init__(self, archive):
        self.archive = archive
        self.images = {Path(name).stem: name for name in archive.namelist() if name.endswith(".jpg")}
        self.annotations = {}

    def annotation(self, label):
        if label not in self.annotations:
            name = next(name for name in self.archive.namelist() if name.endswith(f"/ann_train_val/{label}.json"))
            self.annotations[label] = json.loads(self.archive.read(name))
        return self.annotations[label]

    def image(self, image_id, expected_sha=None):
        content = self.archive.read(self.images[image_id])
        digest = hashlib.sha256(content).hexdigest()
        if expected_sha and digest != expected_sha:
            raise ValueError(f"Source image checksum differs: {image_id}")
        with Image.open(io.BytesIO(content)) as image:
            return image.convert("RGB"), digest

    def image_ids(self, label):
        return sorted(image_id for image_id, path in self.images.items() if f"/train_val_{label}/" in path)


def hand_square(box, other_boxes, width, height):
    """Use real context where available and neutral padding only if needed to fit the hand."""
    dimensions = box[2] * width, box[3] * height
    if min(dimensions) < MIN_SHORT_SIDE or max(dimensions) < MIN_LONG_SIDE:
        return None
    left, top, right, bottom = padded_box(box, width, height, 0)
    hand_side = max(right - left, bottom - top)
    side = max(hand_side, min(math.ceil(HAND_SQUARE_FACTOR * hand_side), width, height))
    x = min(max((left + right - side) // 2, 0), width - side) if side <= width else (width - side) // 2
    y = min(max((top + bottom - side) // 2, 0), height - side) if side <= height else (height - side) // 2
    crop = x, y, x + side, y + side
    if any(intersects(crop, padded_box(other, width, height, 0)) for other in other_boxes):
        return None
    return crop


def square_crop_for_hand(source, image_id, source_label, hand, size):
    annotation = source.annotation(source_label)[image_id]
    boxes = annotation["bboxes"]
    return hand_square(boxes[hand], [box for i, box in enumerate(boxes) if i != hand], *size)


def validation_squares(source, base):
    rows = []
    for row in base:
        if row["split"] != "val" or row["negative_type"] == "other_hand":
            continue
        image, _ = source.image(row["source_image_id"], row["source_sha256"])
        if row["negative_type"] == "background":
            crop = json.loads(row["crop_box"])
        else:
            hand = int(row["sample_id"].rsplit("-hand", 1)[1])
            crop = square_crop_for_hand(source, row["source_image_id"], row["source_label"], hand, image.size)
        if crop is not None:
            rows.append({**{key: row[key] for key in FIELDS}, "crop_box": json.dumps(crop, separators=(",", ":"))})
    return rows


def fresh_squares(source, config, previous, documentation, samples_per_class):
    """One example per previously unused person, no test-data reuse or replacement sampling."""
    excluded_people = {row["user_id"] for row in previous} | {row["source_user_id"] for row in documentation}
    excluded_images = {row["source_image_id"] for row in previous} | {row["source_image_id"] for row in documentation}
    excluded_digests = {row["source_sha256"] for row in previous} | {row["sha256"] for row in documentation}
    positives = config["classes"][:-1]
    candidates = []
    for label in positives:
        annotations = source.annotation(label)
        candidates.extend((label, image_id) for image_id in source.image_ids(label)
                          if image_id in annotations and image_id not in excluded_images and annotations[image_id].get("user_id")
                          and annotations[image_id]["user_id"] not in excluded_people
                          and annotations[image_id].get("labels", []).count(label) == 1)
    random.Random(f'{config["seed"]}:fresh-square').shuffle(candidates)
    pools = {label: {} for label in config["classes"]}
    rejected = Counter()
    digest_people = {}
    for source_label, image_id in candidates:
        annotation = source.annotation(source_label)[image_id]
        user = annotation["user_id"]
        if user in pools[source_label] and user in pools["no_gesture"]:
            continue
        boxes, labels = annotation["bboxes"], annotation["labels"]
        if len(boxes) != len(labels):
            rejected["annotation"] += 1
            continue
        try:
            image, digest = source.image(image_id)
            if digest in excluded_digests or digest_people.get(digest, user) != user:
                rejected["duplicate"] += 1
                continue
            digest_people[digest] = user
            width, height = image.size
            hand = labels.index(source_label)
            target_crop = square_crop_for_hand(source, image_id, source_label, hand, image.size)
            hand_boxes = [padded_box(box, width, height, config["dataset"]["box_margin"]) for box in boxes]
            background_crop = background_box(width, height, hand_boxes, f'{config["seed"]}:fresh:{image_id}')
        except (UnidentifiedImageError, OSError, ValueError):
            rejected["image_or_box"] += 1
            continue
        for label, crop, suffix, subtype in ((source_label, target_crop, f"hand{hand}", ""),
                                             ("no_gesture", background_crop, "background", "background")):
            if crop is None:
                rejected[f"no_square_{label}"] += 1
                continue
            pools[label].setdefault(user, {"sample_id": f"{image_id}-{suffix}", "source_image_id": image_id,
                                         "source_sha256": digest, "user_id": user, "source_label": source_label,
                                         "label": label, "negative_type": subtype, "split": "test",
                                         "crop_box": json.dumps(crop, separators=(",", ":"))})

    # Assign unique subjects to the class quotas simultaneously. A greedy class-by-class draw
    # can use people who are the only eligible candidates for a subsequent class.
    graph = nx.DiGraph()
    for label, people in pools.items():
        graph.add_edge("source", ("class", label), capacity=samples_per_class)
        for user in people:
            graph.add_edge(("class", label), ("person", user), capacity=1)
            graph.add_edge(("person", user), "sink", capacity=1)
    total, flow = nx.maximum_flow(graph, "source", "sink", flow_func=nx.algorithms.flow.edmonds_karp)
    if total != samples_per_class * len(pools):
        raise ValueError(f"Cannot fill fresh quotas: assigned {total}; eligible people by class: "
                         f"{ {label: len(people) for label, people in pools.items()} }")
    rows = [pools[label][user] for label in pools for (_, user), amount in flow[("class", label)].items() if amount]
    rows.sort(key=lambda row: (config["classes"].index(row["label"]), row["sample_id"]))
    return rows, dict(rejected)


def validate_validation(rows, base):
    original = {row["sample_id"]: row for row in base if row["split"] == "val" and row["negative_type"] != "other_hand"}
    ids = set()
    for row in rows:
        sample = row["sample_id"]
        if sample in ids or sample not in original or any(row[key] != original[sample][key] for key in FIELDS if key != "crop_box"):
            raise ValueError("Comparison validation must use only the original validation samples")
        ids.add(sample)
    if not ids:
        raise ValueError("Comparison validation is empty")


def validate_holdout(rows, previous, documentation):
    if not rows:
        raise ValueError("The fresh test is empty")
    excluded = {key: {row[key] for row in previous} for key in ("source_image_id", "user_id", "source_sha256")}
    for row in documentation:
        excluded["user_id"].add(row["source_user_id"])
        excluded["source_image_id"].add(row["source_image_id"])
        excluded["source_sha256"].add(row["sha256"])
    for row in rows:
        if row["split"] != "test" or row["negative_type"] == "other_hand":
            raise ValueError("Unexpected split or negative subtype in the fresh test")
        for key, values in excluded.items():
            if row[key] in values:
                raise ValueError(f"Fresh test overlap: {key}")
            values.add(row[key])


def load_square_images(archive, rows):
    """Yield the exact RGB crops for every paired measurement."""
    with zipfile.ZipFile(archive) as source_zip:
        source = HaGRIDSource(source_zip)
        for row in rows:
            image, _ = source.image(row["source_image_id"], row["source_sha256"])
            left, top, right, bottom = json.loads(row["crop_box"])
            if not (left < right and top < bottom and right - left == bottom - top
                    and intersects((left, top, right, bottom), (0, 0, image.width, image.height))):
                raise ValueError(f'Invalid square of {row["sample_id"]}')
            rgb = Image.new("RGB", (right - left, bottom - top), (127, 127, 127))
            clipped = (max(0, left), max(0, top), min(image.width, right), min(image.height, bottom))
            rgb.paste(image.crop(clipped), (clipped[0] - left, clipped[1] - top))
            yield rgb


class SquareImageDataset(Dataset):
    def __init__(self, archive, rows, classes, preprocessing):
        self.images = list(load_square_images(archive, rows))
        self.targets = [classes.index(row["label"]) for row in rows]
        self.transform = ImageTransform(preprocessing)

    def __len__(self):
        return len(self.targets)

    def __getitem__(self, index):
        return self.transform(self.images[index]), self.targets[index]


def write_index(path, rows):
    if path.exists():
        if load_manifest(path) != rows:
            raise ValueError(f"Refusing to replace a different frozen index: {path}")
        return
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples-per-class", type=int, default=70)
    args = parser.parse_args()
    if args.samples_per_class < 1:
        parser.error("--samples-per-class must be positive")
    config = load_config()
    base = load_manifest(config["paths"]["manifest"])
    extra = load_manifest("metadata/training_expansion.csv")
    validate_manifest(base + extra, config["classes"])
    documentation = json.loads(project_path(config["dataset"]["documentation_sources"]).read_text())["images"]
    archive = project_path(config["dataset"]["archive"])
    archive_sha = sha256_file(archive)
    if archive_sha != config["dataset"]["archive_sha256"]:
        raise ValueError("The source archive has changed")
    with zipfile.ZipFile(archive) as source_zip:
        source = HaGRIDSource(source_zip)
        validation = validation_squares(source, base)
        holdout, rejected = fresh_squares(source, config, base + extra, documentation, args.samples_per_class)
        padding = {}
        for name, rows in (("comparison_validation", validation), ("comparison_holdout", holdout)):
            count = 0
            for row in rows:
                image, _ = source.image(row["source_image_id"], row["source_sha256"])
                left, top, right, bottom = json.loads(row["crop_box"])
                count += int(left < 0 or top < 0 or right > image.width or bottom > image.height)
            padding[name] = count
    validate_validation(validation, base)
    validate_holdout(holdout, base + extra, documentation)
    root = project_path("metadata")
    summary = {"archive_sha256": archive_sha, "seed": config["seed"], "hand_square_factor": HAND_SQUARE_FACTOR,
               "minimum_hand_short_side": MIN_SHORT_SIDE, "minimum_hand_long_side": MIN_LONG_SIDE,
               "excluded_base_sha256": sha256_file(project_path(config["paths"]["manifest"])),
               "excluded_expansion_sha256": sha256_file(root / "training_expansion.csv"), "fresh_rejections": rejected}
    for name, rows in (("comparison_validation", validation), ("comparison_holdout", holdout)):
        path = root / f"{name}.csv"
        write_index(path, rows)
        summary[name] = {"sha256": sha256_file(path), "samples": len(rows),
                         "persons": len({row["user_id"] for row in rows}), "padded_samples": padding[name],
                         "counts": dict(Counter(row["label"] for row in rows))}
    write_json(root / "comparison_squares.json", summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
