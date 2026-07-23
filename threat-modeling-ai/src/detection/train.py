"""
Training script for YOLOv8 architecture component detector
"""

import argparse
from pathlib import Path
import yaml

try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False
    print("Error: ultralytics not installed. Run: pip install ultralytics")


def train_model(
    data_yaml: str,
    epochs: int = 50,
    batch_size: int = 8,
    img_size: int = 640,
    model_name: str = "yolov8n.pt",
    project: str = "models/trained",
    name: str = "architecture_detector",
    patience: int = 20,
    device: str = "cpu"
):
    """
    Train YOLOv8 model on architecture component dataset

    Args:
        data_yaml: Path to dataset YAML configuration
        epochs: Number of training epochs
        batch_size: Batch size for training
        img_size: Input image size
        model_name: Base model to use (yolov8n.pt, yolov8s.pt, etc.)
        project: Project directory for saving results
        name: Name for this training run
        patience: Early stopping patience
        device: Device to use (cpu or cuda)
    """
    if not YOLO_AVAILABLE:
        raise ImportError("ultralytics package is required")

    # Verify data yaml exists
    if not Path(data_yaml).exists():
        raise FileNotFoundError(f"Data config not found: {data_yaml}")

    # Load base model
    print(f"Loading base model: {model_name}")
    model = YOLO(model_name)

    # Train
    print(f"\nStarting training...")
    print(f"  Epochs: {epochs}")
    print(f"  Batch size: {batch_size}")
    print(f"  Image size: {img_size}")
    print(f"  Device: {device}")
    print(f"  Dataset: {data_yaml}")

    results = model.train(
        data=data_yaml,
        epochs=epochs,
        batch=batch_size,
        imgsz=img_size,
        project=project,
        name=name,
        patience=patience,
        device=device,
        verbose=True,
        # Optimizations for CPU training
        workers=2 if device == "cpu" else 4,
        cache=False,  # Don't cache images (save RAM)
        # Data augmentation
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
        degrees=10.0,
        translate=0.1,
        scale=0.5,
        shear=0.0,
        perspective=0.0,
        flipud=0.0,
        fliplr=0.5,
        mosaic=1.0,
        mixup=0.0,
    )

    print(f"\nTraining complete!")
    print(f"Best model saved to: {Path(project) / name / 'weights' / 'best.pt'}")

    return results


def validate_model(model_path: str, data_yaml: str, device: str = "cpu"):
    """
    Validate trained model

    Args:
        model_path: Path to trained model
        data_yaml: Path to dataset YAML
        device: Device to use
    """
    if not YOLO_AVAILABLE:
        raise ImportError("ultralytics package is required")

    print(f"Loading model: {model_path}")
    model = YOLO(model_path)

    print("Running validation...")
    results = model.val(
        data=data_yaml,
        device=device,
        verbose=True
    )

    print("\nValidation Results:")
    print(f"  mAP50: {results.box.map50:.4f}")
    print(f"  mAP50-95: {results.box.map:.4f}")
    print(f"  Precision: {results.box.mp:.4f}")
    print(f"  Recall: {results.box.mr:.4f}")

    return results


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Train YOLOv8 architecture detector")

    parser.add_argument(
        "--mode",
        type=str,
        default="train",
        choices=["train", "validate"],
        help="Mode: train or validate"
    )
    parser.add_argument(
        "--data",
        type=str,
        default="data/dataset.yaml",
        help="Path to dataset YAML"
    )
    parser.add_argument(
        "--epochs",
        type=int,
        default=50,
        help="Number of training epochs"
    )
    parser.add_argument(
        "--batch",
        type=int,
        default=8,
        help="Batch size"
    )
    parser.add_argument(
        "--img-size",
        type=int,
        default=640,
        help="Input image size"
    )
    parser.add_argument(
        "--model",
        type=str,
        default="yolov8n.pt",
        help="Base model for training or path to trained model for validation"
    )
    parser.add_argument(
        "--project",
        type=str,
        default="models/trained",
        help="Project directory"
    )
    parser.add_argument(
        "--name",
        type=str,
        default="architecture_detector",
        help="Run name"
    )
    parser.add_argument(
        "--patience",
        type=int,
        default=20,
        help="Early stopping patience"
    )
    parser.add_argument(
        "--device",
        type=str,
        default="cpu",
        help="Device: cpu or cuda"
    )
    parser.add_argument(
        "--weights",
        type=str,
        help="Path to model weights for validation (alternative to --model)"
    )

    args = parser.parse_args()

    if args.mode == "train":
        train_model(
            data_yaml=args.data,
            epochs=args.epochs,
            batch_size=args.batch,
            img_size=args.img_size,
            model_name=args.model,
            project=args.project,
            name=args.name,
            patience=args.patience,
            device=args.device
        )
    elif args.mode == "validate":
        model_path = args.weights or args.model
        validate_model(
            model_path=model_path,
            data_yaml=args.data,
            device=args.device
        )


if __name__ == "__main__":
    main()
