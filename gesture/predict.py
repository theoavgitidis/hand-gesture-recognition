"""Predict a cropped image, a documented example, or a fixed webcam region."""
import argparse
import json
import time

import cv2
import torch
from PIL import Image

from .common import choose_device, project_path
from .data import ImageTransform, camera_image, padded_box
from .model import load_checkpoint

DISPLAY_NAMES = {"fist": "0 / Faust", "one": "1", "peace": "2 / peace", "three": "3", "four": "4", "palm": "5", "no_gesture": "keine Zielgeste"}


def classify(image, model, transform, device, classes):
    with torch.inference_mode():
        probabilities = model(transform(image).unsqueeze(0).to(device)).softmax(1)[0].cpu().tolist()
    index = max(range(len(classes)), key=lambda index: probabilities[index])
    return {"label": classes[index], "score": probabilities[index], "scores": dict(zip(classes, probabilities))}


def webcam(index, model, transform, device, classes, roi_fraction=0.65, headless=False, max_frames=0):
    if not 0 < roi_fraction <= 1:
        raise ValueError("--roi-fraction must be in (0, 1]")
    if headless and max_frames <= 0:
        raise ValueError("Headless camera checks require --max-frames")
    if max_frames < 0:
        raise ValueError("--max-frames must be non-negative")
    camera = cv2.VideoCapture(index)
    try:
        if not camera.isOpened():
            raise RuntimeError("Kamera nicht verfügbar. macOS-Kamerafreigabe und --camera Index prüfen.")
        frames, start = 0, time.perf_counter()
        while True:
            available, frame = camera.read()
            if not available:
                raise RuntimeError("Kein Kamerabild empfangen.")
            height, width = frame.shape[:2]
            side = int(min(width, height) * roi_fraction)
            x, y = (width - side) // 2, (height - side) // 2
            result = classify(camera_image(frame[y:y + side, x:x + side]), model, transform, device, classes)
            frames += 1
            if not headless:
                cv2.rectangle(frame, (x, y), (x + side, y + side), (0, 220, 0), 2)
                text = f'{DISPLAY_NAMES.get(result["label"], result["label"])} | Score {result["score"]:.2f}'
                cv2.putText(frame, text, (15, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 220, 0), 2)
                cv2.putText(frame, "3: Zeige-, Mittel-, Ringfinger | q: beenden", (15, height - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 220, 0), 1)
                cv2.imshow("Hand gestures - q beendet", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
            if max_frames and frames >= max_frames:
                break
        print(json.dumps({"frames": frames, "pipeline_fps": frames / (time.perf_counter() - start), "last_prediction": result}, indent=2))
    finally:
        camera.release()
        if not headless:
            cv2.destroyAllWindows()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", help="Defaults to the model selected by validation in results/selected_model.json")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--image", help="Path to a hand crop; no automatic hand detection")
    source.add_argument("--example", choices=("fist", "one", "peace", "three", "four", "palm", "no_gesture"))
    source.add_argument("--camera", type=int)
    parser.add_argument("--device", choices=("auto", "cpu", "mps"), default="auto")
    parser.add_argument("--roi-fraction", type=float, default=0.65)
    parser.add_argument("--headless", action="store_true")
    parser.add_argument("--max-frames", type=int, default=0)
    args = parser.parse_args()
    torch.set_num_threads(4)
    device = choose_device(args.device)
    if args.checkpoint:
        checkpoint_path = args.checkpoint
    else:
        selection = json.loads(project_path("results/selected_model.json").read_text())
        checkpoint_path = selection["checkpoint"]
    model, checkpoint = load_checkpoint(project_path(checkpoint_path), device)
    transform = ImageTransform(checkpoint["preprocessing"])
    if args.camera is not None:
        webcam(args.camera, model, transform, device, checkpoint["classes"], args.roi_fraction, args.headless, args.max_frames)
    else:
        if args.example:
            provenance = json.loads(project_path("docs/assets/hagrid/sources.json").read_text())
            example = next(row for row in provenance["images"] if row["project_class"] == args.example)
            image = Image.open(project_path("docs/assets/hagrid") / example["file"]).convert("RGB")
            image = image.crop(padded_box(example["source_bbox"], *image.size, checkpoint["config"]["dataset"]["box_margin"]))
        else:
            image = Image.open(project_path(args.image)).convert("RGB")
        print(json.dumps(classify(image, model, transform, device, checkpoint["classes"]), indent=2))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        raise SystemExit(0)
    except (RuntimeError, ValueError, FileNotFoundError, cv2.error) as error:
        raise SystemExit(str(error)) from error
