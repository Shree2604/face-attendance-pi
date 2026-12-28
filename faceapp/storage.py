import json
import os

from . import config


def load():
    if not os.path.exists(config.PEOPLE_FILE):
        return {}
    with open(config.PEOPLE_FILE) as f:
        return json.load(f)


def add(name, samples):
    people = load()
    people[name] = samples
    os.makedirs(os.path.dirname(config.PEOPLE_FILE), exist_ok=True)
    with open(config.PEOPLE_FILE + ".tmp", "w") as f:
        json.dump(people, f)
    os.replace(config.PEOPLE_FILE + ".tmp", config.PEOPLE_FILE)  # live view never sees half a file
