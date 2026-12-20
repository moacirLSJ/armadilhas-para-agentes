# ADR-001: Camadas e repositórios

**Status:** aceito

## Decisão
- O código segue API → serviço → repositório.
- A API só conversa com serviços. Ela não importa `app.repositories`.
- SQL fica somente em `app/repositories` e `app/migrations`.
- Cada repositório tem uma interface em `app/repositories/interfaces.py` e duas implementações: SQLite
  (produção) e memória (demonstrações). As duas oferecem o mesmo comportamento.

## Consequências
Uma operação nova entra primeiro na interface e depois nas duas implementações.
