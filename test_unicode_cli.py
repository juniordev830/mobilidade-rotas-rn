import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest


APP = Path(__file__).with_name("app.py")


def cli(names, *args):
    data = {
        "origem": "Origem fictícia",
        "destino": "Destino fictício",
        "modo": "carro",
        "alternativas": [{"nome": nome, "paradas": []} for nome in names],
    }
    return subprocess.run(
        [sys.executable, str(APP), "-", *args],
        input=json.dumps(data), capture_output=True, encoding="utf-8", timeout=10,
    )


class UnicodeCliTest(unittest.TestCase):
    def test_nomes_equivalentes_nao_passam_como_rotas_distintas(self):
        resultado = cli(["Opção Norte", "  OPC\u0327A\u0303O NORTE "])
        self.assertEqual(resultado.returncode, 2, resultado.stderr)
        self.assertEqual(resultado.stdout, "")
        self.assertIn("Nome de alternativa repetido", resultado.stderr)

    def test_unicode_incompleto_nao_gera_relatorio_parcial(self):
        for formato in ((), ("--csv",), ("--resumo",), ("--resumo-csv",)):
            with self.subTest(formato=formato):
                resultado = cli(["Alternativa normal", "Nome \ud800"], *formato)
                self.assertEqual(resultado.returncode, 2, resultado.stderr)
                self.assertEqual(resultado.stdout, "")
                self.assertNotIn("Traceback", resultado.stderr)
                if formato in (("--resumo",), ("--resumo-csv",)):
                    self.assertIn("Revise o JSON", resultado.stderr)
                    self.assertNotIn("Nome", resultado.stderr)
                else:
                    self.assertIn("caractere Unicode incompleto", resultado.stderr)

    def test_unicode_valido_preserva_grafia_e_ordem(self):
        nomes = ["Opc\u0327a\u0303o Sul", "Rota Sul 🚲"]
        resultado = cli(nomes)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual([r["nome"] for r in json.loads(resultado.stdout)["rotas"]], nomes)
        resultado_csv = cli(nomes, "--csv")
        self.assertEqual(resultado_csv.returncode, 0, resultado_csv.stderr)
        linhas = list(csv.reader(io.StringIO(resultado_csv.stdout), delimiter=";"))
        self.assertEqual([r[0] for r in linhas[1:]], nomes)
