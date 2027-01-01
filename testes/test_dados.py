import os
import sys
import unittest
from unittest import mock

from apoio import gitatas


class PastaDosDados(unittest.TestCase):
    def test_no_exe_os_dados_ficam_ao_lado_dele(self):
        exe = os.path.abspath(os.path.join("programas", "gitAtas.exe"))
        with mock.patch.object(sys, "frozen", True, create=True), \
                mock.patch.object(sys, "executable", exe):
            self.assertEqual(gitatas.base_dir(), os.path.dirname(exe))

    def test_no_python_os_dados_ficam_ao_lado_do_arquivo(self):
        self.assertEqual(gitatas.base_dir(),
                         os.path.dirname(os.path.abspath(gitatas.__file__)))


if __name__ == "__main__":
    unittest.main()
