import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from urllib.parse import parse_qs, urlparse
from zipfile import ZipFile

from app import VERSION
from gerar_pacote import FILES, gerar


class DistribuicaoTest(unittest.TestCase):
    def test_pacote_reproduzivel_e_cli_extraida(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            a, b = root / "a.zip", root / "b.zip"
            gerar(a)
            gerar(b)
            self.assertEqual(a.read_bytes(), b.read_bytes())
            with self.assertRaises(FileExistsError):
                gerar(a)
            prefix = f"mobilidade-rotas-rn-{VERSION}/"
            with ZipFile(a) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(set(z.namelist()), {prefix + n for n in FILES})
                z.extractall(root)
            app = root / prefix / "app.py"
            fixture = root / "privado.json"
            fixture.write_text(json.dumps({"origem": "Origem fictícia", "destino": "Destino fictício",
                "modo": "carro", "alternativas": [
                    {"nome": "Direta", "paradas": []},
                    {"nome": "Com parada", "paradas": ["Parada fictícia"]}]}), encoding="utf-8")
            antes = hashlib.sha256(fixture.read_bytes()).digest()
            def cli(*args):
                return subprocess.check_output([sys.executable, str(app), *args], cwd=root)
            self.assertEqual(cli("--version").strip(), VERSION.encode())
            self.assertEqual(cli(str(fixture), "--validar"), b"")
            relatorio = json.loads(cli(str(fixture)))
            self.assertEqual(relatorio["quantidade"], 2)
            url = urlparse(relatorio["rotas"][1]["google_maps"])
            self.assertEqual(url.netloc, "www.google.com")
            self.assertEqual(parse_qs(url.query)["waypoints"], ["Parada fictícia"])
            resumo = cli(str(fixture), "--resumo")
            self.assertNotIn(b"fict", resumo)
            self.assertEqual(json.loads(resumo)["quantidade"], 2)
            csv_texto = cli(str(fixture), "--resumo-csv", "--max-paradas", "0")
            self.assertEqual(list(csv.DictReader(io.StringIO(csv_texto.decode()), delimiter=";")),
                             [{"modo": "carro", "alternativas": "1", "paradas": "0"}])
            self.assertEqual(hashlib.sha256(fixture.read_bytes()).digest(), antes)
