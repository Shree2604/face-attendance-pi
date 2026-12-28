import os
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from . import config


class _Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def start():
    """Serve only the out/ folder so photos can be viewed in a browser."""
    os.makedirs(config.OUT_DIR, exist_ok=True)
    server = ThreadingHTTPServer(("", config.PORT), partial(_Quiet, directory=config.OUT_DIR))
    threading.Thread(target=server.serve_forever, daemon=True).start()
