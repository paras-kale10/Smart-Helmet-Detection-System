from ultralytics import YOLO

model = YOLO("models/yolov8_helmet.pt")

def detect(frame):
    return model(frame, conf=0.5)
