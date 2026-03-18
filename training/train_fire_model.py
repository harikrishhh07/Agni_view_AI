"""
Train a YOLOv8 model for fire/smoke detection.

Usage example:
    python train_fire_model.py \
        --data data.yaml \
        --model yolov8s.pt \
        --epochs 150 \
        --imgsz 640 \
        --batch 16 \
        --name fire_detector_v1
"""

from __future__ import annotations

import argparse
from pathlib import Path

from ultralytics import YOLO


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train YOLOv8 on fire/smoke dataset")

    parser.add_argument("--data", type=Path, required=True, help="Path to YOLO dataset yaml")
    parser.add_argument("--model", type=str, default="yolov8m.pt", help="Base model checkpoint")
    parser.add_argument("--epochs", type=int, default=150, help="Training epochs")
    parser.add_argument("--imgsz", type=int, default=640, help="Input image size")
    parser.add_argument("--batch", type=int, default=16, help="Batch size")
    parser.add_argument("--device", type=str, default="", help="Device id (e.g. 0, cpu)")
    parser.add_argument("--project", type=Path, default=Path("runs"), help="Output project folder")
    parser.add_argument("--name", type=str, default="fire_detector", help="Run name")
    parser.add_argument("--workers", type=int, default=8, help="Data loader workers")
    parser.add_argument("--patience", type=int, default=30, help="Early stopping patience")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")

    return parser.parse_args()


def validate_inputs(data_path: Path) -> None:
    if not data_path.exists():
        raise FileNotFoundError(f"Dataset yaml not found: {data_path}")


def main() -> None:
    args = parse_args()

    validate_inputs(args.data)

    model = YOLO(args.model)

    # Strong augmentations help generalize better for real-world fire scenes.
    model.train(
        data=str(args.data),
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        project=str(args.project),
        name=args.name,
        workers=args.workers,
        patience=args.patience,
        seed=args.seed,
        cos_lr=True,
        close_mosaic=10,
        cache=True,
        amp=True,
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
        degrees=10.0,
        translate=0.1,
        scale=0.5,
        shear=2.0,
        perspective=0.0005,
        flipud=0.1,
        fliplr=0.5,
        mosaic=1.0,
        mixup=0.15,
        copy_paste=0.1,
    )

    val_metrics = model.val(data=str(args.data), split="val")
    print("Validation summary:")
    print(val_metrics)

    export_path = model.export(format="onnx")
    print(f"ONNX export saved to: {export_path}")

    print("\nTraining finished.")
    print(f"Best checkpoint: {args.project / args.name / 'weights' / 'best.pt'}")


if __name__ == "__main__":
    main()
