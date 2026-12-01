"""Frozen MobileNet features and a trainable seven-class linear head."""
from pathlib import Path

import torch
from torch import nn
from torchvision.models import MobileNet_V3_Small_Weights, mobilenet_v3_small

from .common import download, project_path


class GestureModel(nn.Module):
    def __init__(self, class_count=7, pretrained=True):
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
        self.head = nn.Linear(base.classifier[0].in_features, class_count)
        self.features.requires_grad_(False)
        self.features.eval()

    def train(self, mode=True):
        super().train(mode)
        self.features.eval()
        return self

    def forward(self, inputs):
        with torch.no_grad():
            features = self.pool(self.features(inputs)).flatten(1)
        return self.head(features)


def load_checkpoint(path, device):
    checkpoint = torch.load(Path(path), map_location="cpu", weights_only=True)
    if checkpoint.get("format_version") != 1:
        raise ValueError("Unsupported checkpoint format")
    model = GestureModel(len(checkpoint["classes"]), pretrained=False)
    model.load_state_dict(checkpoint["state_dict"])
    return model.to(device).eval(), checkpoint
