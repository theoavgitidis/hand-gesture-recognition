"""Build reproducible subject-disjoint crops directly from the pinned ZIP."""
import argparse
import csv
import hashlib
import io
import json
import random
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image, UnidentifiedImageError

from .common import ROOT, download, load_config, project_path, sha256_file, write_json
from .data import intersects, load_manifest, padded_box, validate_manifest

SPLITS = ("train", "val", "test")
FIELDS = ("sample_id", "path", "source_image_id", "source_sha256", "user_id", "source_label", "label", "negative_type", "split", "crop_box")


def subject_split(user_id, seed, ratios, documentation_users=()):
    value = int(hashlib.sha256(f"{seed}:{user_id}".encode()).hexdigest()[:16], 16) / 2**64
    split = "train" if value < ratios[0] else "val" if value < sum(ratios[:2]) else "test"
    return "train" if split == "test" and user_id in documentation_users else split


def quotas(total, ratios):
    train, val = round(total * ratios[0]), round(total * ratios[1])
    return dict(zip(SPLITS, (train, val, total - train - val)))


def background_box(width, height, hand_boxes, seed):
    rng = random.Random(seed)
    for _ in range(40):
        side = max(48, int(min(width, height) * rng.uniform(0.25, 0.45)))
        if side > min(width, height):
            return None
        x, y = rng.randrange(width - side + 1), rng.randrange(height - side + 1)
        box = (x, y, x + side, y + side)
        if not any(intersects(box, hand) for hand in hand_boxes):
            return box
    return None


def restore_crops(archive, rows):
    """Rebuild local images from the published manifest without selecting new data."""
    missing = []
    for row in rows:
        path = project_path(row["path"])
        try:
            with Image.open(path) as image:
                image.verify()
        except (FileNotFoundError, OSError):
            missing.append(row)
    if not missing:
        return 0
    with zipfile.ZipFile(archive) as source:
        names = {Path(name).stem: name for name in source.namelist() if name.endswith(".jpg")}
        for row in missing:
            content = source.read(names[row["source_image_id"]])
            if hashlib.sha256(content).hexdigest() != row["source_sha256"]:
                raise ValueError("Source image differs from the frozen manifest")
            path = project_path(row["path"])
            path.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(io.BytesIO(content)) as image:
                image.convert("RGB").crop(json.loads(row["crop_box"])).save(path)
    return len(missing)


