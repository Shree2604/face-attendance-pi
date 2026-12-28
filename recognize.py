"""Take a group photo and show who is present."""
from faceapp import actions, camera, server, storage
from faceapp.live import Live
from faceapp.recognizer import FaceEngine

if not storage.load():
    raise SystemExit("Nobody registered. Run python register.py first.")

engine = FaceEngine()
live = Live(engine, camera.open_camera())
server.start(live)
try:
    while input("\nPress Enter for a group photo, or q to quit: ").strip().lower() != "q":
        actions.group_photo(engine, live)
finally:
    live.stop()
