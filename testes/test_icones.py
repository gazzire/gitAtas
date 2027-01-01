"""Os icones que a fabrica.yml e o build-apk.sh pedem."""
import os
import struct
import unittest

RAIZ = os.path.join(os.path.dirname(__file__), "..")


def ler(*partes):
    with open(os.path.join(RAIZ, *partes), "rb") as f:
        return f.read()


class Icones(unittest.TestCase):
    def test_icone_do_exe(self):
        dados = ler("gitatas.ico")
        self.assertEqual(dados[:4], b"\0\0\1\0")
        self.assertGreaterEqual(struct.unpack("<H", dados[4:6])[0], 4)  # tamanhos

    def test_icone_do_android(self):
        dados = ler("android", "res", "mipmap-xxxhdpi", "ic_launcher.png")
        self.assertEqual(dados[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(struct.unpack(">II", dados[16:24]), (192, 192))


if __name__ == "__main__":
    unittest.main()
