"""Mede a CLI inteira usando apenas alternativas fictícias, sem rede."""
import json
from pathlib import Path
from statistics import median
import subprocess
import sys
from time import perf_counter

from app import MAX_JSON_BYTES

APP = Path(__file__).with_name("app.py")


def medir():
    for tamanho in (1, 10, 25):
        dados = json.dumps({"origem": "Origem fictícia", "destino": "Destino fictício",
            "modo": "carro", "alternativas": [
                {"nome": f"Opção {i}", "paradas": [f"Parada fictícia {j}" for j in range(i % 4)]}
                for i in range(tamanho)]}).encode()
        assert len(dados) <= MAX_JSON_BYTES
        tempos = []
        for _ in range(7):
            inicio = perf_counter()
            saida = subprocess.check_output([sys.executable, str(APP), "-"], input=dados, timeout=5)
            tempos.append((perf_counter() - inicio) * 1000)
            assert json.loads(saida)["quantidade"] == tamanho
        print(f"{tamanho} alternativas; {len(dados)} bytes; mediana {median(tempos):.2f} ms")


if __name__ == "__main__":
    medir()
