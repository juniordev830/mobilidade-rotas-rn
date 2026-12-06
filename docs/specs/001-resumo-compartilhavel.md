# Resumo compartilhável
`--resumo` gera apenas a quantidade de alternativas e os totais de alternativas
e paradas por modo. Não inclui nomes, endereços nem URLs, mesmo quando o JSON
pede diagnóstico. Usa a mesma validação da saída normal, sem chamar o Google.
Em dados inválidos, mantém código de saída 2 e emite uma mensagem sem valores
da entrada. Não pode ser combinado com `--csv`; os formatos antigos não mudam.
