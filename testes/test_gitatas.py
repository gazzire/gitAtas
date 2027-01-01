"""Testes do nucleo do gitAtas. Rodar: python3 -m unittest discover testes"""
import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import gitatas


class GitAtasTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), gitatas.Handler)
        cls.port = cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def post(self, path, data=None, raw=None):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}{path}",
            data=raw if raw is not None else json.dumps(data or {}).encode(),
            headers={"Content-Type": "application/json"})
        return json.load(urllib.request.urlopen(req))

    def get(self, path):
        return urllib.request.urlopen(
            f"http://127.0.0.1:{self.port}{path}").read()

    def test_fluxo_completo(self):
        m = self.post("/api/meetings", {
            "title": "Teste",
            "participants": [
                {"name": "André", "surname": "Gazire", "email": "a@x.com"},
                {"name": "Maria", "surname": "Silva", "email": "m@x.com"}]})
        a, b = [p["token"] for p in m["participants"]]
        self.assertNotEqual(a, b)
        self.assertEqual(self.post(f"/api/chunk/{a}?seq=1", raw=b"audio")["seq"], 1)
        self.post(f"/api/event/{a}", {"type": "interim", "text": "fica decidido"})
        live = json.loads(self.get(f"/api/meeting-by-token/{b}"))
        self.assertEqual(live["live"]["André Gazire"], "fica decidido")
        self.post(f"/api/event/{a}",
                  {"type": "transcript", "text": "Fica decidido lançar sexta"})
        self.post(f"/api/event/{b}",
                  {"type": "transcript", "text": "Eu faço o convite"})
        self.post(f"/api/event/{a}", {"type": "confirm"})
        ata = self.get(f"/api/export/{m['id']}.md").decode()
        self.assertIn("Fica decidido lançar sexta", ata)
        self.assertIn("Eu faço o convite | Maria Silva", ata)
        self.assertIn("André Gazire: confirmou", ata)
        pdf = self.get(f"/api/export/{m['id']}.pdf")
        self.assertTrue(pdf.startswith(b"%PDF"))
        regen = self.post(f"/api/regen/{m['id']}", {"email": "a@x.com"})
        self.assertNotEqual(regen["participants"][0]["token"], a)
        send = self.post(f"/api/send/{m['id']}")
        self.assertFalse(send["ok"])  # sem SMTP configurado, nao finge envio


if __name__ == "__main__":
    unittest.main()
