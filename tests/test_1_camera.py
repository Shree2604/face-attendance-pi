import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2

from faceapp import camera, config

os.makedirs(config.OUT_DIR, exist_ok=True)
grab = camera.open_camera()
path = os.path.join(config.OUT_DIR, "test.jpg")
cv2.imwrite(path, grab())
print("PASS: photo saved to", path)
