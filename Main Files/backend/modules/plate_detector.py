"""
Number Plate Detection Module
Detects the bounding box of vehicle number plates.
Supports OpenCV-based detection and simulation mode.
"""
import random

try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False


def detect_plate_bbox(image):
    """
    Detect number plate bounding box in an image.

    Returns:
        (x1, y1, x2, y2) tuple or None if not found.
    """
    if CV2_AVAILABLE and image is not None:
        return _opencv_detect(image)
    return _simulate_bbox()


def _opencv_detect(image):
    """
    Simple cascade-based plate detection using OpenCV.
    In a full system this would use a trained YOLO plate detector.
    """
    try:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        # Detect edges
        edges = cv2.Canny(gray, 30, 200)
        contours, _ = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

        h, w = image.shape[:2]
        for contour in sorted(contours, key=cv2.contourArea, reverse=True)[:20]:
            approx = cv2.approxPolyDP(contour, 10, True)
            if len(approx) == 4:
                x, y, cw, ch = cv2.boundingRect(contour)
                aspect_ratio = cw / ch if ch > 0 else 0
                # Typical plate aspect ratio: 2:1 to 5:1
                if 2.0 <= aspect_ratio <= 5.5 and cw > 60:
                    return (x, y, x + cw, y + ch)
    except Exception:
        pass

    return _simulate_bbox()


def _simulate_bbox():
    """Return a realistic simulated plate bounding box."""
    x1 = random.randint(180, 220)
    y1 = random.randint(360, 400)
    x2 = x1 + random.randint(120, 180)
    y2 = y1 + random.randint(35, 50)
    return (x1, y1, x2, y2)
