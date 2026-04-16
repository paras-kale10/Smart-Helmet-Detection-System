import cv2
import time

def save_face(frame, box):
    x1, y1, x2, y2 = map(int, box.xyxy[0])
    face = frame[y1:y2, x1:x2]
    filename = f"data/temp_faces/face_{int(time.time())}.jpg"
    cv2.imwrite(filename, face)
    return filename
