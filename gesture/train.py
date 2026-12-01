"""Train a paired baseline or augmentation run without touching the final test."""
import argparse
import csv
import hashlib
import json
import platform
import sys
import time

import torch
from sklearn.metrics import accuracy_score, f1_score
from torch.utils.data import DataLoader

from .common import choose_device, load_config, project_path, set_seed, sha256_file, write_json
from .data import GestureDataset, load_manifest, validate_manifest
from .model import GestureModel


def run_epoch(model, loader, device, optimizer=None, deadline=float("inf")):
    model.train(optimizer is not None)
    total_loss, targets, predictions = 0.0, [], []
    for inputs, labels in loader:
        if time.monotonic() > deadline:
            raise TimeoutError("Total training-time budget exhausted")
        inputs, labels = inputs.to(device), labels.to(device)
        if optimizer:
            optimizer.zero_grad(set_to_none=True)
        with torch.set_grad_enabled(optimizer is not None):
            logits = model(inputs)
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
            "macro_f1": f1_score(targets, predictions, labels=list(range(model.head.out_features)), average="macro", zero_division=0)}


def train(config, variant, device_name="auto", run_name=None, smoke=False):
    import torchvision
    rows = load_manifest(config["paths"]["manifest"])
    validate_manifest(rows, config["classes"])
    digest = sha256_file(project_path(config["paths"]["manifest"]))
    summary = json.loads(project_path(config["paths"]["summary"]).read_text())
    if summary["manifest_sha256"] != digest or summary["data_settings"] != config["dataset"]:
        raise ValueError("Manifest or data settings differ from prepared provenance")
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
    model = GestureModel(len(config["classes"])).to(device)
    initial_head_sha = hashlib.sha256(b"".join(value.detach().cpu().numpy().tobytes() for value in model.head.state_dict().values())).hexdigest()
    loaders = {}
    for split in ("train", "val"):
        selected = [row for row in rows if row["split"] == split]
        if smoke:
            selected = [row for label in config["classes"] for row in [r for r in selected if r["label"] == label][:2]]
        data = GestureDataset(selected, config["classes"], config["preprocessing"], augment=variant == "augmentation" and split == "train")
        loaders[split] = DataLoader(data, batch_size=config["training"]["batch_size"], shuffle=split == "train",
                                    num_workers=config["training"]["num_workers"], generator=torch.Generator().manual_seed(config["seed"]))
    optimizer = torch.optim.AdamW(model.head.parameters(), lr=config["training"]["learning_rate"], weight_decay=config["training"]["weight_decay"])
    budget_path = project_path(config["paths"]["runs"]) / "training_budget.json"
    budget = json.loads(budget_path.read_text()) if budget_path.exists() else {"elapsed_seconds": 0.0, "runs": []}
    remaining = 16 * 3600 - budget["elapsed_seconds"]
    if remaining <= 0:
        raise TimeoutError("16-hour cumulative training budget exhausted")
    start = time.monotonic()
    deadline = start + remaining
    best_key = (-1.0, float("-inf"))
    history = []
    epochs = 1 if smoke else config["training"]["epochs"]
    metadata = {"run_name": name, "variant": variant, "smoke": smoke, "device": str(device), "seed": config["seed"],
                "initial_head_sha256": initial_head_sha, "manifest_sha256": digest,
                "trainable_parameters": sum(parameter.numel() for parameter in model.parameters() if parameter.requires_grad),
                "environment": {"python": sys.version.split()[0], "torch": str(torch.__version__), "torchvision": str(torchvision.__version__), "machine": platform.machine()},
                "config": config}
    print(json.dumps({"run": name, "device": str(device), "train_samples": len(loaders["train"].dataset), "val_samples": len(loaders["val"].dataset), "trainable_parameters": metadata["trainable_parameters"]}), flush=True)
    try:
        for epoch in range(1, epochs + 1):
            epoch_start = time.monotonic()
            train_metrics = run_epoch(model, loaders["train"], device, optimizer, deadline)
            val_metrics = run_epoch(model, loaders["val"], device, deadline=deadline)
            record = {"epoch": epoch, **{f"train_{key}": value for key, value in train_metrics.items()},
                      **{f"val_{key}": value for key, value in val_metrics.items()}, "seconds": time.monotonic() - epoch_start}
            history.append(record)
            key = (val_metrics["macro_f1"], -val_metrics["loss"])
            if key > best_key:
                best_key = key
                metadata.update(best_epoch=epoch, best_val_macro_f1=val_metrics["macro_f1"], best_val_loss=val_metrics["loss"])
                checkpoint = {"format_version": 1, "state_dict": {key: value.detach().cpu() for key, value in model.state_dict().items()},
                              "classes": config["classes"], "preprocessing": config["preprocessing"], "config": config,
                              "manifest_sha256": digest, "run_name": name, "variant": variant, "best_epoch": epoch}
                torch.save(checkpoint, run_dir / "best.pt")
            with (result_dir / "history.csv").open("w", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(record), lineterminator="\n")
                writer.writeheader()
                writer.writerows(history)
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
    parser.add_argument("--variant", choices=("baseline", "augmentation"), required=True)
    parser.add_argument("--device", choices=("auto", "cpu", "mps"), default="auto")
    parser.add_argument("--run-name")
    parser.add_argument("--smoke", action="store_true", help="One small train/validation epoch, stored separately")
    args = parser.parse_args()
    print(train(load_config(args.config), args.variant, args.device, args.run_name, args.smoke))


if __name__ == "__main__":
    main()
