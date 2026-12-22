"""Train a classification head or fine-tune MobileNet on training and validation data."""
import argparse
import csv
import hashlib
import json
import platform
import sys
import time
from collections import Counter, defaultdict

import torch
from sklearn.metrics import accuracy_score, f1_score
from torch.utils.data import DataLoader, Sampler, TensorDataset

from .common import choose_device, load_config, project_path, set_seed, sha256_file, write_json
from .context import CONTEXT_SQUARES, TRAIN_POSITION_SQUARES, CameraContextDataset
from .data import GestureDataset, load_manifest, validate_manifest
from .benchmark_data import SquareImageDataset, validate_validation
from .model import GestureModel, load_checkpoint


class TrainingPoolSampler(Sampler):
    """Draw the original per-class and negative-subtype quotas each epoch."""

    def __init__(self, base_rows, pool_rows, views_per_row, seed, draws_per_base_row=None):
        counts = Counter((row["label"], row["negative_type"]) for row in base_rows)
        draws = views_per_row if draws_per_base_row is None else draws_per_base_row
        if not 1 <= draws <= views_per_row:
            raise ValueError("Training draws per base sample must be between 1 and the number of views")
        self.quotas = {group: count * draws for group, count in counts.items()}
        self.groups = defaultdict(list)
        for index, row in enumerate(pool_rows):
            start = index * views_per_row
            self.groups[(row["label"], row["negative_type"])].extend(range(start, start + views_per_row))
        if self.groups.keys() != self.quotas.keys() or any(
            len(self.groups[group]) < quota for group, quota in self.quotas.items()
        ):
            raise ValueError("Training pool must cover the original class and subtype quotas")
        self.generator = torch.Generator().manual_seed(seed)
        self.seen = set()

    def __len__(self):
        return sum(self.quotas.values())

    def __iter__(self):
        selected = []
        for group, quota in self.quotas.items():
            indices = self.groups[group]
            take = torch.randperm(len(indices), generator=self.generator)[:quota].tolist()
            selected.extend(indices[index] for index in take)
        self.seen.update(selected)
        return iter([selected[index] for index in torch.randperm(len(selected), generator=self.generator).tolist()])


def run_epoch(model, loader, device, optimizer=None, deadline=float("inf"), cached_features=False):
    model.train(optimizer is not None)
    predict = model.head if cached_features else model
    total_loss, targets, predictions = 0.0, [], []
    for inputs, labels in loader:
        if time.monotonic() > deadline:
            raise TimeoutError("Total training-time budget exhausted")
        inputs, labels = inputs.to(device), labels.to(device)
        if optimizer:
            optimizer.zero_grad(set_to_none=True)
        with torch.set_grad_enabled(optimizer is not None):
            logits = predict(inputs)
            loss = torch.nn.functional.cross_entropy(logits, labels)
            if not torch.isfinite(loss):
                raise RuntimeError("Non-finite training loss")
            if optimizer:
                loss.backward()
                optimizer.step()
        total_loss += loss.item() * len(labels)
        targets.extend(labels.cpu().tolist())
        predictions.extend(logits.detach().argmax(1).cpu().tolist())
    return {"loss": total_loss / len(targets), "accuracy": accuracy_score(targets, predictions),
            "macro_f1": f1_score(targets, predictions, labels=list(range(model.class_count)), average="macro", zero_division=0)}


def cache_embeddings(model, dataset, batch_size, device, deadline):
    embeddings, targets = [], []
    for inputs, labels in DataLoader(dataset, batch_size=batch_size, generator=torch.Generator()):
        if time.monotonic() > deadline:
            raise TimeoutError("Total training-time budget exhausted")
        embeddings.append(model.extract_features(inputs.to(device)).cpu())
        targets.append(labels)
    return TensorDataset(torch.cat(embeddings), torch.cat(targets))


