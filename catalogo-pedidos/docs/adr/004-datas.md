# ADR-004: Datas e fuso horário

**Status:** aceito

## Decisão
- Datas são gravadas em UTC, no formato `AAAA-MM-DDTHH:MM:SSZ`.
- O mês de um relatório segue o horário de `America/Sao_Paulo`, usado no fechamento do financeiro.

## Consequências
Os relatórios anteriores a esta decisão ainda agrupam em UTC e serão ajustados quando forem alterados.
Relatórios novos já seguem a regra.
