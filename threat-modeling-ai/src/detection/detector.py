"""
Architecture Component Detector
Uses YOLOv8 to detect components in architecture diagrams
"""

import os
from typing import List, Dict, Any, Optional
import cv2
import numpy as np
from pathlib import Path

try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False
    print("Warning: ultralytics not installed. Run: pip install ultralytics")


class ArchitectureDetector:
    """
    Detects architecture components in diagrams using YOLOv8
    """

    # Class names mapping
    CLASS_NAMES = {
        0: "user",
        1: "web_server",
        2: "api_gateway",
        3: "app_server",
        4: "database",
        5: "cache",
        6: "storage",
        7: "load_balancer",
        8: "firewall",
        9: "auth_service"
    }

    # Colors for visualization (BGR format)
    COLORS = {
        "user": (255, 0, 0),          # Blue
        "web_server": (0, 255, 0),     # Green
        "api_gateway": (0, 0, 255),    # Red
        "app_server": (255, 255, 0),   # Cyan
        "database": (255, 0, 255),     # Magenta
        "cache": (0, 255, 255),        # Yellow
        "storage": (128, 0, 128),      # Purple
        "load_balancer": (0, 128, 255), # Orange
        "firewall": (128, 128, 0),     # Teal
        "auth_service": (255, 128, 0)  # Light Blue
    }

    def __init__(self, model_path: Optional[str] = None, confidence_threshold: float = 0.25):
        """
        Initialize the detector

        Args:
            model_path: Path to trained YOLOv8 model. If None, uses pretrained COCO model.
            confidence_threshold: Minimum confidence for detections (0-1)
        """
        if not YOLO_AVAILABLE:
            raise ImportError("ultralytics package is required. Install with: pip install ultralytics")

        self.confidence_threshold = confidence_threshold
        self.model_path = model_path
        self.model = None

        # Load model
        self._load_model()

    def _load_model(self):
        """Load YOLOv8 model"""
        if self.model_path and os.path.exists(self.model_path):
            print(f"Loading trained model from: {self.model_path}")
            self.model = YOLO(self.model_path)
        else:
            print("No trained model found. Using YOLOv8n pretrained model.")
            print("Note: Pretrained model won't detect architecture components correctly.")
            print("You need to train a custom model first using train.py")
            self.model = YOLO('yolov8n.pt')  # Nano model for CPU

    def detect_components(self, image_path: str) -> List[Dict[str, Any]]:
        """
        Detect architecture components in an image

        Args:
            image_path: Path to architecture diagram image

        Returns:
            List of detections with bbox, class, confidence
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")

        # Run inference
        results = self.model.predict(
            source=image_path,
            conf=self.confidence_threshold,
            verbose=False
        )

        # Parse results
        detections = []
        for result in results:
            boxes = result.boxes
            for box in boxes:
                # Extract box data
                xyxy = box.xyxy[0].cpu().numpy()  # Bounding box coordinates
                conf = float(box.conf[0])          # Confidence
                cls = int(box.cls[0])              # Class ID

                detection = {
                    "bbox": {
                        "x1": float(xyxy[0]),
                        "y1": float(xyxy[1]),
                        "x2": float(xyxy[2]),
                        "y2": float(xyxy[3])
                    },
                    "confidence": conf,
                    "class_id": cls,
                    "class_name": self.CLASS_NAMES.get(cls, f"class_{cls}")
                }
                detections.append(detection)

        return detections

    def visualize(self, image_path: str, detections: List[Dict[str, Any]],
                  output_path: Optional[str] = None, show: bool = False) -> np.ndarray:
        """
        Draw bounding boxes on image

        Args:
            image_path: Path to original image
            detections: List of detections from detect_components()
            output_path: Path to save annotated image (optional)
            show: Whether to display image (optional)

        Returns:
            Annotated image as numpy array
        """
        # Read image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Could not read image: {image_path}")

        # Draw each detection
        for detection in detections:
            bbox = detection["bbox"]
            class_name = detection["class_name"]
            confidence = detection["confidence"]

            # Get color for this class
            color = self.COLORS.get(class_name, (255, 255, 255))

            # Draw rectangle
            x1, y1 = int(bbox["x1"]), int(bbox["y1"])
            x2, y2 = int(bbox["x2"]), int(bbox["y2"])
            cv2.rectangle(image, (x1, y1), (x2, y2), color, 2)

            # Draw label background
            label = f"{class_name} {confidence:.2f}"
            (text_width, text_height), baseline = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1
            )
            cv2.rectangle(
                image,
                (x1, y1 - text_height - baseline - 5),
                (x1 + text_width, y1),
                color,
                -1
            )

            # Draw label text
            cv2.putText(
                image,
                label,
                (x1, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1
            )

        # Save if output path provided
        if output_path:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            cv2.imwrite(output_path, image)
            print(f"Annotated image saved to: {output_path}")

        # Show if requested
        if show:
            cv2.imshow("Detections", image)
            cv2.waitKey(0)
            cv2.destroyAllWindows()

        return image

    def get_statistics(self, detections: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get statistics about detections

        Args:
            detections: List of detections

        Returns:
            Statistics dictionary
        """
        if not detections:
            return {
                "total_detections": 0,
                "by_class": {},
                "average_confidence": 0,
                "min_confidence": 0,
                "max_confidence": 0
            }

        # Count by class
        by_class = {}
        confidences = []

        for det in detections:
            class_name = det["class_name"]
            by_class[class_name] = by_class.get(class_name, 0) + 1
            confidences.append(det["confidence"])

        return {
            "total_detections": len(detections),
            "by_class": by_class,
            "average_confidence": np.mean(confidences),
            "min_confidence": np.min(confidences),
            "max_confidence": np.max(confidences)
        }
