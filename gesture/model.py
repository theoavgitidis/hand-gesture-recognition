"""MobileNet features, frozen by default, and a trainable gesture classifier."""
from pathlib import Path

import torch
from torch import nn
from torchvision.models import MobileNet_V3_Small_Weights, mobilenet_v3_small

from .common import download, project_path


class GestureModel(nn.Module):
    def __init__(self, class_count=7, pretrained=True, hidden_size=0):
        super().__init__()
        base = mobilenet_v3_small(weights=None)
        if pretrained:
            weights = MobileNet_V3_Small_Weights.IMAGENET1K_V1
            filename = weights.url.rsplit("/", 1)[-1]
            prefix = filename.rsplit("-", 1)[-1].split(".")[0]
            path = download(weights.url, project_path("data/weights") / filename, expected_sha256=prefix)
            base.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
        self.features = base.features
        self.pool = nn.AdaptiveAvgPool2d(1)
        self.class_count = class_count
        feature_count = base.classifier[0].in_features
        if hidden_size:
            self.head = nn.Sequential(
                nn.Linear(feature_count, hidden_size),
                nn.ReLU(),
                nn.Dropout(p=0.2),
                nn.Linear(hidden_size, class_count),
            )
        else:
            self.head = nn.Linear(feature_count, class_count)
        self.features.requires_grad_(False)
        self.features.eval()

    def train(self, mode=True):
        super().train(mode)
        # Keep the pretrained BatchNorm running statistics fixed, including during fine-tuning.
        self.features.eval()
        return self

    def unfreeze_last(self, count):
        if not 0 <= count <= len(self.features):
            raise ValueError(f"Unfreeze between 0 and {len(self.features)} feature blocks")
        self.features.requires_grad_(False)
        for index in range(len(self.features) - count, len(self.features)):
            self.features[index].requires_grad_(True)

    def extract_features(self, inputs):
        return self.pool(self.features(inputs)).flatten(1)

    def forward(self, inputs):
        return self.head(self.extract_features(inputs))


def load_checkpoint(path, device):
    checkpoint = torch.load(Path(path), map_location="cpu", weights_only=True)
    if checkpoint.get("format_version") != 1:
        raise ValueError("Unsupported checkpoint format")
    hidden_size = checkpoint.get("config", {}).get("model", {}).get("hidden_size", 0)
    model = GestureModel(len(checkpoint["classes"]), pretrained=False, hidden_size=hidden_size)
    model.load_state_dict(checkpoint["state_dict"])
    return model.to(device).eval(), checkpoint
