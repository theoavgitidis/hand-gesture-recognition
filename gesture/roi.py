"""Shared square for MobileNet inference and the recording preview."""
import cv2

DEFAULT_FRACTION = 0.65


def validate_fraction(fraction):
    if not 0 < fraction <= 1:
        raise ValueError("--roi-fraction must be in (0, 1]")


def square(width, height, fraction=DEFAULT_FRACTION):
    validate_fraction(fraction)
    side = int(min(width, height) * fraction)
    if side < 1:
        raise ValueError("The camera region is smaller than one pixel.")
    return (width - side) // 2, (height - side) // 2, side


def draw_square(frame, region):
    x, y, side = region
    cv2.rectangle(frame, (x, y), (x + side - 1, y + side - 1), (0, 220, 0), 2)
