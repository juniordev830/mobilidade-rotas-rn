"""Reject private values without reproducing them in diagnostics."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

APP = Path(__file__).with_name("app.py")
PRIVATE = "LOCAL_FICTICIO_PRIVADO"
DATA = {"origem": "A fictício", "destino": "B fictício", "modo": "carro",
        "alternativas": [{"nome": "Rota", "paradas": []}]}


class PrivacidadeCliTest(unittest.TestCase):
    def executar(self, *args, entrada=None):
        return subprocess.run([sys.executable, str(APP), *args],
                              input=entrada, capture_output=True, timeout=5)

    def confirmar(self, resultado, marker=PRIVATE.encode()):
        self.assertEqual((resultado.returncode, resultado.stdout), (2, b""))
        self.assertNotIn(marker, resultado.stderr)
        self.assertNotIn(b"Traceback", resultado.stderr)

    def test_modo_invalido_nao_revela_valor(self):
        dados = {**DATA, "alternativas": [{"nome": "Rota", "paradas": [], "modo": PRIVATE}]}
        self.confirmar(self.executar("-", entrada=json.dumps(dados).encode()))

    def test_chave_duplicada_e_estrita_nao_revelam_nome(self):
        self.confirmar(self.executar("-", entrada=('{ "%s":1,"%s":2}' % (PRIVATE, PRIVATE)).encode()))
        self.confirmar(self.executar("-", "--estrito", entrada=json.dumps({**DATA, PRIVATE: 1}).encode()))

    def test_argumentos_invalidos_nao_revelam_valores(self):
        for flags in (("--modo", PRIVATE), ("--max-paradas", PRIVATE), (PRIVATE,)):
            with self.subTest(flags=flags):
                self.confirmar(self.executar("-", *flags, entrada=json.dumps(DATA).encode()))

    def test_caminho_e_bytes_invalidos_nao_revelam_valores(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.confirmar(self.executar(str(Path(tmp) / PRIVATE)))
        self.confirmar(self.executar("-", entrada=b'{"origem":"\xff"}'), b"0xff")
