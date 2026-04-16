import cv2

def start_camera(source=0):
    cap = cv2.VideoCapture(source)
    return cap

def read_frame(cap):
    ret, frame = cap.read()
    return ret, frame

def stop_camera(cap):
    cap.release()
    cv2.destroyAllWindows()
