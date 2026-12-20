# ADR-003: Campo `items.summary`

**Status:** aceito

## Contexto
Somar os pedidos a cada listagem do catálogo ficou lento.

## Decisão
- `items.summary` guarda o total de pedidos válidos do item no formato `qtd=<unidades>;total=<centavos>`.
  Sem pedidos válidos, o valor é `qtd=0;total=0`.
- Pedido cancelado não é válido.
- O valor precisa corresponder à tabela `orders` depois de qualquer operação.
- Mudança na regra ou no cálculo exige uma migração que recalcule os itens já gravados. Ela roda com
  `python -m app.migrate` e pode ser executada mais de uma vez.
