import cv2
from camera import start_camera, read_frame, stop_camera
from helmet_detector import detect
from violation_logic import is_helmet_violation, update_violation
from signal_control import apply_delay
from number_plate import read_plate
from notifier import notify
from utils.drawing import draw_box

cap = start_camera()

while cap.isOpened():
    ret, frame = read_frame(cap)
    if not ret:
        break

    results = detect(frame)

    labels = []
    for r in results:
        for box in r.boxes:
            cls = int(box.cls[0])
            label = r.names[cls]
            labels.append(label)
            draw_box(frame, box, label)

    if is_helmet_violation(labels):
        apply_delay()
        count = update_violation("temp_id")

        if count > 1:
            plate = read_plate(frame)
            notify(frame, plate)

    cv2.imshow("Smart Traffic System", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

stop_camera(cap)
