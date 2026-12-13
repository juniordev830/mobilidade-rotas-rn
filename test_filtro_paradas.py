import json
from pathlib import Path
import subprocess
import sys
import unittest


APP = Path(__file__).with_name("app.py")
DATA = {
    "origem": "Origem fictícia", "destino": "Destino fictício", "modo": "carro",
    "alternativas": [
        {"nome": "Com parada", "paradas": ["Ponto fictício"]},
        {"nome": "Direta", "paradas": []},
        {"nome": "Pedal direto", "paradas": [], "modo": "bicicleta"},
    ],
}


class FiltroParadasTest(unittest.TestCase):
    def execute(self, *args, data=DATA):
        return subprocess.run(
            [sys.executable, str(APP), "-", *args],
            input=json.dumps(data), capture_output=True, encoding="utf-8",
        )

    def test_zero_seleciona_rotas_diretas_e_combina_com_modo(self):
        result = self.execute("--max-paradas", "0", "--modo", "carro")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([r["nome"] for r in json.loads(result.stdout)["rotas"]], ["Direta"])
        summary = self.execute("--max-paradas", "1", "--resumo")
        self.assertEqual(summary.returncode, 0, summary.stderr)
        self.assertEqual(json.loads(summary.stdout), {
            "quantidade": 3,
            "resumo_por_modo": {
                "carro": {"alternativas": 2, "paradas": 1},
                "bicicleta": {"alternativas": 1, "paradas": 0},
            },
        })

    def test_valida_limite_e_todas_as_rotas_mesmo_com_filtro(self):
        for value in ("-1", "4", "1.5"):
            with self.subTest(value=value):
                result = self.execute("--max-paradas", value)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn("--max-paradas", result.stderr)
        data = {**DATA, "alternativas": [
            *DATA["alternativas"], {"nome": "Inválida", "paradas": ["A|B"]},
        ]}
        result = self.execute("--max-paradas", "0", "--resumo-csv", data=data)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertNotIn("A|B", result.stderr)
