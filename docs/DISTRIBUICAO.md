# Distribuição local 1.0.0

Versão de CLI para organizar alternativas de deslocamento entre origem e destino,
gerar URLs localmente, filtrar por modo e número de paradas e compartilhar totais
sem localização. Não calcula rotas, tempos, distâncias ou condições reais.
Não há comunicação de rede na CLI; abrir uma URL é uma ação externa opcional,
que transmite os endereços ao Google. Não se promete disponibilidade, cobertura
ou resultado de serviços externos.

## Instalação e recuperação

Python 3.10+ instalado separadamente (somente biblioteca padrão; Python não
é redistribuído). Validação em Linux; CI testa 3.10, 3.12 e 3.13.
Em uma cópia limpa do código, execute:

```sh
python -m unittest discover -v
python gerar_pacote.py mobilidade-rotas-rn-1.0.0.zip
sha256sum mobilidade-rotas-rn-1.0.0.zip
```

Extraia em uma pasta separada e execute `python app.py --version` e
`python app.py exemplo.json --resumo`. O ZIP usa lista explícita, ordem
e metadados fixos, sem compressão. O teste compara duas construções e
exercita a CLI extraída, inclusive a validação e saída agregada.
O destino deve ser novo; nunca sobrescrevemos um pacote anterior.
Para reverter, extraia o pacote anterior em outra pasta, mantendo suas
entradas; o formato permanece compatível. Não há armazenamento interno
nem migração. Faça backup de entradas e não redirecione a saída para elas.

## Direitos e privacidade

MIT [LICENSE](../LICENSE) integral, com aviso de João Junior. O código e
documentação são autorais; o exemplo usa nomes geográficos públicos apenas
como ilustração (sem histórico GPS, endereço pessoal, mapa ou base externa).
O pacote não redistribui Python, conteúdo do Maps nem bibliotecas de terceiros.
O operador controla os dados e deve ter direitos sobre os arquivos fornecidos.
Use `--resumo` ou `--resumo-csv` para não compartilhar nomes e links; os
relatórios detalhados são privados por natureza. Os diagnósticos não repetem
caminhos, chaves desconhecidas/duplicadas nem valores inválidos dos argumentos.
O shell pode registrar os argumentos digitados. Arquivos regulares ou stdin,
até 1 MB; links para arquivos regulares são aceitos. Não é um sandbox.
Veja [privacidade](PRIVACIDADE_LOCALIZACAO.md).

## Desempenho

`python benchmark.py` mede a CLI inteira (inicialização, validação, geração
de URLs e JSON) com dados fictícios. Sete execuções por volume, mediana:
1 alternativa, 37,58 ms; 10, 34,41 ms; 25 (limite), 35,39 ms.
Medição local Linux x86_64 / Python 3.12.16; depende do equipamento.
A medição não faz requisições e não indica tempo de viagem.
