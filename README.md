# Rotas alternativas na Grande Natal

**Navegação** · [Distribuição 1.0.0](docs/DISTRIBUICAO.md) · [Rodar](#rodar) · [Uso](#uso) · [Google Maps](#google-maps) · [Código e estudo](docs/ENGENHARIA_REVERSA.md)

Compare links para trajetos com paradas diferentes e abra cada opção no Google Maps.

## Mapa da arquitetura

<!-- mapa-arquitetura: referencia-2026-12-17 -->

[`app.py`](app.py) compara alternativas e monta URLs localmente. Abrir as URLs no Maps é opcional; a ferramenta não calcula tempos ou distâncias. Os resumos não incluem nomes, endereços ou links. Nomes duplicados são diagnosticados pela posição da alternativa, sem repetir o nome.

```mermaid
flowchart TD
  subgraph MAPA["Fluxo do projeto"]
    Input("Arquivo JSON ou stdin<br/>exemplo.json")
    CLI("Leitura e validação<br/>app.py")
    Filters("Filtros por modo e paradas<br/>run em app.py")
    Links("Links das alternativas<br/>rota em app.py")
    Totals("Totais por modo<br/>run em app.py")
    JSON("Relatório ou resumo<br/>JSON")
    CSV("Tabela detalhada ou agregada<br/>relatorio_csv.py")
    Input --> CLI --> Filters
    Filters --> Links
    Filters --> Totals
    Links --> JSON
    Links --> CSV
    Totals --> JSON
    Totals --> CSV
  end
  linkStyle default stroke:#51466e,stroke-width:2px;
  classDef card fill:#f1f3ff,stroke:#8b80ad,color:#222440
  classDef output fill:#e6f4ea,stroke:#82a993,color:#20362b
  class Input,CLI,Filters,Links,Totals,JSON card
  class CSV output
  style MAPA fill:#e4e8fb,stroke:#9b8cba,color:#232642
```

## Rodar

Python 3.10 ou mais recente, sem dependências externas. Cada execução lê um JSON local ou a entrada padrão e imprime JSON por padrão; também oferece CSV, totais e validação silenciosa. Sucesso retorna 0 e entrada inválida retorna 2.

```bash
python app.py exemplo.json
python -m unittest -v
```

## Uso

Cada alternativa pode ter até três paradas nomeadas, na ordem de passagem. Escolha o modo padrão `carro`, `a-pe`, `bicicleta` ou `onibus` em `modo`. Para comparar meios de transporte no mesmo relatório, informe `modo` em uma alternativa; as demais continuam usando o modo padrão. Um modo desconhecido é rejeitado, mesmo que todas as alternativas substituam o modo padrão. Você pode omitir o campo de nível superior se todas as alternativas indicarem seu próprio modo. O Google Maps permite usar a preferência de evitar pedágios onde aplicável.

```json
{
  "origem": "Natal, RN",
  "destino": "Parnamirim, RN",
  "modo": "carro",
  "alternativas": [
    {"nome": "Pedal", "modo": "bicicleta", "paradas": []},
    {"nome": "Carro", "paradas": []}
  ]
}
```

Para mostrar apenas um meio de transporte, use `python app.py exemplo.json --modo bicicleta`
(ou combine com `--csv`, `--resumo` ou `--resumo-csv`). O filtro usa o modo final
de cada alternativa: a escolha nela prevalece sobre o modo padrão. Os totais
consideram só as alternativas selecionadas; sem correspondências, a seleção
fica vazia e o CSV mantém o cabeçalho. Todas as alternativas ainda são validadas.

Para comparar trajetos mais simples, use
`python app.py exemplo.json --max-paradas 0` para selecionar rotas diretas.
O teto é inclusivo (0 a 3) e pode ser combinado com `--modo`, CSV ou resumo.
Sem esse filtro, todas as alternativas elegíveis continuam no relatório.

Use `--estrito` para rejeitar campos desconhecidos em todo o cenário,
inclusive em alternativas excluídas por filtros. Exemplo sem gerar links:

```bash
python app.py exemplo.json --estrito --resumo
```

O exemplo válido imprime o mesmo resumo de sempre. Se houver um erro como
`evitar_pedagio` no lugar de `evitar_pedagios`, o comando retorna código 2
sem relatório. Na saída detalhada, o diagnóstico indica o cenário ou posição da alternativa sem repetir a chave desconhecida; no resumo, a mensagem não revela nomes do arquivo. Sem `--estrito`, campos extras continuam aceitos.

Para conferir se um cenário está pronto para o relatório detalhado sem
imprimir nomes, endereços ou links, use `python app.py exemplo.json --validar`.
A verificação é local: também testa se os links cabem no limite, mas não
consulta o Google Maps. Sucesso é silencioso (código 0); entrada inválida
recebe código 2 e mensagem genérica. Funciona com `-` e com `--estrito`,
mas não com filtros nem formatos de relatório.

## Google Maps

Os links seguem a documentação de [Maps URLs](https://developers.google.com/maps/documentation/urls/get-started) e abrem o app ou site sem chave. Confira no Maps a rota oferecida, a cobertura de transporte e as condições do momento. Os nomes geográficos do exemplo servem apenas de demonstração; não são trajetos realizados nem dados pessoais.

## Estado do projeto

Versão local 1.0.0 por linha de comando, sem interface web. Licença [MIT](LICENSE). Consulte [distribuição reproduzível, benchmark e reversão](docs/DISTRIBUICAO.md). Use `python app.py --version` para conferir a versão. Usa apenas a biblioteca padrão do Python. Os testes executam os exemplos e verificam as regras do projeto.

## Exportação para planilha

Use `python app.py exemplo.json --csv > relatorio.csv` para exportar as alternativas de rota com seus links. O CSV usa ponto e vírgula, conserva a ordem do relatório e inclui o cabeçalho mesmo quando a seleção está vazia. Use um nome novo para o destino: o redirecionamento do terminal pode truncar arquivos existentes. O JSON continua sendo a saída padrão.

Também é possível encadear a ferramenta com outro comando usando `-` como entrada. Exemplo em um terminal Bash:

```bash
cat exemplo.json | python app.py -
```

As alternativas devem ter nomes distintos: maiúsculas, espaços nas bordas e
formas Unicode equivalentes do mesmo acento não distinguem nomes. A grafia
válida e a ordem informada são mantidas no relatório. Texto com caracteres
Unicode incompletos é rejeitado sem gerar relatório. O programa aceita de
1 a 25 opções por consulta.

Arquivos regulares e entrada padrão JSON são limitados a 1 MB (1.000.000 bytes). Em sistemas POSIX, FIFOs passados como caminhos são rejeitados sem aguardar um produtor; para ler de um pipeline explícito use `-`. Entradas maiores são rejeitadas antes da decodificação e da geração de URLs. Diagnósticos não repetem caminhos, chaves arbitrárias nem argumentos inválidos. Os relatórios completos ainda incluem nomes e links.


## Diagnóstico opcional

Com `diagnostico: true`, exibe quantidade de alternativas e paradas cadastradas por modo. Os links existentes são preservados; não calcula distância ou trânsito em tempo real.

## Código e roteiro de estudo

Qual é a diferença entre construir um link com paradas e calcular a duração de um trajeto? O [guia de engenharia reversa](docs/ENGENHARIA_REVERSA.md) reúne o mapa dos módulos e uma pergunta técnica baseada no projeto.

Mantido por [João Junior](https://github.com/juniordev830).

## Privacidade das rotas

Para compartilhar somente totais, rode `python app.py exemplo.json --resumo`.
Use `--resumo-csv` para exportar apenas as colunas `modo;alternativas;paradas` para uma planilha, sem endereços ou links.
Os dois resumos validam origem, destino e alternativas, mas não geram links.
Por isso, o limite de tamanho do link não impede a contagem em resumo.
O modo mostra contagens por meio de transporte, sem nomes de alternativas,
endereços ou links. Use-o no lugar de `--csv`, que inclui links completos.

Consulte [tratamento de localização](docs/PRIVACIDADE_LOCALIZACAO.md) antes de usar endereços reais ou publicar relatórios.
