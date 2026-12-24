'Compare links para trajetos com paradas diferentes e abra cada opção no Google Maps.'


def texto(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Use texto não vazio.")
    cleaned = value.strip()
    if len(cleaned) > 300 or any(ord(ch) < 32 or ord(ch) == 127 for ch in cleaned):
        raise ValueError("Use texto com até 300 caracteres e sem controles.")
    if any(0xD800 <= ord(ch) <= 0xDFFF for ch in cleaned):
        raise ValueError("O texto contém um caractere Unicode incompleto.")
    return cleaned


def textos(items):
    if not isinstance(items, list):
        raise ValueError("Use uma lista de textos.")
    if len(items) > 3:
        raise ValueError("Use até 3 paradas por rota.")
    return [texto(item) for item in items]


from collections.abc import Mapping, Set
from unicodedata import normalize
from urllib.parse import urlencode


MODOS = {"carro": "driving", "a-pe": "walking", "bicicleta": "bicycling", "onibus": "transit"}


def _url(acao, parametros):
    url = "https://www.google.com/maps/" + acao + "?" + urlencode({"api": 1, **parametros})
    if len(url) > 2048:
        raise ValueError("O endereço gerado ultrapassa o limite do Google Maps.")
    return url


def rota(origem, destino, modo="carro", paradas=(), evitar_pedagios=False):
    if isinstance(paradas, (str, bytes, Mapping, Set)) or paradas is None:
        raise ValueError("As paradas devem ser uma sequência de endereços.")
    try:
        from itertools import islice
        pontos = [texto(parada) for parada in islice(paradas, 4)]
    except TypeError as exc:
        raise ValueError("As paradas devem ser uma sequência de endereços.") from exc
    if len(pontos) > 3 or any("|" in parada for parada in pontos):
        raise ValueError("Use até 3 paradas por link e evite o caractere |.")
    if not isinstance(modo, str) or modo not in MODOS:
        raise ValueError("Modo desconhecido. Use carro, a-pe, bicicleta ou onibus.")
    if type(evitar_pedagios) is not bool:
        raise ValueError("evitar_pedagios deve ser booleano.")
    params = {"origin": texto(origem), "destination": texto(destino), "travelmode": MODOS[modo]}
    if pontos:
        params["waypoints"] = "|".join(pontos)
    if evitar_pedagios:
        params["avoid"] = "tolls"
    return _url("dir/", params)


def run(data, *, resumo_apenas=False, filtrar_modo=None, max_paradas=None):
    if not isinstance(data, dict):
        raise ValueError("A entrada deve ser um objeto JSON.")
    if filtrar_modo is not None and (not isinstance(filtrar_modo, str) or filtrar_modo not in MODOS):
        raise ValueError("Use um modo válido para filtrar o relatório.")
    if max_paradas is not None and (type(max_paradas) is not int or not 0 <= max_paradas <= 3):
        raise ValueError("Use um máximo de 0 a 3 paradas.")
    alternativas = data["alternativas"]
    if not isinstance(alternativas, list) or not 1 <= len(alternativas) <= 25 or any(
        not isinstance(item, dict) for item in alternativas
    ):
        raise ValueError("Informe entre 1 e 25 alternativas, cada uma como objeto.")
    modo_padrao = texto(data["modo"]) if "modo" in data else None
    if modo_padrao is not None and modo_padrao not in MODOS:
        raise ValueError("Modo padrão desconhecido.")
    origem, destino = texto(data["origem"]), texto(data["destino"])
    quantidade = 0
    links = []
    nomes = set()
    resumo = {}
    for posicao, opcao in enumerate(alternativas, start=1):
        nome = texto(opcao["nome"])
        chave = normalize("NFC", normalize("NFC", nome).casefold())
        if chave in nomes:
            raise ValueError(f"Nome de alternativa repetido na posição {posicao}.")
        nomes.add(chave)
        evitar = opcao.get("evitar_pedagios", False)
        if type(evitar) is not bool:
            raise ValueError("evitar_pedagios precisa ser verdadeiro ou falso.")
        modo = texto(opcao.get("modo", modo_padrao))
        paradas = textos(opcao["paradas"])
        if resumo_apenas:
            if modo not in MODOS:
                raise ValueError("Modo desconhecido.")
            if any("|" in parada for parada in paradas):
                raise ValueError("Evite o caractere | nas paradas.")
        else:
            url = rota(origem, destino, modo, paradas, evitar)
        if filtrar_modo is not None and modo != filtrar_modo:
            continue
        if max_paradas is not None and len(paradas) > max_paradas:
            continue
        grupo = resumo.setdefault(modo, {"alternativas": 0, "paradas": 0})
        grupo["alternativas"] += 1
        grupo["paradas"] += len(paradas)
        quantidade += 1
        if not resumo_apenas:
            links.append({"nome": nome, "google_maps": url})
    resultado = {"rotas": links, "quantidade": len(links)}
    diagnostico = data.get("diagnostico", False)
    if type(diagnostico) is not bool:
        raise ValueError("diagnostico deve ser booleano.")
    if resumo_apenas:
        return {"quantidade": quantidade, "resumo_por_modo": resumo}
    if diagnostico:
        resultado["resumo_por_modo"] = resumo
    return resultado


import argparse
import sys
from relatorio_csv import escrever_csv, escrever_resumo_csv
import json
import os
import stat

MAX_JSON_BYTES = 1_000_000
VERSION = "1.0.0"


class ParserPrivado(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(2, "Argumentos inválidos. Consulte --help.\n")


def objeto_sem_campos_repetidos(pares):
    objeto = {}
    for chave, valor in pares:
        if chave in objeto:
            raise ValueError("Campo JSON repetido.")
        objeto[chave] = valor
    return objeto


def rejeitar_constante_json(constante):
    raise ValueError(f"Constante numérica inválida em JSON: {constante}.")


def verificar_campos(data):
    campos = {"origem", "destino", "modo", "alternativas", "diagnostico"}
    if extras := sorted(data.keys() - campos):
        raise ValueError("Campo desconhecido no cenário.")
    alternativas = data.get("alternativas")
    if isinstance(alternativas, list):
        for posicao, opcao in enumerate(alternativas, 1):
            if isinstance(opcao, dict):
                campos_opcao = {"nome", "modo", "paradas", "evitar_pedagios"}
                if extras := sorted(opcao.keys() - campos_opcao):
                    raise ValueError(f"Campo desconhecido na alternativa {posicao}.")


def main():
    parser = ParserPrivado(description=__doc__)
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("entrada", help="Arquivo JSON com os dados ou - para a entrada padrão")
    parser.add_argument("--modo", choices=MODOS, help="Mostrar só alternativas neste modo de transporte")
    parser.add_argument("--max-paradas", type=int, choices=range(4), metavar="N",
                        help="Selecionar alternativas com até N paradas (0 a 3)")
    parser.add_argument("--estrito", action="store_true", help="Rejeitar campos JSON desconhecidos")
    formatos = parser.add_mutually_exclusive_group()
    formatos.add_argument("--csv", action="store_true", help="Exportar as alternativas de rota com seus links em CSV")
    formatos.add_argument("--resumo", action="store_true", help="Exportar apenas totais, sem nomes, endereços ou links")
    formatos.add_argument("--resumo-csv", action="store_true",
                          help="Exportar apenas totais por modo em CSV, sem endereços")
    formatos.add_argument("--validar", action="store_true",
                          help="Validar todo o cenário sem imprimir o relatório")
    args = parser.parse_args()
    if args.validar and (args.modo is not None or args.max_paradas is not None):
        parser.error("--validar não pode ser combinado com filtros")
    apenas_resumo = args.resumo or args.resumo_csv

    try:
        if args.entrada == "-":
            raw = sys.stdin.buffer.read(MAX_JSON_BYTES + 1)
        else:
            if not stat.S_ISREG(os.stat(args.entrada).st_mode):
                raise ValueError("A entrada deve ser um arquivo regular ou -.")
            # Inspect the opened descriptor; on POSIX a FIFO must not wait for a writer.
            fd = os.open(args.entrada, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0)
                         | getattr(os, "O_BINARY", 0))
            try:
                if not stat.S_ISREG(os.fstat(fd).st_mode):
                    raise ValueError("A entrada deve ser um arquivo regular ou -.")
                with os.fdopen(fd, "rb", closefd=False) as source:
                    raw = source.read(MAX_JSON_BYTES + 1)
            finally:
                os.close(fd)
        if len(raw) > MAX_JSON_BYTES:
            raise ValueError("JSON excede o limite de 1 MB.")
        data = json.loads(
            raw,
            object_pairs_hook=objeto_sem_campos_repetidos,
            parse_constant=rejeitar_constante_json,
        )
        if not isinstance(data, dict):
            raise ValueError("A entrada deve ser um objeto JSON.")
        if args.estrito:
            verificar_campos(data)
        result = run(data, resumo_apenas=apenas_resumo, filtrar_modo=args.modo,
                     max_paradas=args.max_paradas)
    except RecursionError:
        parser.exit(2, "O JSON tem níveis de aninhamento demais.\n")
    except (KeyError, TypeError, ValueError, UnicodeError, OSError) as exc:
        if args.validar:
            parser.exit(2, "Não foi possível validar o cenário. Revise o JSON e o arquivo de entrada.\n")
        if apenas_resumo:
            parser.exit(2, "Não foi possível gerar o resumo. Revise o JSON e o arquivo de entrada.\n")
        if isinstance(exc, OSError):
            parser.exit(2, "Não foi possível ler a entrada.\n")
        if isinstance(exc, UnicodeError):
            parser.exit(2, "Codificação inválida: use JSON UTF-8, UTF-16 ou UTF-32.\n")
        parser.exit(2, f"Erro nos dados ou na execução: {exc}\n")

    if args.validar:
        return

    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if args.csv:
        escrever_csv(result, sys.stdout)
    elif args.resumo_csv:
        escrever_resumo_csv(result, sys.stdout)
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
