import cv2
import time

def notify(image, plate):
    filename = f"data/violations/violation_{int(time.time())}.jpg"
    cv2.imwrite(filename, image)
    print("🚨 Sent to officers:", plate)
