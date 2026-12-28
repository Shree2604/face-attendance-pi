"""Read the camera continuously and keep an annotated frame for the browser."""
import threading
import time

import cv2

from . import storage

GREEN, RED, DARK, WHITE = (90, 190, 40), (60, 70, 225), (43, 33, 20), (255, 255, 255)
FONT = cv2.FONT_HERSHEY_DUPLEX
WIDTH = 960  # the preview is shrunk to this so the Pi keeps up


def draw_face(img, box, name):
    """Corner brackets around a face, with a name tag under it."""
    x, y, w, h = box
    color = GREEN if name else RED
    s = img.shape[1] / WIDTH
    t, n = max(2, int(4 * s)), max(8, w // 4)
    for cx, dx in ((x, n), (x + w, -n)):
        for cy, dy in ((y, n), (y + h, -n)):
            cv2.line(img, (cx, cy), (cx + dx, cy), color, t, cv2.LINE_AA)
            cv2.line(img, (cx, cy), (cx, cy + dy), color, t, cv2.LINE_AA)
    label = name or "Unknown"
    (tw, th), _ = cv2.getTextSize(label, FONT, 0.7 * s, 1)
    pad, top = int(8 * s), y + h + int(6 * s)
    cv2.rectangle(img, (x, top), (x + tw + 2 * pad, top + th + 2 * pad), color, -1)
    cv2.putText(img, label, (x + pad, top + th + pad), FONT, 0.7 * s, WHITE, 1, cv2.LINE_AA)


def _draw_message(img, text):
    h, w = img.shape[:2]
    (tw, th), _ = cv2.getTextSize(text, FONT, 1, 2)
    cv2.rectangle(img, (0, h - th - 40), (w, h), DARK, -1)
    cv2.putText(img, text, ((w - tw) // 2, h - 20), FONT, 1, WHITE, 2, cv2.LINE_AA)


class Live:
    def __init__(self, engine, grab):
        self.engine, self.grab = engine, grab
        self.message = ""  # countdown text shown on the video
        self.jpeg, self.frame, self.count = None, None, 0
        self.seen, self.unknown, self.people = [], 0, []
        self.photos = 0  # group photos taken, so the page knows to reload
        self.alive = True
        self.new_frame = threading.Condition()
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self):
        try:
            while self.alive:
                self._step()
        finally:  # also reached if the camera fails
            with self.new_frame:
                self.alive = False
                self.new_frame.notify_all()

    def _step(self):
        frame = self.grab()
        scale = min(1.0, WIDTH / frame.shape[1])
        view = cv2.resize(frame, None, fx=scale, fy=scale)
        people = storage.load()
        faces = self.engine.find(view)
        names = {}
        if people:
            names = self.engine.match([self.engine.embed(view, f) for f in faces], people)
        for i, face in enumerate(faces):
            draw_face(view, face[:4].astype(int), names.get(i))
        if self.message:
            _draw_message(view, self.message)
        jpeg = cv2.imencode(".jpg", view, [cv2.IMWRITE_JPEG_QUALITY, 80])[1].tobytes()
        with self.new_frame:
            self.frame, self.jpeg = frame, jpeg
            self.seen, self.unknown = list(names.values()), len(faces) - len(names)
            self.people = sorted(people)
            self.count += 1
            self.new_frame.notify_all()

    def wait(self, after):
        """Block until there is a frame newer than number `after`."""
        with self.new_frame:
            self.new_frame.wait_for(lambda: self.count > after or not self.alive, timeout=10)
            return self.count

    def snapshot(self):
        """A full-size frame for registering or the group photo."""
        self.wait(self.count)
        if not self.alive:
            raise SystemExit("Camera stopped. Check the connection and run again.")
        return self.frame.copy()

    def status(self):
        return {"people": self.people, "seen": self.seen,
                "unknown": self.unknown, "photos": self.photos}

    def stop(self):
        self.alive = False
        self.thread.join(timeout=3)
