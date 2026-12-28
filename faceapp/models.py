import os
import urllib.request

from . import config

BASE = "https://github.com/opencv/opencv_zoo/raw/main/models/"
FILES = {
    "detector": "face_detection_yunet/face_detection_yunet_2023mar.onnx",
    "recognizer": "face_recognition_sface/face_recognition_sface_2021dec.onnx",
}


def path(kind):
    """Return the local model path, downloading it the first time."""
    os.makedirs(config.MODEL_DIR, exist_ok=True)
    target = os.path.join(config.MODEL_DIR, os.path.basename(FILES[kind]))
    if not os.path.exists(target):
        print("Downloading", kind)
        urllib.request.urlretrieve(BASE + FILES[kind], target + ".part")
        os.rename(target + ".part", target)
    return target
