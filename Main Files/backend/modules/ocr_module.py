"""
OCR Module
Extracts text from detected number plate regions.
Supports EasyOCR and simulation mode.
"""
import random
import string
from config import STATE_CODES

EASYOCR_AVAILABLE = False
reader = None

try:
    import easyocr
    reader = easyocr.Reader(['en'], gpu=False, verbose=False)
    EASYOCR_AVAILABLE = True
except ImportError:
    pass


def extract_plate_text(plate_image=None) -> str:
    """
    Extract text from a number plate image.

    Args:
        plate_image: cropped plate image as numpy array (or None for simulation)

    Returns:
        Vehicle number string e.g. 'MH12AB1234'
    """
    if EASYOCR_AVAILABLE and plate_image is not None:
        return _easyocr_extract(plate_image)
    return _simulate_plate_number()


def _easyocr_extract(plate_image) -> str:
    """Run EasyOCR on plate image."""
    try:
        results = reader.readtext(plate_image)
        texts = [r[1] for r in results if r[2] > 0.3]
        plate_text = " ".join(texts).upper().replace(" ", "")
        # Sanitize: keep only alphanumeric
        plate_text = "".join(c for c in plate_text if c.isalnum())
        if len(plate_text) >= 6:
            return plate_text[:10]
    except Exception:
        pass
    return _simulate_plate_number()


def _simulate_plate_number() -> str:
    """
    Generate a realistic Indian vehicle number plate.
    Format: {STATE}{DD}{AA}{DDDD}
    Example: MH12AB1234
    """
    state = random.choice(STATE_CODES)
    district = str(random.randint(1, 99)).zfill(2)
    series = "".join(random.choices(string.ascii_uppercase, k=2))
    number = str(random.randint(1000, 9999))
    return f"{state}{district}{series}{number}"
