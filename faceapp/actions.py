import os
import time

import cv2

from . import config, storage


def _countdown(text):
    for i in (3, 2, 1):
        print(f"{text} in {i}...", flush=True)
        time.sleep(1)


def _save(name, img):
    cv2.imwrite(os.path.join(config.OUT_DIR, name), img)


def register(engine, grab):
    name = input("Name: ").strip()
    if not name:
        return
    samples = []
    for _ in range(3 * config.SAMPLES):
        _countdown(f"Shot {len(samples) + 1}/{config.SAMPLES}")
        img = grab()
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


def group_photo(engine, grab):
    people = storage.load()
    _countdown("Group photo")
    img = grab()
    faces = engine.find(img)
    names = engine.match([engine.embed(img, f) for f in faces], people)
    for i, face in enumerate(faces):
        x, y, w, h = face[:4].astype(int)
        color = (0, 255, 0) if i in names else (0, 0, 255)
        cv2.rectangle(img, (x, y), (x + w, y + h), color, 3)
        cv2.putText(img, names.get(i, "Unknown"), (x, max(y - 10, 25)),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
    _save("result.jpg", img)
    print("Present:", ", ".join(names.values()) or "nobody registered")
    print("Unknown:", len(faces) - len(names))
