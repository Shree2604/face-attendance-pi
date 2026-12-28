"""Register people, one at a time."""
from faceapp import actions, camera, server
from faceapp.live import Live
from faceapp.recognizer import FaceEngine

engine = FaceEngine()
live = Live(engine, camera.open_camera())
server.start(live)
try:
    while input("\nPress Enter to register a person, or q to quit: ").strip().lower() != "q":
        actions.register(engine, live)
finally:
    live.stop()
