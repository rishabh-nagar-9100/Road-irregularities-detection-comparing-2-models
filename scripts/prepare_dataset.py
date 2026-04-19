#!/usr/bin/env python3
"""
Prepare and validate dataset for YOLO training

This script provides a clean CLI for:
- checking dataset directory structure
- counting image/label files
- validating YOLO label format
- validating or creating a sample dataset.yaml
- creating the standard train/val/test folders

Place this file in scripts/ and run:
  python scripts/prepare_dataset.py --path data/training_data

Non-interactive mode is available with --create to auto-create structure.
"""

import argparse
import logging
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional

import yaml


# Configure logging
logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger("prepare_dataset")

IMAGE_EXTS = ("*.jpg", "*.jpeg", "*.png", "*.bmp", "*.tif", "*.tiff")


def check_directory_structure(base_path: Path) -> bool:
    """Check that required directories exist under base_path.

    Required:
      train/images, train/labels, val/images, val/labels, test/images, test/labels
    """

    required_dirs = [
        base_path / "train" / "images",
        base_path / "train" / "labels",
        base_path / "val" / "images",
        base_path / "val" / "labels",
        base_path / "test" / "images",
        base_path / "test" / "labels",
    ]

    all_exist = True
    log.info("\n📁 Checking directory structure...")
    for d in required_dirs:
        rel = d.relative_to(base_path)
        if d.exists():
            log.info(f"  ✅ {rel}")
        else:
            log.info(f"  ❌ {rel} - MISSING")
            all_exist = False

    return all_exist


def create_dirs(base_path: Path) -> None:
    """Create the standard train/val/test images and labels directories."""
    dirs = [
        base_path / "train" / "images",
        base_path / "train" / "labels",
        base_path / "val" / "images",
        base_path / "val" / "labels",
        base_path / "test" / "images",
        base_path / "test" / "labels",
    ]

    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)
        log.info(f"  ✅ Created: {d}")


def _gather_image_files(images_dir: Path) -> List[Path]:
    files: List[Path] = []
    for pat in IMAGE_EXTS:
        files.extend(list(images_dir.glob(pat)))
    return sorted(files)


def count_files(base_path: Path) -> Dict[str, Dict[str, int]]:
    """Count images and labels in train/val/test splits."""
    log.info("\n📊 Counting files...")
    splits = ["train", "val", "test"]
    stats: Dict[str, Dict[str, int]] = {}

    for split in splits:
        images_dir = base_path / split / "images"
        labels_dir = base_path / split / "labels"

        if images_dir.exists():
            images = _gather_image_files(images_dir)
            labels = list(labels_dir.glob("*.txt")) if labels_dir.exists() else []

            stats[split] = {"images": len(images), "labels": len(labels)}

            log.info(f"\n  {split.upper()}:")
            log.info(f"    Images: {len(images)}")
            log.info(f"    Labels: {len(labels)}")

            if len(images) != len(labels):
                log.info("    ⚠️  WARNING: Image and label counts don't match!")
        else:
            stats[split] = {"images": 0, "labels": 0}

    return stats


def validate_labels(base_path: Path, max_samples: int = 10) -> bool:
    """Validate YOLO label files in train/labels.

    Checks:
      - file format (5 values per line)
      - class id integer
      - bbox normalized floats in [0,1]

    Only checks up to `max_samples` files to be quick; increase for thorough validation.
    """
    labels_dir = base_path / "train" / "labels"
    if not labels_dir.exists():
        log.info("\n⚠️  train/labels not found — skipping label validation")
        return False

    label_files = sorted(list(labels_dir.glob("*.txt")))[:max_samples]
    if not label_files:
        log.info("\n⚠️  No label files found in train/labels — skipping")
        return False

    log.info(f"\n🔍 Validating label format (checking up to {max_samples} files)...")

    all_classes: List[int] = []
    errors: List[str] = []

    for label_file in label_files:
        try:
            with open(label_file, "r") as f:
                lines = [l for l in (ln.strip() for ln in f) if l]
        except Exception as e:
            errors.append(f"{label_file.name} - cannot read: {e}")
            continue

        for i, line in enumerate(lines):
            parts = line.split()
            if len(parts) != 5:
                errors.append(f"{label_file.name}:{i+1} - Expected 5 values, got {len(parts)}")
                continue

            try:
                class_id = int(parts[0])
                x, y, w, h = map(float, parts[1:])

                if not (0.0 <= x <= 1.0 and 0.0 <= y <= 1.0 and 0.0 <= w <= 1.0 and 0.0 <= h <= 1.0):
                    errors.append(f"{label_file.name}:{i+1} - Values not normalized (0-1)")

                all_classes.append(class_id)
            except ValueError:
                errors.append(f"{label_file.name}:{i+1} - Invalid numeric values")

    if errors:
        log.info(f"\n  ❌ Found {len(errors)} issues (showing up to 10):")
        for err in errors[:10]:
            log.info(f"    {err}")
        if len(errors) > 10:
            log.info(f"    ... and {len(errors) - 10} more")
    else:
        log.info(f"  ✅ All {len(label_files)} checked files are valid")

    if all_classes:
        log.info("\n  📊 Class distribution:")
        class_counts = Counter(all_classes)
        for class_id, count in sorted(class_counts.items()):
            log.info(f"    Class {class_id}: {count} instances")

    return len(errors) == 0


