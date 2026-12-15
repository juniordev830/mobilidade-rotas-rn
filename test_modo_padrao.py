import json
from pathlib import Path
import subprocess
import sys
import unittest


class ModoPadraoCliTest(unittest.TestCase):
    def consulta(self, **campos):
        dados = {
            "origem": "Origem fictícia",
            "destino": "Destino fictício",
            "alternativas": [{"nome": "Direta", "modo": "a-pe", "paradas": []}],
            **campos,
        }
        return subprocess.run(
            [sys.executable, str(Path(__file__).with_name("app.py")), "-", "--resumo"],
            input=json.dumps(dados), text=True, capture_output=True, check=False,
        )

    def test_nao_ignora_modo_padrao_invalido_quando_todas_as_rotas_tem_modo(self):
        for modo in ("desconhecido", "", None):
            with self.subTest(modo=modo):
                r = self.consulta(modo=modo)
                self.assertEqual((r.returncode, r.stdout), (2, ""))

    def test_aceita_modo_padrao_omitido_quando_todas_as_rotas_tem_modo(self):
        r = self.consulta()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["quantidade"], 1)

    def test_normaliza_espacos_do_modo_padrao_valido(self):
        r = self.consulta(modo="  a-pe  ", alternativas=[{"nome": "Direta", "paradas": []}])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["resumo_por_modo"]["a-pe"]["alternativas"], 1)
