import os
import unittest
import urllib.error

from apoio import ComServidor, gitatas


class Acesso(ComServidor):
    def code(self, path, raw=None):
        try:
            if raw is None:
                self.get(path)
            else:
                self.post(path, raw=raw)
        except urllib.error.HTTPError as e:
            return e.code
        return 200

    def test_arquivos_de_estado_e_chave_nunca_saem(self):
        self.reuniao()
        open(os.path.join(gitatas.DATA, "key.pem"), "w").close()
        self.assertEqual(self.code("/audio/estado.json"), 404)
        self.assertEqual(self.code("/audio/key.pem"), 404)

    def test_celular_da_rede_so_alcanca_o_gravador(self):
        m = self.reuniao()
        token = m["participants"][0]["token"]
        antes = gitatas.Handler.is_local
        gitatas.Handler.is_local = lambda self: False
        self.addCleanup(setattr, gitatas.Handler, "is_local", antes)
        for path in ("/", "/api/meetings", "/api/contacts", "/api/meetings/" + m["id"],
                     "/api/export/" + m["id"] + ".md", "/audio/estado.json"):
            self.assertEqual(self.code(path), 403, path)
        for path in ("/api/meetings", "/api/send/" + m["id"],
                     "/api/ata/" + m["id"], "/api/regen/" + m["id"]):
            self.assertEqual(self.code(path, b"{}"), 403, path)
        for path in ("/p/" + token, "/api/who/" + token,
                     "/api/meeting-by-token/" + token):
            self.assertEqual(self.code(path), 200, path)
        self.assertEqual(self.code("/api/chunk/%s?seq=1" % token, b"a"), 200)


if __name__ == "__main__":
    unittest.main()
