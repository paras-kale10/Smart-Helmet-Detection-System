"""
Traffic Simulator
Background thread that generates realistic violation events
at random intervals to simulate a live traffic camera feed.
"""
import os
import time
import random
import threading
import datetime
import io

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from config import (SIMULATION_INTERVAL_MIN, SIMULATION_INTERVAL_MAX,
                    IMAGE_DIR, LOCATIONS)
from modules.helmet_detector import detector
from modules.violation_analyzer import analyze_detection
from modules.plate_detector import detect_plate_bbox
from modules.ocr_module import extract_plate_text
from modules.violation_tracker import tracker
from database.models import insert_violation

# Make sure the image directory exists
os.makedirs(IMAGE_DIR, exist_ok=True)


# ──────────────────────────────────────────────
# Image generation helpers
# ──────────────────────────────────────────────

ROAD_COLORS = [
    (40, 44, 52),    # dark asphalt
    (55, 58, 64),
    (34, 39, 46),
]

MOTORCYCLE_COLORS = [
    (220, 60, 60),   # red
    (60, 130, 220),  # blue
    (60, 200, 100),  # green
    (240, 180, 40),  # yellow
    (160, 60, 200),  # purple
    (240, 240, 240), # white
]


def _draw_motorcycle_scene(violation: bool, rider_count: int = 1,
                            plate_text: str = "MH12AB1234") -> Image.Image:
    """
    Generate a realistic-looking synthetic traffic camera frame.

    Returns a PIL Image.
    """
    W, H = 640, 480
    img = Image.new("RGB", (W, H), color=random.choice(ROAD_COLORS))
    draw = ImageDraw.Draw(img)

    # Road markings
    for i in range(0, W, 60):
        draw.rectangle([i, H // 2 - 4, i + 30, H // 2 + 4], fill=(240, 240, 30))

    # Sky gradient (top 40%)
    for y in range(int(H * 0.4)):
        shade = int(30 + y * 0.4)
        draw.line([(0, y), (W, y)], fill=(shade, shade + 10, shade + 30))

    # Motorcycle body
    mc_x, mc_y = W // 2 - 60, H // 2 - 20
    mc_color = random.choice(MOTORCYCLE_COLORS)
    # Wheels
    draw.ellipse([mc_x, mc_y + 60, mc_x + 60, mc_y + 120], fill=(30, 30, 30), outline=(200, 200, 200), width=3)
    draw.ellipse([mc_x + 120, mc_y + 60, mc_x + 180, mc_y + 120], fill=(30, 30, 30), outline=(200, 200, 200), width=3)
    # Body
    draw.polygon([
        (mc_x + 30, mc_y + 70),
        (mc_x + 150, mc_y + 70),
        (mc_x + 160, mc_y + 40),
        (mc_x + 130, mc_y + 20),
        (mc_x + 80, mc_y + 20),
        (mc_x + 20, mc_y + 40),
    ], fill=mc_color, outline=(20, 20, 20))
    # Handlebars
    draw.line([(mc_x + 130, mc_y + 20), (mc_x + 155, mc_y), (mc_x + 170, mc_y + 5)],
              fill=(150, 150, 150), width=3)

    # Rider(s)
    for i in range(min(rider_count, 3)):
        rx = mc_x + 90 - i * 25
        ry = mc_y - 50

        # Body
        draw.rectangle([rx - 15, ry + 20, rx + 15, ry + 65], fill=(50, 50, 120))
        # Legs
        draw.rectangle([rx - 12, ry + 65, rx - 4, ry + 90], fill=(40, 40, 80))
        draw.rectangle([rx + 4, ry + 65, rx + 12, ry + 90], fill=(40, 40, 80))

        if violation and i == 0:
            # No helmet — draw bare head
            draw.ellipse([rx - 14, ry - 10, rx + 14, ry + 22],
                         fill=(210, 170, 130), outline=(180, 140, 100), width=2)
            # Angry red glow around head
            draw.ellipse([rx - 18, ry - 14, rx + 18, ry + 26],
                         outline=(220, 50, 50), width=3)
        else:
            # Helmet
            draw.ellipse([rx - 14, ry - 10, rx + 14, ry + 22],
                         fill=(30, 100, 180), outline=(20, 70, 140), width=2)
            # Visor
            draw.arc([rx - 12, ry + 2, rx + 12, ry + 20],
                     start=0, end=180, fill=(180, 220, 255), width=3)

    # Number plate
    pw, ph = 120, 38
    px = mc_x + 25
    py = mc_y + 95
    draw.rectangle([px, py, px + pw, py + ph], fill=(255, 255, 255), outline=(0, 0, 0), width=2)
    # Blue strip at top (IND plate style)
    draw.rectangle([px, py, px + pw, py + 10], fill=(0, 0, 180))
    # Plate text
    try:
        # Try to use a monospace font if available
        font = ImageFont.truetype("C:/Windows/Fonts/cour.ttf", 16)
        small_font = ImageFont.truetype("C:/Windows/Fonts/cour.ttf", 8)
    except Exception:
        font = ImageFont.load_default()
        small_font = font

    draw.text((px + 4, py + 12), plate_text, fill=(0, 0, 0), font=font)
    draw.text((px + 4, py + 1), "IND", fill=(255, 255, 255), font=small_font)

    # Violation overlay
    if violation:
        # Red overlay at top
        overlay = Image.new("RGBA", (W, 50), (220, 30, 30, 160))
        img_rgba = img.convert("RGBA")
        img_rgba.paste(overlay, (0, 0), overlay)
        img = img_rgba.convert("RGB")
        draw = ImageDraw.Draw(img)
        try:
            bold_font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22)
        except Exception:
            bold_font = ImageFont.load_default()
        draw.text((W // 2 - 120, 10), "⚠ VIOLATION DETECTED", fill=(255, 255, 100), font=bold_font)

    # Timestamp overlay
    ts = datetime.datetime.now().strftime("%Y-%m-%d  %H:%M:%S")
    draw.text((8, H - 22), f"CAM-01  {ts}", fill=(200, 200, 200))

    return img


def _save_violation_image(img: Image.Image, violation_id_hint: str) -> str:
    """Save PIL image to disk and return relative path."""
    filename = f"violation_{violation_id_hint}.jpg"
    filepath = os.path.join(IMAGE_DIR, filename)
    img.save(filepath, "JPEG", quality=85)
    return f"violation_images/{filename}"


# ──────────────────────────────────────────────
# Simulator thread
# ──────────────────────────────────────────────

_running = False
_thread = None
_latest_events = []   # circular buffer of last 20 events


def get_latest_events(n=10):
    return list(reversed(_latest_events[-n:]))


def _simulate_loop():
    global _latest_events
    while _running:
        try:
            # Run detection pipeline
            detection = detector.detect(None)
            violation_event = analyze_detection(detection)

            if violation_event:
                plate_text = extract_plate_text()
                location = random.choice(LOCATIONS)
                now = datetime.datetime.now()

                is_repeat = tracker.is_repeat_offender(plate_text)

                # Generate synthetic image
                img = _draw_motorcycle_scene(
                    violation=True,
                    rider_count=detection.rider_count,
                    plate_text=plate_text,
                )
                ts_str = now.strftime("%Y%m%d_%H%M%S_%f")
                image_path = _save_violation_image(img, ts_str)

                # Store in DB
                vid = insert_violation(
                    vehicle_number=plate_text,
                    date=now.strftime("%Y-%m-%d"),
                    time=now.strftime("%H:%M:%S"),
                    location=location,
                    image_path=image_path,
                    violation_type=violation_event.violation_type,
                    confidence=violation_event.confidence,
                    is_repeat=is_repeat,
                    rider_count=violation_event.rider_count,
                )

                tracker.record(plate_text)

                event = {
                    "violation_id": vid,
                    "vehicle_number": plate_text,
                    "date": now.strftime("%Y-%m-%d"),
                    "time": now.strftime("%H:%M:%S"),
                    "location": location,
                    "image_path": image_path,
                    "violation_type": violation_event.violation_type,
                    "confidence": round(violation_event.confidence, 3),
                    "is_repeat": is_repeat,
                    "rider_count": violation_event.rider_count,
                }
                _latest_events.append(event)
                if len(_latest_events) > 50:
                    _latest_events = _latest_events[-50:]

        except Exception as e:
            print(f"[Simulator] Error: {e}")

        # Wait between events
        wait = random.uniform(SIMULATION_INTERVAL_MIN, SIMULATION_INTERVAL_MAX)
        time.sleep(wait)


def start_simulator():
    global _running, _thread
    if _running:
        return
    _running = True
    _thread = threading.Thread(target=_simulate_loop, daemon=True)
    _thread.start()
    print("[Simulator] Started background simulation")


def stop_simulator():
    global _running
    _running = False
    print("[Simulator] Stopped")


def is_running():
    return _running
