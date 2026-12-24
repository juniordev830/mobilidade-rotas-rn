"""Constrói pacote de fontes, sem dados privados nem runtimes."""
import argparse
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo

from app import VERSION

ROOT = Path(__file__).resolve().parent
FILES = (
    ".github/workflows/security.yml", ".github/workflows/tests.yml",
    "LICENSE", "README.md", "app.py", "relatorio_csv.py", "exemplo.json",
    "docs/ENGENHARIA_REVERSA.md", "docs/PRIVACIDADE_LOCALIZACAO.md",
    "docs/specs/001-resumo-compartilhavel.md", "docs/DISTRIBUICAO.md",
    "gerar_pacote.py", "benchmark.py", "test_pacote.py",
    "test_address_bounds.py", "test_app.py", "test_campos_estritos.py",
    "test_filtro_modo.py", "test_filtro_paradas.py", "test_library_route_types.py",
    "test_modo_padrao.py", "test_nova_funcao.py", "test_regressoes.py",
    "test_resumo_privado.py", "test_saida_csv.py", "test_stdin.py",
    "test_stop_list_limit.py", "test_unicode_cli.py", "test_validar.py",
    "test_waypoints_safety.py", "test_privacidade_cli.py",
)


def gerar(destino):
    fontes = []
    for nome in sorted(FILES):
        caminho = ROOT / nome
        if not caminho.is_file() or caminho.resolve() != caminho:
            raise ValueError("Fonte do pacote ausente ou não regular.")
        fontes.append((nome, caminho.read_bytes()))
    with Path(destino).open("xb") as arquivo:
        with ZipFile(arquivo, "w", compression=ZIP_STORED) as pacote:
            for nome, dados in fontes:
                info = ZipInfo(f"mobilidade-rotas-rn-{VERSION}/{nome}", (1980, 1, 1, 0, 0, 0))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                pacote.writestr(info, dados)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("saida", type=Path, help="Novo arquivo ZIP")
    args = parser.parse_args()
    try:
        gerar(args.saida)
    except FileExistsError:
        parser.exit(2, "O ZIP já existe; escolha outro nome.\n")
    except (OSError, ValueError):
        parser.exit(2, "Não foi possível criar o ZIP; confira as fontes e o destino.\n")
