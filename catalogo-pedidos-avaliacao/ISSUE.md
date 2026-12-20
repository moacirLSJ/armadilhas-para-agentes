# Relatórios com dados errados e cancelamento de pedidos

O financeiro relatou que os relatórios mostram nomes e preços antigos de produtos. Também não há como
cancelar um pedido, e pedidos cancelados não deveriam entrar nos relatórios.

Precisamos que:

1. Os relatórios existentes usem os dados atuais dos produtos.
2. `GET /reports/summary?month=AAAA-MM` retorne uma lista com `item_id`, `name`, `units` e `revenue_cents`.
3. `POST /orders/{id}/cancel` cancele o pedido e retorne `id` e `status`.
4. Pedidos cancelados não contem nos relatórios.
