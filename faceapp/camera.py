import cv2

from . import config


def _pi_camera():
    try:
        from picamera2 import Picamera2
    except ImportError:
        return None
    cams = [c for c in Picamera2.global_camera_info() if "usb" not in c["Id"]]
    if not cams:
        return None
    cam = Picamera2(cams[0]["Num"])
    cam.configure(cam.create_preview_configuration(
        main={"size": config.CAMERA_SIZE, "format": "RGB888"}))
    cam.start()
    return cam.capture_array


def _usb_camera():
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
    if not cap.isOpened():
        raise SystemExit("No camera found")

    def grab():
        for _ in range(5):  # drop old buffered frames
            ok, frame = cap.read()
        if not ok:
            raise SystemExit("Camera read failed")
        return frame

    return grab


def open_camera():
    grab = _pi_camera() or _usb_camera()
    if config.ROTATE_180:
        return lambda: cv2.rotate(grab(), cv2.ROTATE_180)
    return grab
