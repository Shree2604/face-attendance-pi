"""Take a group photo and show who is present."""
from faceapp import actions, camera, server, storage
from faceapp.recognizer import FaceEngine

if not storage.load():
    raise SystemExit("Nobody registered. Run python register.py first.")

engine = FaceEngine()
grab = camera.open_camera()
server.start()
while input("\nPress Enter for a group photo, or q to quit: ").strip().lower() != "q":
    actions.group_photo(engine, grab)
