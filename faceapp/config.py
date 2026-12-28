import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(ROOT, "models")
OUT_DIR = os.path.join(ROOT, "out")
PEOPLE_FILE = os.path.join(ROOT, "data", "people.json")
CAMERA_SIZE = (1640, 1232)
ROTATE_180 = False
MATCH_THRESHOLD = 0.4
SAMPLES = 5
PORT = 8000
