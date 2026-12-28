import os
import time

import cv2

from . import config, storage
from .live import draw_face


def _countdown(live, text):
    for i in (3, 2, 1):
        live.message = f"{text} in {i}..."
        print(live.message, flush=True)
        time.sleep(1)
    live.message = ""


def _save(name, img):
    cv2.imwrite(os.path.join(config.OUT_DIR, name), img)


def register(engine, live):
    name = input("Name: ").strip()
    if not name:
        return
    samples = []
    for _ in range(3 * config.SAMPLES):
        _countdown(live, f"Shot {len(samples) + 1}/{config.SAMPLES}")
        img = live.snapshot()
        _save("last.jpg", img)
        faces = engine.find(img)
        if len(faces) != 1:
            print(f"Saw {len(faces)} faces, retrying")
            continue
        samples.append(engine.embed(img, faces[0]).tolist())
        if len(samples) == config.SAMPLES:
            storage.add(name, samples)
            print("Registered", name)
            return
    print("Failed. Check lighting and camera view.")


def group_photo(engine, live):
    people = storage.load()
    _countdown(live, "Group photo")
    img = live.snapshot()
    faces = engine.find(img)
    names = engine.match([engine.embed(img, f) for f in faces], people)
    for i, face in enumerate(faces):
        draw_face(img, face[:4].astype(int), names.get(i))
    _save("result.jpg", img)
    live.photos += 1
    print("Present:", ", ".join(names.values()) or "nobody registered")
    print("Unknown:", len(faces) - len(names))
