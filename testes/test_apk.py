"""Regras do aplicativo Android que dao para provar no computador."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
ANDROID = os.path.join(AQUI, "..", "android")
FONTE = os.path.join(ANDROID, "src", "com", "gazire", "gitatas")


class Apk(unittest.TestCase):
    @unittest.skipUnless(shutil.which("javac"), "sem Java neste computador")
    def test_so_confia_no_certificado_confirmado(self):
        with tempfile.TemporaryDirectory() as saida:
            subprocess.run(["javac", "-encoding", "utf8", "-d", saida,
                            os.path.join(FONTE, "Confianca.java"),
                            os.path.join(AQUI, "ConfiancaProva.java")], check=True)
            subprocess.run(["java", "-cp", saida,
                            "com.gazire.gitatas.ConfiancaProva"], check=True)

    def test_a_fabrica_compila_todas_as_classes(self):
        with open(os.path.join(ANDROID, "build-apk.sh"), encoding="utf-8") as f:
            self.assertIn("src/com/gazire/gitatas/*.java", f.read())

    def test_gravador_avisa_o_aplicativo_para_seguir_com_a_tela_apagada(self):
        sys.path.insert(0, os.path.join(AQUI, ".."))
        import gitatas
        self.assertIn("gitAtasApp.gravando(true)", gitatas.PHONE)
        self.assertIn("gitAtasApp.gravando(false)", gitatas.PHONE)
        with open(os.path.join(ANDROID, "AndroidManifest.xml"), encoding="utf-8") as f:
            manifesto = f.read()
        self.assertIn(".GravacaoService", manifesto)
        self.assertIn('android:foregroundServiceType="microphone"', manifesto)


if __name__ == "__main__":
    unittest.main()
