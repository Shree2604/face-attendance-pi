import threading

import cv2
import numpy as np

from . import config, models


class FaceEngine:
    def __init__(self):
        self.lock = threading.Lock()  # live view and terminal share the models
        self.detector = cv2.FaceDetectorYN.create(models.path("detector"), "", (320, 320), 0.8)
        self.recognizer = cv2.FaceRecognizerSF.create(models.path("recognizer"), "")

    def find(self, img):
        with self.lock:
            self.detector.setInputSize((img.shape[1], img.shape[0]))
            _, faces = self.detector.detect(img)
        return [] if faces is None else faces

    def embed(self, img, face):
        with self.lock:
            v = self.recognizer.feature(self.recognizer.alignCrop(img, face)).flatten()
        return v / np.linalg.norm(v)

    def match(self, vectors, people):
        """Give each face at most one name, best scores first."""
        scores = sorted(((max(float(np.dot(v, s)) for s in samples), i, name)
                         for i, v in enumerate(vectors)
                         for name, samples in people.items()), reverse=True)
        names = {}
        for score, i, name in scores:
            if score >= config.MATCH_THRESHOLD and i not in names and name not in names.values():
                names[i] = name
        return names
