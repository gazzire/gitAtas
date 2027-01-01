"""Servidor de teste com dados numa pasta temporaria."""
import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import gitatas


class ComServidor(unittest.TestCase):
    def setUp(self):
        antes = (gitatas.DATA, gitatas.STATE_FILE, gitatas.STATE)
        tmp = tempfile.TemporaryDirectory()
        gitatas.DATA = tmp.name
        gitatas.STATE_FILE = os.path.join(tmp.name, "estado.json")
        gitatas.STATE = {"meetings": {}, "contacts": []}
        server = ThreadingHTTPServer(("127.0.0.1", 0), gitatas.Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.base = "http://127.0.0.1:%d" % server.server_address[1]

        def fim():
            server.shutdown()
            server.server_close()
            gitatas.DATA, gitatas.STATE_FILE, gitatas.STATE = antes
            tmp.cleanup()
        self.addCleanup(fim)

    def get(self, path):
        return urllib.request.urlopen(self.base + path).read()

    def post(self, path, data=None, raw=None):
        body = raw if raw is not None else json.dumps(data or {}).encode()
        return json.load(urllib.request.urlopen(self.base + path, data=body))

    def reuniao(self):
        return self.post("/api/meetings", {"title": "T", "participants": [
            {"name": "Ana", "email": "a@x.com"}]})