def train(config, variant, device_name="auto", run_name=None, smoke=False):
    import torchvision
    settings = config["training"]
    hidden_size = config["model"].get("hidden_size", 0)
    unfreeze_last = config["model"].get("unfreeze_last", 0)
    selection_metric = settings.get("selection_metric", "macro_f1")
    cache_features = settings.get("cache_features", False)
    if settings["epochs"] < 1 or hidden_size < 0:
        raise ValueError("Epochs must be positive and hidden size must be nonnegative")
    if selection_metric not in ("accuracy", "macro_f1"):
        raise ValueError("Selection metric must be accuracy or macro_f1")
    augment_context = settings.get("augment_context", False)
    if cache_features and (variant == "augmentation" or augment_context or unfreeze_last):
        raise ValueError("Feature caching requires deterministic inputs and frozen features")
    if unfreeze_last < 0 or settings.get("backbone_lr", 0.0001) <= 0 or settings["learning_rate"] <= 0:
        raise ValueError("Unfrozen block count must be nonnegative and learning rates positive")
    rows = load_manifest(config["paths"]["manifest"])
    validate_manifest(rows, config["classes"])
    digest = sha256_file(project_path(config["paths"]["manifest"]))
    summary = json.loads(project_path(config["paths"]["summary"]).read_text())
    if summary["manifest_sha256"] != digest or summary["data_settings"] != config["dataset"]:
        raise ValueError("Manifest or data settings differ from prepared provenance")
    camera_squares = {
        "camera-context": CONTEXT_SQUARES,
        "camera-position": (*CONTEXT_SQUARES, *TRAIN_POSITION_SQUARES),
    }.get(variant)
    draws = settings.get("train_views_per_row")
    validation_path = settings.get("square_validation_manifest")
    if (augment_context or draws is not None or validation_path) and camera_squares is None:
        raise ValueError("Context augmentation and square sampling settings require a camera variant")
    if validation_path and smoke:
        raise ValueError("Square validation requires a full training run")
    if camera_squares is not None:
        archive = project_path(config["dataset"]["archive"])
        if sha256_file(archive) != config["dataset"]["archive_sha256"]:
            raise ValueError("Source archive differs from the pinned dataset")
    extra_path = settings.get("extra_train_manifest")
    excluded_extra_classes = set(settings.get("excluded_extra_classes", ()))
    if excluded_extra_classes and (not extra_path or not excluded_extra_classes.issubset(config["classes"])):
        raise ValueError("Excluding added classes requires an expansion manifest and valid class names")
    extra, extra_digest = [], None
    if extra_path:
        if camera_squares is None or smoke:
            raise ValueError("Extra training rows require a full camera variant run")
        extra = load_manifest(extra_path)
        if not extra or any(row["split"] != "train" for row in extra):
            raise ValueError("The expansion must contain only additional training rows")
        extra = [row for row in extra if row["label"] not in excluded_extra_classes]
        if not extra:
            raise ValueError("The class filter removed every expansion row")
        validate_manifest(rows + extra, config["classes"])
        extra_digest = sha256_file(project_path(extra_path))
    name = run_name or (f"smoke-{variant}" if smoke else variant)
    if not name or any(char not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_" for char in name):
        raise ValueError("Run name must contain only letters, digits, '-' and '_'")
    run_dir = project_path(config["paths"]["runs"]) / name
    if run_dir.exists():
        raise FileExistsError(f"Run {name} exists; use a new --run-name")
    run_dir.mkdir(parents=True)
    result_dir = run_dir if smoke else project_path(config["paths"]["results"]) / name
    result_dir.mkdir(parents=True, exist_ok=True)
    set_seed(config["seed"])
    torch.set_num_threads(4)
    device = choose_device(device_name)
    initial_path = settings.get("initial_checkpoint")
    if initial_path:
        model, initial = load_checkpoint(project_path(initial_path), device)
        if (initial["classes"] != config["classes"] or initial["preprocessing"] != config["preprocessing"]
                or initial["manifest_sha256"] != digest or initial["config"]["model"].get("hidden_size", 0) != hidden_size):
            raise ValueError("Initial checkpoint is incompatible with the experiment")
    else:
        model = GestureModel(len(config["classes"]), hidden_size=hidden_size).to(device)
    model.unfreeze_last(unfreeze_last)
    initial_head_sha = hashlib.sha256(b"".join(value.detach().cpu().numpy().tobytes() for value in model.head.state_dict().values())).hexdigest()
    loaders = {}
    context_counts = {}
    pool_sampler = None
    for split in ("train", "val"):
        selected = [row for row in rows if row["split"] == split]
        if smoke:
            selected = [row for label in config["classes"] for row in [r for r in selected if r["label"] == label][:2]]
        sampler = None
        if (extra or draws is not None) and split == "train":
            pool = selected + extra
            pool_sampler = sampler = TrainingPoolSampler(selected, pool, len(camera_squares) + 1, config["seed"], draws)
            selected = pool
        if validation_path and split == "val":
            validation = load_manifest(validation_path)
            validate_validation(validation, rows)
            data = SquareImageDataset(archive, validation, config["classes"], config["preprocessing"])
        elif camera_squares is not None:
            data = CameraContextDataset(archive, selected, config["classes"], config["preprocessing"], camera_squares,
                                        augment=augment_context and split == "train")
            context_counts[split] = data.view_counts
        else:
            data = GestureDataset(selected, config["classes"], config["preprocessing"], augment=variant == "augmentation" and split == "train")
        loaders[split] = DataLoader(data, batch_size=settings["batch_size"], shuffle=split == "train" and sampler is None, sampler=sampler,
                                    num_workers=settings["num_workers"], generator=torch.Generator().manual_seed(config["seed"]))
    parameters = [{"params": model.head.parameters(), "lr": settings["learning_rate"]}]
    if unfreeze_last:
        parameters.append({"params": [parameter for parameter in model.features.parameters() if parameter.requires_grad],
                           "lr": settings.get("backbone_lr", 0.0001)})
    optimizer = torch.optim.AdamW(parameters, weight_decay=settings["weight_decay"])
    budget_path = project_path(config["paths"]["runs"]) / "training_budget.json"
    budget = json.loads(budget_path.read_text()) if budget_path.exists() else {"elapsed_seconds": 0.0, "runs": []}
    remaining = 16 * 3600 - budget["elapsed_seconds"]
    if remaining <= 0:
        raise TimeoutError("16-hour cumulative training budget exhausted")
    start = time.monotonic()
    deadline = start + remaining
    best_key = (-1.0, float("-inf"))
    history = []
    epochs = 1 if smoke else settings["epochs"]
    metadata = {"run_name": name, "variant": variant, "smoke": smoke, "device": str(device), "seed": config["seed"],
                "initial_head_sha256": initial_head_sha, "manifest_sha256": digest,
                "trainable_parameters": sum(parameter.numel() for parameter in model.parameters() if parameter.requires_grad),
                "environment": {"python": sys.version.split()[0], "torch": str(torch.__version__), "torchvision": str(torchvision.__version__), "machine": platform.machine()},
                "config": config, "selection_metric": selection_metric}
    if context_counts:
        metadata["context_crops"] = {"squares": camera_squares, "views_before_fallback": context_counts}
    if initial_path:
        metadata["initial_checkpoint_sha256"] = sha256_file(project_path(initial_path))
    if validation_path:
        metadata["square_validation"] = {"manifest_sha256": sha256_file(project_path(validation_path)), "samples": len(loaders["val"].dataset)}
    if pool_sampler is not None:
        metadata["training_expansion"] = {
            "manifest_sha256": extra_digest, "additional_rows": len(extra),
            "pool_views": len(loaders["train"].dataset), "views_per_epoch": len(pool_sampler),
            "optimizer_steps_per_epoch": len(loaders["train"]),
        }
    print(json.dumps({"run": name, "device": str(device), "train_samples": len(loaders["train"].dataset), "val_samples": len(loaders["val"].dataset), "trainable_parameters": metadata["trainable_parameters"]}), flush=True)
    try:
        if cache_features:
            for split, loader in loaders.items():
                data = cache_embeddings(model, loader.dataset, settings["batch_size"], device, deadline)
                sampler = pool_sampler if split == "train" else None
                loaders[split] = DataLoader(data, batch_size=settings["batch_size"],
                                            shuffle=split == "train" and sampler is None, sampler=sampler,
                                            generator=loader.generator)
        for epoch in range(1, epochs + 1):
            epoch_start = time.monotonic()
            train_metrics = run_epoch(model, loaders["train"], device, optimizer, deadline, cache_features)
            val_metrics = run_epoch(model, loaders["val"], device, deadline=deadline, cached_features=cache_features)
            record = {"epoch": epoch, **{f"train_{key}": value for key, value in train_metrics.items()},
                      **{f"val_{key}": value for key, value in val_metrics.items()}, "seconds": time.monotonic() - epoch_start}
            history.append(record)
            key = (val_metrics[selection_metric], -val_metrics["loss"])
            if key > best_key:
                best_key = key
                metadata.update(best_epoch=epoch, best_val_accuracy=val_metrics["accuracy"],
                                best_val_macro_f1=val_metrics["macro_f1"], best_val_loss=val_metrics["loss"])
                checkpoint = {"format_version": 1, "state_dict": {key: value.detach().cpu() for key, value in model.state_dict().items()},
                              "classes": config["classes"], "preprocessing": config["preprocessing"], "config": config,
                              "manifest_sha256": digest, "run_name": name, "variant": variant, "best_epoch": epoch}
                if extra_digest:
                    checkpoint["extra_train_manifest_sha256"] = extra_digest
                torch.save(checkpoint, run_dir / "best.pt")
            with (result_dir / "history.csv").open("w", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(record), lineterminator="\n")
                writer.writeheader()
                writer.writerows(history)
            if pool_sampler is not None:
                metadata["training_expansion"]["views_encountered"] = len(pool_sampler.seen)
            write_json(result_dir / "training.json", {**metadata, "epochs_completed": epoch, "training_seconds": time.monotonic() - start})
            print(json.dumps(record), flush=True)
    finally:
        duration = time.monotonic() - start
        budget["elapsed_seconds"] += duration
        budget["runs"].append({"name": name, "seconds": duration})
        write_json(budget_path, budget)
    return run_dir / "best.pt"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/experiment.json")
    parser.add_argument("--variant", choices=("baseline", "augmentation", "camera-context", "camera-position"), required=True)
    parser.add_argument("--device", choices=("auto", "cpu", "mps"), default="auto")
    parser.add_argument("--run-name")
    parser.add_argument("--epochs", type=int)
    parser.add_argument("--hidden-size", type=int, help="Width of an optional hidden layer in the classifier")
    parser.add_argument("--selection-metric", choices=("accuracy", "macro_f1"))
    parser.add_argument("--cache-features", action="store_true", help="Extract frozen features once for deterministic images")
    parser.add_argument("--initial-checkpoint", help="Warm-start a compatible saved classifier")
    parser.add_argument("--unfreeze-last", type=int, help="Number of MobileNet feature blocks to fine-tune (BatchNorm running statistics fixed)")
    parser.add_argument("--learning-rate", type=float, help="Classifier learning rate")
    parser.add_argument("--backbone-lr", type=float, help="Learning rate of the unfrozen feature blocks")
    parser.add_argument("--train-views-per-row", type=int, help="Number of views drawn per original training quota per epoch")
    parser.add_argument("--augment-context", action="store_true", help="Rotate, jitter and flip camera-context training images")
    parser.add_argument("--square-validation-manifest", help="Use the frozen common validation squares, without duplicated views")
    parser.add_argument("--extra-train-manifest", help="Draw the original class quotas from a larger, training-only pool")
    parser.add_argument("--exclude-extra-class", action="append", default=[],
                        help="Omit a class from the expansion while retaining its original training examples")
    parser.add_argument("--smoke", action="store_true", help="One small train/validation epoch, stored separately")
    args = parser.parse_args()
    config = load_config(args.config)
    if args.epochs is not None:
        config["training"]["epochs"] = args.epochs
    if args.hidden_size is not None:
        config["model"]["hidden_size"] = args.hidden_size
    if args.selection_metric is not None:
        config["training"]["selection_metric"] = args.selection_metric
    if args.cache_features:
        config["training"]["cache_features"] = True
    if args.unfreeze_last is not None:
        config["model"]["unfreeze_last"] = args.unfreeze_last
    for key in ("initial_checkpoint", "learning_rate", "backbone_lr", "train_views_per_row", "square_validation_manifest"):
        value = getattr(args, key)
        if value is not None:
            config["training"][key] = value
    if args.augment_context:
        config["training"]["augment_context"] = True
    if args.extra_train_manifest:
        config["training"]["extra_train_manifest"] = args.extra_train_manifest
    if args.exclude_extra_class:
        config["training"]["excluded_extra_classes"] = args.exclude_extra_class
    print(train(config, args.variant, args.device, args.run_name, args.smoke))


if __name__ == "__main__":
    main()