def prepare(config, overwrite=False):
    manifest_path = project_path(config["paths"]["manifest"])
    summary_path = project_path(config["paths"]["summary"])
    dataset = config["dataset"]
    filename = Path(dataset["archive"]).name
    url = f'https://huggingface.co/datasets/{dataset["repository"]}/resolve/{dataset["revision"]}/{filename}'
    archive = download(url, project_path(dataset["archive"]), dataset["archive_sha256"], dataset["archive_bytes"])
    if manifest_path.exists() and not overwrite:
        rows = load_manifest(config["paths"]["manifest"])
        validate_manifest(rows, config["classes"])
        summary = json.loads(summary_path.read_text())
        if summary["manifest_sha256"] != sha256_file(manifest_path) or summary["data_settings"] != dataset:
            raise ValueError("Frozen manifest or data settings changed; use a new dataset/experiment explicitly")
        restored = restore_crops(archive, rows)
        print(f"Frozen manifest preserved; restored {restored} crops; {len(rows)} samples ready.", flush=True)
        return
    source_info = json.loads(project_path(dataset["documentation_sources"]).read_text())
    documentation_users = {row["source_user_id"] for row in source_info["images"]}
    positive = config["classes"][:-1]
    if config["classes"][-1] != "no_gesture":
        raise ValueError("The final class must be no_gesture")
    labels = positive + dataset["negative_labels"]
    pools = defaultdict(list)
    rejected = Counter()
    source_digests = {}
    digest_split = {}
    crops_dir = project_path(config["paths"]["crops"])
    crops_dir.mkdir(parents=True, exist_ok=True)
    print("Indexing annotation-matched source images...", flush=True)
    with zipfile.ZipFile(archive) as source:
        names = source.namelist()
        for label in labels:
            annotation_path = next(name for name in names if name.endswith(f"/ann_train_val/{label}.json"))
            annotations = json.loads(source.read(annotation_path))
            image_names = sorted(name for name in names if f"/train_val_{label}/" in name and name.endswith(".jpg"))
            for name in image_names:
                image_id = Path(name).stem
                annotation = annotations.get(image_id)
                if not annotation or not annotation.get("user_id") or len(annotation.get("bboxes", [])) != len(annotation.get("labels", [])):
                    rejected["missing_or_incomplete_annotation"] += 1
                    continue
                user_id = annotation["user_id"]
                split = subject_split(user_id, config["seed"], dataset["split_ratios"], documentation_users)
                try:
                    with Image.open(io.BytesIO(source.read(name))) as image:
                        width, height = image.size
                except (UnidentifiedImageError, OSError):
                    rejected["unreadable_image"] += 1
                    continue
                try:
                    hand_boxes = [padded_box(box, width, height, dataset["box_margin"]) for box in annotation["bboxes"]]
                except ValueError:
                    rejected["invalid_box"] += 1
                    continue
                common = {"archive_path": name, "source_image_id": image_id, "user_id": user_id, "source_label": label, "split": split}
                for index, (box, hand_label) in enumerate(zip(annotation["bboxes"], annotation["labels"])):
                    if hand_label != label:
                        continue
                    if min(box[2] * width, box[3] * height) < dataset["minimum_hand_pixels"]:
                        rejected["small_hand"] += 1
                        continue
                    project_label = label if label in positive else "no_gesture"
                    subtype = "" if label in positive else "other_hand"
                    sample = {**common, "label": project_label, "negative_type": subtype, "crop_box": list(hand_boxes[index]), "sample_id": f"{image_id}-hand{index}"}
                    pools[(split, project_label, subtype)].append(sample)
                if label in positive:
                    box = background_box(width, height, hand_boxes, f'{config["seed"]}:{image_id}')
                    if box:
                        pools[(split, "no_gesture", "background")].append({**common, "label": "no_gesture", "negative_type": "background", "crop_box": list(box), "sample_id": f"{image_id}-background"})
                    else:
                        rejected["no_clear_background_region"] += 1
            print(f"Indexed {label}: {len(image_names)} images", flush=True)

        rows = []
        shortfalls = []
        requests = [(label, "", dataset["samples_per_class"]) for label in positive]
        requests += [("no_gesture", "other_hand", dataset["negative_hand_samples"]), ("no_gesture", "background", dataset["negative_background_samples"])]
        for label, subtype, total in requests:
            for split, requested in quotas(total, dataset["split_ratios"]).items():
                candidates = sorted(pools[(split, label, subtype)], key=lambda row: row["sample_id"])
                rng = random.Random(f'{config["seed"]}:{split}:{label}:{subtype}')
                rng.shuffle(candidates)
                selected = 0
                for candidate in candidates:
                    if selected >= requested:
                        break
                    name = candidate["archive_path"]
                    content = source.read(name)
                    digest = source_digests.setdefault(name, hashlib.sha256(content).hexdigest())
                    if digest in digest_split and digest_split[digest] != split:
                        rejected["cross_subject_duplicate_image"] += 1
                        continue
                    digest_split[digest] = split
                    path = crops_dir / f'{candidate["sample_id"]}.png'
                    with Image.open(io.BytesIO(content)) as image:
                        image.convert("RGB").crop(candidate["crop_box"]).save(path)
                    row = {key: candidate[key] for key in FIELDS if key in candidate}
                    row.update(path=path.relative_to(ROOT).as_posix(), source_sha256=digest, crop_box=json.dumps(candidate["crop_box"], separators=(",", ":")))
                    rows.append(row)
                    selected += 1
                if selected < requested:
                    shortfalls.append({"split": split, "label": label, "negative_type": subtype, "requested": requested, "actual": selected})

    rows.sort(key=lambda row: (SPLITS.index(row["split"]), config["classes"].index(row["label"]), row["sample_id"]))
    counts = validate_manifest(rows, config["classes"])
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with manifest_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    summary = {
        "source_dataset": dataset["repository"], "revision": dataset["revision"], "archive_sha256": dataset["archive_sha256"],
        "manifest_sha256": sha256_file(manifest_path), "seed": config["seed"], "classes": config["classes"],
        "total_samples": len(rows), "counts": counts,
        "users_per_split": {split: len({row["user_id"] for row in rows if row["split"] == split}) for split in SPLITS},
        "negative_subtypes": {split: dict(Counter(row["negative_type"] for row in rows if row["split"] == split and row["label"] == "no_gesture")) for split in SPLITS},
        "negative_source_labels": dict(Counter(row["source_label"] for row in rows if row["negative_type"] == "other_hand")),
        "rejected": dict(rejected), "shortfalls": shortfalls, "documentation_users_excluded_from_test": sorted(documentation_users),
        "data_settings": dataset,
    }
    write_json(summary_path, summary)
    print(json.dumps({"total_samples": len(rows), "counts": counts, "shortfalls": shortfalls}, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/experiment.json")
    parser.add_argument("--overwrite", action="store_true", help="Select new data instead of restoring the existing manifest; use new run names afterwards")
    args = parser.parse_args()
    prepare(load_config(args.config), args.overwrite)


if __name__ == "__main__":
    main()
