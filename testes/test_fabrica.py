"""A fabrica precisa estar ligada e os arquivos que ela usa precisam existir."""
import os
import unittest

RAIZ = os.path.join(os.path.dirname(__file__), "..")


class Fabrica(unittest.TestCase):
    def test_ligada_e_com_tudo_no_lugar(self):
        with open(os.path.join(RAIZ, ".github", "workflows", "fabrica.yml"),
                  encoding="utf-8") as f:
            fabrica = f.read()
        for arquivo in ("gitatas.py", "gitatas.ico", "android/build-apk.sh"):
            self.assertIn(arquivo, fabrica)
            self.assertTrue(os.path.isfile(os.path.join(RAIZ, arquivo)), arquivo)

    def test_botoes_do_readme_baixam_o_que_a_fabrica_publica(self):
        with open(os.path.join(RAIZ, "README.md"), encoding="utf-8") as f:
            leiame = f.read()
        for nome in ("gitAtas.exe", "gitAtas.apk"):
            self.assertIn("/releases/latest/download/" + nome, leiame)


if __name__ == "__main__":
    unittest.main()
