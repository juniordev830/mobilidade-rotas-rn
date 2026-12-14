import csv
import io
import json
import subprocess
import sys
import unittest
from pathlib import Path

APP = Path(__file__).with_name("app.py")
DATA = {
    "origem": "Origem sintética A",
    "destino": "Destino sintético B",
    "modo": "carro",
    "alternativas": [
        {"nome": "Nome sintético C", "paradas": ["Parada sintética D"]},
        {"nome": "Nome sintético E", "modo": "bicicleta", "paradas": []},
    ],
}


def cli(*flags, data=DATA):
    return subprocess.run(
        [sys.executable, str(APP), "-", *flags], input=json.dumps(data),
        capture_output=True, text=True, encoding="utf-8",
    )


class ResumoPrivadoTest(unittest.TestCase):
    def test_only_aggregates(self):
        for diagnostico in (True, False):
            with self.subTest(diagnostico=diagnostico):
                result = cli("--resumo", data={**DATA, "diagnostico": diagnostico})
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr, "")
                self.assertEqual(json.loads(result.stdout), {
                    "quantidade": 2,
                    "resumo_por_modo": {
                        "carro": {"alternativas": 1, "paradas": 1},
                        "bicicleta": {"alternativas": 1, "paradas": 0},
                    },
                })

    def test_invalid_data_does_not_print_values(self):
        result = cli("--resumo", data={**DATA, "alternativas": [DATA["alternativas"][0]] * 2})
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("Revise o JSON", result.stderr)
        self.assertNotIn("sintético", result.stderr)

    def test_summary_and_csv_are_mutually_exclusive(self):
        result = cli("--resumo", "--csv")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("not allowed with argument", result.stderr)

    def test_csv_contains_only_aggregate_columns(self):
        result = cli("--resumo-csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        reader = csv.DictReader(io.StringIO(result.stdout), delimiter=";")
        self.assertEqual(reader.fieldnames, ["modo", "alternativas", "paradas"])
        self.assertEqual(list(reader), [
            {"modo": "carro", "alternativas": "1", "paradas": "1"},
            {"modo": "bicicleta", "alternativas": "1", "paradas": "0"},
        ])

    def test_csv_summary_does_not_print_invalid_data(self):
        result = cli("--resumo-csv", data={**DATA, "alternativas": [DATA["alternativas"][0]] * 2})
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("Revise o JSON", result.stderr)
        self.assertNotIn("sintético", result.stderr)

    def test_csv_summary_excludes_other_output_modes(self):
        for option in ("--resumo", "--csv"):
            with self.subTest(option=option):
                result = cli("--resumo-csv", option)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn("not allowed with argument", result.stderr)

    def test_resumos_nao_dependem_do_tamanho_do_link(self):
        data = {
            **DATA,
            "origem": "á" * 300, "destino": "é" * 300,
            "alternativas": [{"nome": "Alternativa fictícia", "paradas": ["ó" * 300]}],
        }
        for flag in ("--resumo", "--resumo-csv"):
            with self.subTest(flag=flag):
                result = cli(flag, data=data)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertNotIn("Alternativa fictícia", result.stdout)
                self.assertNotIn("google_maps", result.stdout)
                if flag == "--resumo":
                    self.assertEqual(json.loads(result.stdout), {
                        "quantidade": 1, "resumo_por_modo": {"carro": {"alternativas": 1, "paradas": 1}},
                    })
                else:
                    self.assertEqual(list(csv.reader(io.StringIO(result.stdout), delimiter=";"))[-1],
                                     ["carro", "1", "1"])
        detailed = cli(data=data)
        self.assertEqual(detailed.returncode, 2)
        self.assertEqual(detailed.stdout, "")
        self.assertIn("limite do Google Maps", detailed.stderr)

    def test_resumo_ainda_valida_modo_e_paradas_de_rotas_ocultas(self):
        for invalid in ({"nome": "Inválida", "modo": "outro", "paradas": []},
                        {"nome": "Inválida", "modo": "carro", "paradas": ["ponto | outro"]}):
            data = {**DATA, "alternativas": [*DATA["alternativas"], invalid]}
            result = cli("--resumo", "--modo", "bicicleta", data=data)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            self.assertNotIn("Inválida", result.stderr)
