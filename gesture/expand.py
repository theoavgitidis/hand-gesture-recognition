"""Select additional HaGRID training rows without changing the frozen manifest."""
import argparse
import csv
import hashlib
import io
import json
import random
import zipfile
from collections import Counter
from pathlib import Path

from PIL import Image, UnidentifiedImageError

from .common import load_config, project_path, sha256_file, write_json
from .data import load_manifest, padded_box, validate_manifest
from .prepare import FIELDS, background_box, subject_split


def select_expansion(config, base, archive):
    settings = config["dataset"]
    seed = config["seed"]
    classes = config["classes"]
    positives = set(classes) - {"no_gesture"}
    labels = [*classes[:-1], *settings["negative_labels"]]
    crops = Path(config["paths"]["crops"])
    people = {row["user_id"]: row["split"] for row in base}
    seen_sources = {row["source_image_id"] for row in base}
    seen_digests = {row["source_sha256"] for row in base}
    hands, backgrounds, other_hands = [], [], []

    def make_row(common, suffix, label, subtype, box):
        sample_id = f'{common["source_image_id"]}-{suffix}'
        return {**common, "sample_id": sample_id, "path": (crops / f"{sample_id}.png").as_posix(),
                "label": label, "negative_type": subtype, "crop_box": json.dumps(box, separators=(",", ":"))}

    with zipfile.ZipFile(archive) as source:
        names = source.namelist()
        for label in labels:
            path = next(name for name in names if name.endswith(f"/ann_train_val/{label}.json"))
            annotations = json.loads(source.read(path))
            for name in sorted(name for name in names if f"/train_val_{label}/" in name and name.endswith(".jpg")):
                image_id = Path(name).stem
                annotation = annotations.get(image_id, {})
                user = annotation.get("user_id")
                if image_id in seen_sources or not user:
                    continue
                split = people.get(user) or subject_split(user, seed, settings["split_ratios"])
                if split != "train":
                    continue
                boxes, targets = annotation.get("bboxes", []), annotation.get("labels", [])
                if len(boxes) != len(targets) or label not in targets:
                    continue
                content = source.read(name)
                try:
                    with Image.open(io.BytesIO(content)) as image:
                        width, height = image.size
                    padded = [padded_box(box, width, height, settings["box_margin"]) for box in boxes]
                except (UnidentifiedImageError, OSError, ValueError):
                    continue
                hand = next((index for index, (box, target) in enumerate(zip(boxes, targets, strict=True))
                             if target == label and min(box[2] * width, box[3] * height) >= settings["minimum_hand_pixels"]), None)
                if hand is None:
                    continue
                digest = hashlib.sha256(content).hexdigest()
                if digest in seen_digests:
                    continue
                seen_sources.add(image_id)
                seen_digests.add(digest)
                common = {"source_image_id": image_id, "source_sha256": digest, "user_id": user,
                          "source_label": label, "split": "train"}
                if label in positives:
                    hands.append(make_row(common, f"hand{hand}", label, "", padded[hand]))
                    background = background_box(width, height, padded, f"{seed}:{image_id}")
                    if background:
                        backgrounds.append(make_row(common, "background", "no_gesture", "background", background))
                else:
                    other_hands.append(make_row(common, f"hand{hand}", "no_gesture", "other_hand", padded[hand]))

    # Match the two no_gesture quotas in the original training pool.
    quotas = Counter(row["negative_type"] for row in base if row["split"] == "train" and row["label"] == "no_gesture")
    rng = random.Random(seed)
    extra = hands + rng.sample(other_hands, quotas["other_hand"]) + rng.sample(backgrounds, quotas["background"])
    return sorted(extra, key=lambda row: (classes.index(row["label"]), row["sample_id"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/experiment.json")
    parser.add_argument("--output", default="metadata/training_expansion.csv")
    args = parser.parse_args()
    config = load_config(args.config)
    base_path = project_path(config["paths"]["manifest"])
    base = load_manifest(base_path)
    validate_manifest(base, config["classes"])
    base_hash = sha256_file(base_path)
    if base_hash != json.loads(project_path(config["paths"]["summary"]).read_text())["manifest_sha256"]:
        raise ValueError("Frozen manifest differs from its published checksum")
    archive = project_path(config["dataset"]["archive"])
    if sha256_file(archive) != config["dataset"]["archive_sha256"]:
        raise ValueError("Source archive differs from the pinned dataset")
    extra = select_expansion(config, base, archive)
    validate_manifest(base + extra, config["classes"])
    out = project_path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(extra)
    result = {
        "base_manifest_sha256": base_hash,
        "expansion_sha256": sha256_file(out),
        "archive_sha256": config["dataset"]["archive_sha256"],
        "seed": config["seed"],
        "additional_samples": len(extra),
        "additional_class_counts": dict(Counter(row["label"] for row in extra)),
        "additional_negative_subtypes": dict(Counter(row["negative_type"] for row in extra if row["label"] == "no_gesture")),
        "additional_source_images": len({row["source_image_id"] for row in extra}),
        "additional_people": len({row["user_id"] for row in extra} - {row["user_id"] for row in base}),
    }
    write_json(out.with_suffix(".json"), result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
