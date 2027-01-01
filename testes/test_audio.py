import os
import unittest

from apoio import ComServidor, gitatas


class Audio(ComServidor):
    def test_recarregar_o_celular_nao_apaga_audio(self):
        m = self.reuniao()
        token = m["participants"][0]["token"]
        url = "/api/chunk/%s?" % token
        self.post(url + "rec=100&seq=1", raw=b"antes")
        self.post(url + "rec=100&seq=1", raw=b"antes")  # reenvio
        self.post(url + "rec=200&seq=1", raw=b"depois")
        self.post(url + "seq=1", raw=b"velho")  # celular com pagina antiga
        self.post(url + "seq=1", raw=b"velho recarregado")
        pasta = os.path.join(gitatas.DATA, m["id"], token)
        audios = []
        for nome in os.listdir(pasta):
            with open(os.path.join(pasta, nome), "rb") as f:
                audios.append(f.read())
        self.assertEqual(sorted(audios),
                         [b"antes", b"depois", b"velho", b"velho recarregado"])
        self.assertEqual(gitatas.STATE["meetings"][m["id"]]["participants"][0]["chunks"], 4)


if __name__ == "__main__":
    unittest.main()
