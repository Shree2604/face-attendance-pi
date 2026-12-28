import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from faceapp.recognizer import FaceEngine

FaceEngine()
print("PASS: both models downloaded and loaded")
