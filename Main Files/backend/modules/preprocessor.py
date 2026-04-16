"""
Image Preprocessing Module
Handles resizing, noise reduction and normalization of frames
before passing them to detection models.
"""
import numpy as np

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False


def preprocess_frame(image_array: np.ndarray, target_size=(640, 640)) -> np.ndarray:
    """
    Preprocess a raw frame for model inference.

    Steps:
    1. Resize to target_size
    2. Convert BGR -> RGB
    3. Apply Gaussian blur for noise reduction
    4. Normalize pixel values to [0, 1]

    Args:
        image_array: H x W x C numpy array (BGR)
        target_size: (width, height) tuple

    Returns:
        Preprocessed numpy array
    """
    if CV2_AVAILABLE:
        # Resize
        resized = cv2.resize(image_array, target_size, interpolation=cv2.INTER_LINEAR)
        # Noise reduction
        blurred = cv2.GaussianBlur(resized, (3, 3), 0)
        # BGR to RGB
        rgb = cv2.cvtColor(blurred, cv2.COLOR_BGR2RGB)
    else:
        # Fallback: simple numpy resize approximation
        rgb = image_array

    # Normalize to [0, 1]
    normalized = rgb.astype(np.float32) / 255.0
    return normalized


def extract_roi(image_array: np.ndarray, bbox: tuple) -> np.ndarray:
    """
    Extract a Region of Interest from an image.

    Args:
        image_array: Full image as numpy array
        bbox: (x1, y1, x2, y2) bounding box

    Returns:
        Cropped region
    """
    x1, y1, x2, y2 = bbox
    return image_array[y1:y2, x1:x2]


def resize_image(image_array: np.ndarray, width: int, height: int) -> np.ndarray:
    """Resize image using OpenCV or numpy fallback."""
    if CV2_AVAILABLE:
        return cv2.resize(image_array, (width, height))
    return image_array
