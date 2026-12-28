import json
import os
import socket
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from . import config

url = ""  # set by start(), used to print links to photos
PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "page.html")


class _Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, live, **kwargs):
        self.live = live
        super().__init__(*args, **kwargs)

    def log_message(self, *args):
        pass

    def _send(self, content_type, body):
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            with open(PAGE, "rb") as f:
                self._send("text/html; charset=utf-8", f.read())
        elif self.path == "/status":
            self._send("application/json", json.dumps(self.live.status()).encode())
        elif self.path == "/stream":
            self._stream()
        else:
            super().do_GET()  # saved photos in out/

    def _stream(self):
        self.send_response(200)
        self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=frame")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        count = 0
        try:
            while self.live.alive:
                count = self.live.wait(count)
                if self.live.jpeg:
                    self.wfile.write(b"--frame\r\nContent-Type: image/jpeg\r\n\r\n"
                                     + self.live.jpeg + b"\r\n")
        except (BrokenPipeError, ConnectionResetError):
            pass  # browser tab closed


def _address():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("10.255.255.255", 1))  # sends nothing, only picks the network card
            return s.getsockname()[0]
        except OSError:
            return socket.gethostname() + ".local"


def start(live):
    """Serve the live page and the out/ folder, and print the link."""
    global url
    os.makedirs(config.OUT_DIR, exist_ok=True)
    handler = partial(_Handler, directory=config.OUT_DIR, live=live)
    server = ThreadingHTTPServer(("", config.PORT), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://{_address()}:{config.PORT}"
    print(f"\n  Live view: {url}\n"
          "  Open this link in the browser on your computer.")
