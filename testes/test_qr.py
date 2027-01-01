import json
import unittest

from apoio import ComServidor, gitatas


class QrNaRede(ComServidor):
    def test_painel_informa_endereco_da_rede(self):
        ip = json.loads(self.get("/api/base"))["ip"]
        self.assertEqual(ip, gitatas.lan_ip())
        self.assertFalse(ip.startswith("127."))

    def test_qr_usa_o_endereco_da_rede(self):
        self.assertIn("const url=base+'/p/'+p.token;", gitatas.PANEL)
        self.assertNotIn("location.origin+'/p/'", gitatas.PANEL)


if __name__ == "__main__":
    unittest.main()
