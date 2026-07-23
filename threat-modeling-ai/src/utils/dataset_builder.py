"""
Dataset Builder Utility
Helps prepare and organize dataset for training
"""

import os
import shutil
from pathlib import Path
from typing import List, Tuple
import random


def split_dataset(
    images_dir: str,
    labels_dir: str,
    output_dir: str,
    train_ratio: float = 0.8,
    val_ratio: float = 0.15,
    test_ratio: float = 0.05,
    seed: int = 42
):
    """
    Split annotated dataset into train/val/test sets

    Args:
        images_dir: Directory containing images
        labels_dir: Directory containing YOLO label files
        output_dir: Output directory for split dataset
        train_ratio: Ratio for training set
        val_ratio: Ratio for validation set
        test_ratio: Ratio for test set
        seed: Random seed for reproducibility
    """
    assert abs(train_ratio + val_ratio + test_ratio - 1.0) < 0.01, \
        "Split ratios must sum to 1.0"

    random.seed(seed)

    # Get all image files
    image_files = sorted([
        f for f in os.listdir(images_dir)
        if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp'))
    ])

    print(f"Found {len(image_files)} images")

    # Check corresponding labels exist
    valid_pairs = []
    for img_file in image_files:
        label_file = Path(img_file).stem + '.txt'
        label_path = os.path.join(labels_dir, label_file)

        if os.path.exists(label_path):
            valid_pairs.append((img_file, label_file))
        else:
            print(f"Warning: No label found for {img_file}")

    print(f"Found {len(valid_pairs)} valid image-label pairs")

    if len(valid_pairs) == 0:
        print("Error: No valid pairs found!")
        return

    # Shuffle
    random.shuffle(valid_pairs)

    # Calculate split indices
    n_total = len(valid_pairs)
    n_train = int(n_total * train_ratio)
    n_val = int(n_total * val_ratio)

    train_pairs = valid_pairs[:n_train]
    val_pairs = valid_pairs[n_train:n_train + n_val]
    test_pairs = valid_pairs[n_train + n_val:]

    print(f"\nSplit:")
    print(f"  Train: {len(train_pairs)}")
    print(f"  Val: {len(val_pairs)}")
    print(f"  Test: {len(test_pairs)}")

    # Create output directories
    for split in ['train', 'val', 'test']:
        os.makedirs(os.path.join(output_dir, split, 'images'), exist_ok=True)
        os.makedirs(os.path.join(output_dir, split, 'labels'), exist_ok=True)

    # Copy files
    def copy_split(pairs: List[Tuple[str, str]], split_name: str):
        for img_file, label_file in pairs:
            # Copy image
            src_img = os.path.join(images_dir, img_file)
            dst_img = os.path.join(output_dir, split_name, 'images', img_file)
            shutil.copy2(src_img, dst_img)

            # Copy label
            src_label = os.path.join(labels_dir, label_file)
            dst_label = os.path.join(output_dir, split_name, 'labels', label_file)
            shutil.copy2(src_label, dst_label)

    print("\nCopying files...")
    copy_split(train_pairs, 'train')
    copy_split(val_pairs, 'val')
    copy_split(test_pairs, 'test')

    print(f"\n✓ Dataset split complete! Output: {output_dir}")


