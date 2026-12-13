import json
import subprocess
import sys
import unittest
from pathlib import Path


APP = Path(__file__).with_name("app.py")
DADOS = {
    "origem": "Origem fictícia",
    "destino": "Destino fictício",
    "modo": "carro",
    "diagnostico": True,
    "alternativas": [
        {"nome": "Primeira", "paradas": ["Parada fictícia"]},
        {"nome": "Pedal", "modo": "bicicleta", "paradas": []},
        {"nome": "Última", "modo": "carro", "paradas": []},
    ],
}


def cli(*args, data=DADOS):
    return subprocess.run(
        [sys.executable, str(APP), "-", *args],
        input=json.dumps(data), capture_output=True, text=True,
        encoding="utf-8", check=False, timeout=10,
    )


class FiltroModoTest(unittest.TestCase):
    def test_respeita_modo_efetivo_e_ordem(self):
        processo = cli("--modo", "carro")
        self.assertEqual(processo.returncode, 0, processo.stderr)
        resultado = json.loads(processo.stdout)
        self.assertEqual([rota["nome"] for rota in resultado["rotas"]], ["Primeira", "Última"])
        self.assertEqual(resultado["quantidade"], 2)
        self.assertEqual(resultado["resumo_por_modo"], {"carro": {"alternativas": 2, "paradas": 1}})

    def test_resumo_filtrado_e_saida_vazia(self):
        resumo = cli("--modo", "bicicleta", "--resumo")
        self.assertEqual(resumo.returncode, 0, resumo.stderr)
        self.assertEqual(json.loads(resumo.stdout),
                         {"quantidade": 1, "resumo_por_modo": {"bicicleta": {"alternativas": 1, "paradas": 0}}})
        vazio = cli("--modo", "onibus", "--resumo-csv")
        self.assertEqual(vazio.returncode, 0, vazio.stderr)
        self.assertEqual(vazio.stdout.splitlines(), ['"modo";"alternativas";"paradas"'])
        completo = cli("--modo", "onibus", "--csv")
        self.assertEqual(completo.returncode, 0, completo.stderr)
        self.assertEqual(completo.stdout.splitlines(), cli("--csv").stdout.splitlines()[:1])

    def test_nao_ignora_alternativa_invalida_fora_da_selecao(self):
        dados = {**DADOS, "alternativas": [*DADOS["alternativas"],
                  {"nome": "Caminhada", "modo": "a-pe", "paradas": "inválido"}]}
        processo = cli("--modo", "carro", "--resumo", data=dados)
        self.assertEqual(processo.returncode, 2)
        self.assertEqual(processo.stdout, "")
        self.assertIn("Não foi possível gerar o resumo", processo.stderr)