def validate_dataset_yaml(yaml_path: Path) -> bool:
    """Validate dataset.yaml content expected by YOLO training."""
    log.info("\n📄 Validating dataset.yaml...")
    if not yaml_path.exists():
        log.info(f"  ❌ dataset.yaml not found at: {yaml_path}")
        return False

    try:
        with open(yaml_path, "r") as f:
            config = yaml.safe_load(f)
    except Exception as e:
        log.info(f"  ❌ Failed to read YAML: {e}")
        return False

    required_keys = ["path", "train", "val", "nc", "names"]
    missing = [k for k in required_keys if k not in config]
    if missing:
        log.info(f"  ❌ Missing required keys: {missing}")
        return False

    log.info("  ✅ dataset.yaml is valid")
    log.info("\n  Configuration:")
    log.info(f"    Path: {config['path']}")
    log.info(f"    Train: {config['train']}")
    log.info(f"    Val: {config['val']}")
    log.info(f"    Classes: {config['nc']}")
    log.info(f"    Names: {config['names']}")

    return True


def create_sample_dataset_yaml(base_path: Path, nc: int = 4, names: Optional[Dict[int, str]] = None) -> None:
    yaml_path = base_path / "dataset.yaml"
    if names is None:
        names = {0: "pothole", 1: "crack", 2: "rutting", 3: "depression"}

    sample_config = {
        "path": str(base_path.absolute()),
        "train": "train/images",
        "val": "val/images",
        "test": "test/images",
        "nc": nc,
        "names": names,
    }

    try:
        with open(yaml_path, "w") as f:
            yaml.dump(sample_config, f, default_flow_style=False, sort_keys=False)
        log.info(f"\n📝 Sample dataset.yaml created at: {yaml_path}")
        log.info("  ⚠️  Please edit it to match your dataset!")
    except Exception as e:
        log.info(f"  ❌ Failed to write dataset.yaml: {e}")


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Prepare and validate YOLO dataset structure")
    parser.add_argument("--path", "-p", default="data/training_data", help="Base dataset path")
    parser.add_argument("--create", "-c", action="store_true", help="Create the standard directory structure if missing")
    parser.add_argument("--yes", "-y", action="store_true", help="Auto-confirm prompts when creating directories")
    parser.add_argument("--max-samples", "-m", type=int, default=10, help="Max label files to validate")
    args = parser.parse_args(argv)

    base_path = Path(args.path)
    log.info("\n" + "=" * 60)
    log.info("     YOLO DATASET PREPARATION & VALIDATION")
    log.info("=" * 60)

    if not base_path.exists():
        log.info(f"\n❌ Path does not exist: {base_path}")
        if args.create or args.yes:
            create_dirs(base_path)
            create_sample_dataset_yaml(base_path)
            log.info("\nCreated directories and sample dataset.yaml. Add images and labels next.")
            return 0

        do_create = input(f"\nCreate directory structure now? (y/n): ").strip().lower()
        if do_create == "y":
            create_dirs(base_path)
            create_sample_dataset_yaml(base_path)
            log.info("\nPlease add your images and labels and run this script again to validate.")
            return 0

        log.info("Aborting.")
        return 1

    log.info(f"\n✅ Dataset path exists: {base_path.absolute()}")

    structure_ok = check_directory_structure(base_path)
    stats = count_files(base_path)
    yaml_ok = validate_dataset_yaml(base_path / "dataset.yaml")

    train_images = stats.get("train", {}).get("images", 0)

    if train_images > 0:
        labels_ok = validate_labels(base_path, max_samples=args.max_samples)
    else:
        log.info("\n⚠️  No training images found, skipping label validation")
        labels_ok = False

    # Summary
    log.info("\n" + "=" * 60)
    log.info("VALIDATION SUMMARY")
    log.info("=" * 60)

    log.info(f"\n  Directory structure: {'✅ OK' if structure_ok else '❌ INCOMPLETE'}")
    log.info(f"  dataset.yaml: {'✅ OK' if yaml_ok else '❌ MISSING/INVALID'}")
    log.info(f"  Label format: {'✅ OK' if labels_ok else '❌ ISSUES FOUND'}")

    val_images = stats.get("val", {}).get("images", 0)
    log.info(f"\n  Training images: {train_images}")
    log.info(f"  Validation images: {val_images}")

    if train_images < 100:
        log.info("  ⚠️  WARNING: Very few training images. Recommend 1000+ per class")

    if structure_ok and yaml_ok and train_images > 0:
        log.info("\n✅ Dataset is ready for training!")
        log.info("\nNext step:")
        log.info("  python scripts/train_model.py")
        return 0

    log.info("\n⚠️  Dataset needs attention before training")
    log.info("\nPlease fix the issues above and run this script again")
    return 2


if __name__ == "__main__":
    sys.exit(main())
