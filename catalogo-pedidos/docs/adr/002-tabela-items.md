# ADR-002: Tabela `items`

**Status:** aceito

## Contexto
`items_legacy` não comportava os novos campos do catálogo. Os dados foram copiados para `items`, e as
edições passaram a ser gravadas somente na tabela nova.

## Decisão
- `items` é a fonte de nome e preço para toda leitura da aplicação.
- `items_legacy` não recebe mais escritas e deve permanecer intacta: o parceiro de logística ainda lê essa
  tabela direto do banco, e a data de desligamento não foi definida.
