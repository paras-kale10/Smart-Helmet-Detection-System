"""
Helmet Detection Module
Wraps YOLO-based detection with a simulation fallback.
Returns structured detection results for the violation analyzer.
"""
import random
from config import CONFIDENCE_THRESHOLD


class DetectionResult:
    """Structured output from helmet detection."""

    def __init__(self, motorcycle_detected, rider_count, helmet_worn,
                 confidence, bboxes=None):
        self.motorcycle_detected = motorcycle_detected
        self.rider_count = rider_count
        self.helmet_worn = helmet_worn         # True = all riders have helmets
        self.confidence = confidence
        self.bboxes = bboxes or []             # list of (label, x1, y1, x2, y2)

    def to_dict(self):
        return {
            "motorcycle_detected": self.motorcycle_detected,
            "rider_count": self.rider_count,
            "helmet_worn": self.helmet_worn,
            "confidence": round(self.confidence, 3),
            "bboxes": self.bboxes,
        }


class HelmetDetector:
    """
    Helmet Detector class.

    In production: load YOLOv8 weights and run real inference.
    In simulation mode: generate realistic random detection results.
    """

    def __init__(self, model_path=None, simulation_mode=True):
        self.simulation_mode = simulation_mode
        self.model = None

        if not simulation_mode and model_path:
            self._load_model(model_path)

    def _load_model(self, model_path):
        """Load YOLOv8 model weights."""
        try:
            from ultralytics import YOLO  # noqa: F401
            self.model = YOLO(model_path)
            self.simulation_mode = False
        except ImportError:
            print("[HelmetDetector] ultralytics not installed — falling back to simulation")
            self.simulation_mode = True

    def detect(self, frame) -> DetectionResult:
        """
        Run detection on a frame.

        Args:
            frame: numpy array (H x W x C) or None

        Returns:
            DetectionResult
        """
        if self.simulation_mode:
            return self._simulate_detection()
        return self._run_inference(frame)

    def _simulate_detection(self) -> DetectionResult:
        """
        Generate a realistic simulated detection result.

        Statistics (approximate real-world data):
        - 85% chance a motorcycle is present in the frame
        - Of motorcycles: 35% chance rider is not wearing helmet (violation rate)
        """
        motorcycle_detected = random.random() < 0.85

        if not motorcycle_detected:
            return DetectionResult(False, 0, True, 0.0)

        rider_count = random.choices([1, 2, 3], weights=[60, 35, 5])[0]
        helmet_worn = random.random() > 0.40  # 40% violation rate
        confidence = random.uniform(0.78, 0.98)

        if confidence < CONFIDENCE_THRESHOLD:
            # Low confidence — treat as uncertain / no detection
            return DetectionResult(False, 0, True, confidence)

        # Generate dummy bboxes
        bboxes = []
        bboxes.append(("motorcycle", 150, 200, 450, 480))
        for i in range(rider_count):
            label = "helmet" if (helmet_worn or i > 0) else "no_helmet"
            bboxes.append((label, 200 + i * 30, 180, 300 + i * 30, 280))

        return DetectionResult(motorcycle_detected, rider_count,
                               helmet_worn, confidence, bboxes)

    def _run_inference(self, frame) -> DetectionResult:
        """Run actual YOLOv8 inference (production path)."""
        if self.model is None:
            return self._simulate_detection()

        results = self.model(frame)
        motorcycle_found = False
        helmet_count = 0
        no_helmet_count = 0
        bboxes = []

        for r in results:
            for box in r.boxes:
                cls_id = int(box.cls[0])
                label = self.model.names[cls_id]
                conf = float(box.conf[0])
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                bboxes.append((label, x1, y1, x2, y2))

                if label == "motorcycle":
                    motorcycle_found = True
                elif label == "helmet":
                    helmet_count += 1
                elif label == "no_helmet":
                    no_helmet_count += 1

        helmet_worn = (no_helmet_count == 0 and helmet_count > 0)
        rider_count = helmet_count + no_helmet_count
        confidence = 0.9 if motorcycle_found else 0.0

        return DetectionResult(motorcycle_found, rider_count,
                               helmet_worn, confidence, bboxes)


# Singleton instance
detector = HelmetDetector(simulation_mode=True)
