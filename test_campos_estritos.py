import json
from pathlib import Path
import subprocess
import sys
import unittest


APP = Path(__file__).with_name("app.py")


class CamposEstritosTest(unittest.TestCase):
    def cli(self, *args, extras=None, campos=None):
        data = {
            "origem": "Origem fictícia",
            "destino": "Destino fictício",
            "modo": "carro",
            "alternativas": [
                {"nome": "Direta", "paradas": []},
                {"nome": "Com parada", "paradas": ["Parada fictícia"], **(campos or {})},
            ],
            **(extras or {}),
        }
        return subprocess.run([sys.executable, str(APP), "-", *args], input=json.dumps(data),
                              capture_output=True, encoding="utf-8", check=False)

    def test_cenario_valido_preserva_saida(self):
        normal = self.cli()
        estrito = self.cli("--estrito")
        self.assertEqual((0, normal.stdout), (estrito.returncode, estrito.stdout))

    def test_rejeita_erro_de_digitacao_mesmo_em_alternativa_filtrada(self):
        campos = {"evitar_pedagio": True}
        normal = self.cli("--max-paradas", "0", campos=campos)
        self.assertEqual(normal.returncode, 0, normal.stderr)
        estrito = self.cli("--max-paradas", "0", "--estrito", campos=campos)
        self.assertEqual((estrito.returncode, estrito.stdout), (2, ""))
        self.assertIn("alternativa 2.", estrito.stderr)
        self.assertNotIn("evitar_pedagio", estrito.stderr)

    def test_rejeita_campo_global_com_diagnostico_privado_em_resumo(self):
        extras = {"campo-fictício": "valor privado"}
        for formato in ("--resumo", "--resumo-csv"):
            with self.subTest(formato=formato):
                resultado = self.cli(formato, "--estrito", extras=extras)
                self.assertEqual((resultado.returncode, resultado.stdout), (2, ""))
                self.assertIn("Revise o JSON", resultado.stderr)
                self.assertNotIn("campo-fictício", resultado.stderr)
                self.assertNotIn("valor privado", resultado.stderr)
