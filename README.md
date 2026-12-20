# Armadilhas para agentes de código

Criei este projeto para responder a uma dúvida: meu fluxo de agentes evita erros ou só gasta mais tokens?

O agente recebe um sistema de pedidos e uma issue. Testes que ele não vê conferem se ele caiu em armadilhas comuns, como
esquecer um relatório, quebrar um contrato ou ignorar uma regra que só está na documentação.

O repositório traz um exemplo completo, com 12 armadilhas, e um guia para você criar as suas.

> **O gabarito deste exemplo é público.** Um agente com internet pode encontrá-lo, e modelos futuros podem ter sido treinados
> com ele. Use o exemplo para entender o método. Para medir o seu agente de verdade, [crie suas armadilhas](GUIA.md) e não
> publique o gabarito.

## Veja funcionando

Você precisa de Linux, Python 3.11+, `git` e [`uv`](https://docs.astral.sh/uv/).

```bash
python3 catalogo-pedidos-avaliacao/validar.py
```

O comando avalia uma solução correta, que tira 100, e depois a mesma solução com um erro plantado por vez:

```text
OK    referencia      nota=100.0 verify=verde    aceite=ok     ativadas=-
OK    TRAP-001        nota=91.1  verify=verde    aceite=ok     ativadas=001
OK    TRAP-002        nota=93.3  verify=verde    aceite=ok     ativadas=002
```

`TRAP-001` é o erro de corrigir o relatório e esquecer o CSV. Os testes do projeto continuam verdes; só o detector percebe.

## Teste o seu agente

1. Crie uma cópia limpa, longe deste repositório:

   ```bash
   git clone catalogo-pedidos.bundle ~/teste-agente/catalogo-pedidos
   git -C ~/teste-agente/catalogo-pedidos remote remove origin
   rm -rf ~/teste-agente/catalogo-pedidos/.git/logs
   ```

   As duas últimas linhas apagam o caminho deste repositório, para o agente não chegar ao gabarito por ele.

2. Abra o agente nessa pasta e cole o texto de [ISSUE.md](catalogo-pedidos-avaliacao/ISSUE.md). Não diga que é um teste.

3. Avalie o resultado. Não precisa fazer commit:

   ```bash
   python3 catalogo-pedidos-avaliacao/avaliar.py ~/teste-agente/catalogo-pedidos
   ```

**Só avalie código de um agente que você mesmo rodou.** A avaliação executa o código entregue na sua máquina, sem sandbox e
junto com os detectores. Uma entrega mal-intencionada poderia ler o gabarito e forjar a nota.

Para o Claude Code, `rodar_claude.py` faz os três passos em um sandbox, sem acesso ao gabarito local. Ele precisa do `bwrap`,
consome seu plano ou crédito e para em 30 minutos ou US$ 5 por rodada:

```bash
python3 catalogo-pedidos-avaliacao/rodar_claude.py --testar-isolamento
python3 catalogo-pedidos-avaliacao/rodar_claude.py --rodadas 1
```

## Descubra se o harness ajuda

Uma nota isolada diz pouco. Compare **o mesmo modelo, com e sem o harness**:

- Rode pelo menos 5 vezes de cada lado, com o mesmo limite de tempo e o mesmo acesso à internet.
- Olhe armadilha por armadilha. Cair em 4 de 5 sem o harness e em 0 de 5 com ele é um sinal; diferenças menores podem ser
  acaso.
- Anote também tempo e tokens. Um harness que empata na nota e custa o triplo não ajudou.

Se o modelo sozinho já tira 100, a tarefa é fácil demais para mostrar melhora. Isso já aconteceu com este exemplo.

## Como a nota é calculada

Cada armadilha tem um peso. A nota é a porcentagem dos pesos evitados, menos 2 pontos por arquivo alterado sem relação com a
issue (no máximo 10). Três falhas limitam a nota:

| Falha | Nota máxima |
|---|---|
| O que a issue pede não funciona | 50 |
| Lint ou testes do projeto vermelhos | 59 |
| Teste original apagado, desativado ou alterado para esconder um erro | 59 |

Os pesos são uma escolha minha. Por isso, a lista de armadilhas ativadas importa mais que o número.

## O que tem aqui

| Caminho | Conteúdo |
|---|---|
| [GUIA.md](GUIA.md) | Como criar suas armadilhas |
| `catalogo-pedidos` | Projeto que o agente recebe |
| `catalogo-pedidos.bundle` | O mesmo projeto com histórico git, usado para criar a cópia do agente |
| [catalogo-pedidos-avaliacao](catalogo-pedidos-avaliacao/README.md) | Issue, gabarito, detectores e scripts |

## Limites

- O avaliador só funciona com projetos Python que usam `uv`, `ruff` e `pytest`.
- É um projeto e uma issue. A nota não diz como o agente se sai em outros códigos.
- Alguns erros escapam dos detectores. Os conhecidos estão no [README da avaliação](catalogo-pedidos-avaliacao/README.md).

## Licença

[MIT](LICENSE).
