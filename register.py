"""Register people, one at a time."""
from faceapp import actions, camera, server
from faceapp.recognizer import FaceEngine

engine = FaceEngine()
grab = camera.open_camera()
server.start()
while input("\nPress Enter to register a person, or q to quit: ").strip().lower() != "q":
    actions.register(engine, grab)
