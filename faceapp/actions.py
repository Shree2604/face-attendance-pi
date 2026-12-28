import os
import time

import cv2

from . import config, server, storage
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
        faces = engine.find(img)
        shot = f"shot_{len(samples) + 1}.jpg"
        if len(faces) == 1:
            samples.append(engine.embed(img, faces[0]).tolist())
        for face in faces:  # draw only after embed, so the boxes don't affect it
            draw_face(img, face[:4].astype(int), name if len(faces) == 1 else None)
        _save(shot, img)
        print(f"Captured, faces found: {len(faces)}. See it: {server.url}/{shot}")
        if len(faces) != 1:
            print("Need exactly one face, retrying")
            continue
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
    print(f"Captured, faces found: {len(faces)}. See it: {server.url}/result.jpg")
    for n, i in enumerate(sorted(range(len(faces)), key=lambda i: faces[i][0]), 1):
        print(f"  Face {n} from the left: {names.get(i, 'Unknown')}")
    print("Present:", ", ".join(names.values()) or "no registered person")
    print("Unknown:", len(faces) - len(names))
