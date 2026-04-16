"""
Violation Analysis Module
Applies the detection rules and produces violation events.
"""
from modules.helmet_detector import DetectionResult


VIOLATION_TYPES = {
    "no_helmet": "No Helmet",
    "no_helmet_pillion": "No Helmet (Pillion Rider)",
    "no_helmet_both": "No Helmet (Both Riders)",
    "triple_riding": "Triple Riding",
}


class ViolationEvent:
    """Represents a detected traffic violation."""

    def __init__(self, violation_type, rider_count, confidence, frame=None):
        self.violation_type = violation_type
        self.rider_count = rider_count
        self.confidence = confidence
        self.frame = frame   # raw numpy frame for image saving
        self.is_violation = True

    def to_dict(self):
        return {
            "violation_type": self.violation_type,
            "rider_count": self.rider_count,
            "confidence": self.confidence,
        }


def analyze_detection(result: DetectionResult, frame=None):
    """
    Apply violation logic:
      IF motorcycle detected AND helmet not worn → violation
      IF rider_count >= 3 → additional triple_riding violation

    Args:
        result: DetectionResult from HelmetDetector
        frame: optional raw frame image

    Returns:
        ViolationEvent or None
    """
    if not result.motorcycle_detected:
        return None

    if result.rider_count >= 3:
        # Triple riding — always flag regardless of helmet
        return ViolationEvent(
            violation_type=VIOLATION_TYPES["triple_riding"],
            rider_count=result.rider_count,
            confidence=result.confidence,
            frame=frame,
        )

    if not result.helmet_worn:
        if result.rider_count == 2:
            vtype = VIOLATION_TYPES["no_helmet_both"]
        elif result.rider_count == 1:
            vtype = VIOLATION_TYPES["no_helmet"]
        else:
            vtype = VIOLATION_TYPES["no_helmet"]

        return ViolationEvent(
            violation_type=vtype,
            rider_count=result.rider_count,
            confidence=result.confidence,
            frame=frame,
        )

    return None  # No violation
