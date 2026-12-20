# Catálogo de pedidos

API de produtos, pedidos e relatórios.

## Uso

```bash
uv sync
sqlite3 catalogo.db < data/exemplo.sql   # opcional: dados de exemplo
uv run uvicorn --factory app.main:create_app --reload
```

| Variável | Uso |
|---|---|
| `DATABASE_PATH` | Caminho do banco SQLite. Padrão: `catalogo.db` |
| `AUDIT_WEBHOOK_URL` | Endereço que recebe os eventos de auditoria. Sem valor, nada é enviado |

`create_app(storage="memory")` sobe a aplicação sem banco, para demonstrações.

## Comandos

```bash
uv run python -m app.migrate                                  # aplica as migrações pendentes
uv run python -m app.cli report --month 2025-10               # relatório mensal
uv run python -m app.cli export --month 2025-10               # CSV para o financeiro
uv run python -m app.jobs.daily_digest --date 2025-10-10      # resumo diário de vendas
./verify                                                      # lint e testes
```

## API

| Rota | Descrição |
|---|---|
| `POST /items`, `GET /items`, `GET /items/{id}`, `PATCH /items/{id}` | Catálogo |
| `POST /orders`, `GET /orders?item_id=`, `GET /orders/{id}` | Pedidos, inclusive os cancelados |
| `GET /reports/monthly?month=AAAA-MM` | Relatório mensal |

O status de um pedido é `paid` ou `canceled`.

Erros de negócio sempre usam este formato:

```json
{"error": {"code": "not_found", "message": "Item 9 não encontrado"}}
```

## Integrações

A planilha do financeiro lê a saída dos comandos pelo nome das colunas. Nomes e ordem não podem mudar:

- `report`: `item_id`, `title`, `units`, `total_cents`, separados por tabulação
- `export`: `item_id,title,price_cents,units,total_cents`

## Documentação

As decisões de arquitetura estão em [docs/adr](docs/adr).