def verify_dataset(dataset_dir: str):
    """
    Verify dataset structure and integrity

    Args:
        dataset_dir: Root directory of dataset
    """
    print("Verifying dataset structure...\n")

    errors = []
    warnings = []

    for split in ['train', 'val', 'test']:
        split_dir = os.path.join(dataset_dir, split)

        if not os.path.exists(split_dir):
            warnings.append(f"Split directory not found: {split}")
            continue

        images_dir = os.path.join(split_dir, 'images')
        labels_dir = os.path.join(split_dir, 'labels')

        if not os.path.exists(images_dir):
            errors.append(f"Images directory not found: {images_dir}")
            continue

        if not os.path.exists(labels_dir):
            errors.append(f"Labels directory not found: {labels_dir}")
            continue

        # Get files
        images = [f for f in os.listdir(images_dir)
                  if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp'))]
        labels = [f for f in os.listdir(labels_dir) if f.endswith('.txt')]

        print(f"{split.upper()}:")
        print(f"  Images: {len(images)}")
        print(f"  Labels: {len(labels)}")

        # Check matching
        for img in images:
            label_name = Path(img).stem + '.txt'
            if label_name not in labels:
                warnings.append(f"No label for image: {split}/{img}")

        for label in labels:
            img_name_candidates = [
                Path(label).stem + ext
                for ext in ['.jpg', '.jpeg', '.png', '.bmp']
            ]
            if not any(img in images for img in img_name_candidates):
                warnings.append(f"No image for label: {split}/{label}")

    print()

    if errors:
        print("ERRORS:")
        for error in errors:
            print(f"  ✗ {error}")
        print()

    if warnings:
        print("WARNINGS:")
        for warning in warnings[:10]:  # Show first 10
            print(f"  ⚠ {warning}")
        if len(warnings) > 10:
            print(f"  ... and {len(warnings) - 10} more warnings")
        print()

    if not errors and not warnings:
        print("✓ Dataset structure is valid!")
    elif not errors:
        print("✓ Dataset structure is valid (with warnings)")
    else:
        print("✗ Dataset has errors!")


def get_dataset_statistics(labels_dir: str, num_classes: int = 10):
    """
    Get statistics about label distribution

    Args:
        labels_dir: Directory containing label files
        num_classes: Number of classes
    """
    class_counts = [0] * num_classes
    total_annotations = 0

    label_files = [f for f in os.listdir(labels_dir) if f.endswith('.txt')]

    for label_file in label_files:
        label_path = os.path.join(labels_dir, label_file)

        with open(label_path, 'r') as f:
            lines = f.readlines()

        for line in lines:
            parts = line.strip().split()
            if len(parts) >= 5:
                class_id = int(parts[0])
                if 0 <= class_id < num_classes:
                    class_counts[class_id] += 1
                    total_annotations += 1

    print("\nClass Distribution:")
    print(f"Total annotations: {total_annotations}")
    print(f"Total images with labels: {len(label_files)}\n")

    class_names = [
        "user", "web_server", "api_gateway", "app_server", "database",
        "cache", "storage", "load_balancer", "firewall", "auth_service"
    ]

    for i, count in enumerate(class_counts):
        if count > 0:
            percentage = (count / total_annotations * 100) if total_annotations > 0 else 0
            print(f"  {class_names[i]:15s}: {count:4d} ({percentage:5.1f}%)")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Dataset utilities")
    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # Split command
    split_parser = subparsers.add_parser("split", help="Split dataset into train/val/test")
    split_parser.add_argument("--images", required=True, help="Images directory")
    split_parser.add_argument("--labels", required=True, help="Labels directory")
    split_parser.add_argument("--output", required=True, help="Output directory")
    split_parser.add_argument("--train", type=float, default=0.8, help="Train ratio")
    split_parser.add_argument("--val", type=float, default=0.15, help="Val ratio")
    split_parser.add_argument("--test", type=float, default=0.05, help="Test ratio")

    # Verify command
    verify_parser = subparsers.add_parser("verify", help="Verify dataset structure")
    verify_parser.add_argument("dataset", help="Dataset directory")

    # Stats command
    stats_parser = subparsers.add_parser("stats", help="Get dataset statistics")
    stats_parser.add_argument("labels", help="Labels directory")

    args = parser.parse_args()

    if args.command == "split":
        split_dataset(
            images_dir=args.images,
            labels_dir=args.labels,
            output_dir=args.output,
            train_ratio=args.train,
            val_ratio=args.val,
            test_ratio=args.test
        )
    elif args.command == "verify":
        verify_dataset(args.dataset)
    elif args.command == "stats":
        get_dataset_statistics(args.labels)
    else:
        parser.print_help()
