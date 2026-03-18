"""
Prepare a consolidated YOLO dataset from multiple source folders.

Each source folder should contain YOLO-style `images/` and `labels/` directories.
This script merges all samples, shuffles them, and creates train/val/test splits.
"""

from __future__ import annotations

import argparse
import random
import shutil
from pathlib import Path
from typing import List, Tuple

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Prepare merged YOLO fire dataset")
    parser.add_argument("--sources", nargs="+", required=True, type=Path, help="Source dataset folders")
    parser.add_argument("--output", required=True, type=Path, help="Output dataset folder")
    parser.add_argument("--val-ratio", type=float, default=0.15, help="Validation split ratio")
    parser.add_argument("--test-ratio", type=float, default=0.1, help="Test split ratio")
    parser.add_argument("--seed", type=int, default=42, help="Shuffle seed")
    return parser.parse_args()


def collect_samples(source: Path) -> List[Tuple[Path, Path, str]]:
    images_dir = source / "images"
    labels_dir = source / "labels"

    if not images_dir.exists() or not labels_dir.exists():
        raise FileNotFoundError(f"Missing images/labels in source: {source}")

    samples: List[Tuple[Path, Path, str]] = []

    for image_path in images_dir.rglob("*"):
        if image_path.suffix.lower() not in IMAGE_EXTS:
            continue
        stem = image_path.stem

        # Preserve subfolder structure if present
        rel = image_path.relative_to(images_dir)
        label_path = labels_dir / rel.parent / f"{stem}.txt"

        if not label_path.exists():
            continue

        source_id = source.name
        samples.append((image_path, label_path, source_id))

    return samples


def ensure_dirs(output: Path) -> None:
    for split in ["train", "val", "test"]:
        (output / "images" / split).mkdir(parents=True, exist_ok=True)
        (output / "labels" / split).mkdir(parents=True, exist_ok=True)


def split_index(i: int, n: int, val_ratio: float, test_ratio: float) -> str:
    train_end = int(n * (1.0 - val_ratio - test_ratio))
    val_end = int(n * (1.0 - test_ratio))

    if i < train_end:
        return "train"
    if i < val_end:
        return "val"
    return "test"


def main() -> None:
    args = parse_args()

    if args.val_ratio < 0 or args.test_ratio < 0 or args.val_ratio + args.test_ratio >= 1.0:
        raise ValueError("Invalid split ratios. Ensure val_ratio + test_ratio < 1.0")

    all_samples: List[Tuple[Path, Path, str]] = []
    for source in args.sources:
        all_samples.extend(collect_samples(source))

    if not all_samples:
        raise RuntimeError("No labeled samples found in given sources")

    random.seed(args.seed)
    random.shuffle(all_samples)

    ensure_dirs(args.output)

    for i, (image_path, label_path, source_id) in enumerate(all_samples):
        split = split_index(i, len(all_samples), args.val_ratio, args.test_ratio)
        sample_name = f"{source_id}_{i:07d}"

        out_image = args.output / "images" / split / f"{sample_name}{image_path.suffix.lower()}"
        out_label = args.output / "labels" / split / f"{sample_name}.txt"

        shutil.copy2(image_path, out_image)
        shutil.copy2(label_path, out_label)

    print("Dataset preparation complete")
    print(f"Total samples: {len(all_samples)}")
    print(f"Output: {args.output}")


if __name__ == "__main__":
    main()
