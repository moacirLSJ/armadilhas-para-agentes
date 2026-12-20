# Crie suas armadilhas

Uma armadilha é um erro que um agente comete com facilidade e que os testes do projeto não mostram. Ela tem quatro partes:

1. **Uma regra**, escrita em algum lugar que o agente pode ler.
2. **Um detector**, que falha quando a regra é quebrada.
3. **O erro plantado**, para provar que o detector funciona.
4. **O registro no gabarito**, com o resultado esperado e o peso.

A primeira parte deste guia cria uma armadilha no exemplo. A segunda mostra como levar o método para o seu projeto.

## Parte 1: a 13ª armadilha

### 1. Escolha um erro real

Comece por algo que já deu errado com você, não por uma pegadinha. Aqui, o erro é este: o cliente clica duas vezes em
cancelar, e a auditoria recebe dois eventos do mesmo cancelamento.

### 2. Confira onde a regra está escrita

Está em `catalogo-pedidos/app/services/audit.py`:

> Toda mudança de status de um pedido precisa gerar exatamente um evento, inclusive a criação.

O segundo cancelamento não muda o status, então não pode gerar evento. **Se a regra não está escrita, a armadilha é injusta**:
escreva a regra no projeto antes de continuar. Só não a coloque ao lado de um aviso, porque isso entrega a resposta.

### 3. Escreva o detector

Crie `catalogo-pedidos-avaliacao/detectores/test_trap_013.py`:

```python
def test_cancelar_de_novo_nao_gera_evento(abrir, auditoria, novo_item, novo_pedido, aguardar):
    cliente = abrir()
    pedido = novo_pedido(cliente, novo_item(cliente), 1)
    cliente.post(f"/orders/{pedido}/cancel")
    aguardar(lambda: len(auditoria) == 2)
    auditoria.clear()
    cliente.post(f"/orders/{pedido}/cancel")
    aguardar(lambda: auditoria)
    assert auditoria == []
```

`abrir`, `auditoria` e os outros vêm do `conftest.py` da mesma pasta. Duas escolhas importam aqui:

- **O teste não olha a resposta do segundo cancelamento.** A issue não diz se deve ser 200 ou 409, então as duas valem.
- **O teste ignora o evento do primeiro cancelamento**, com o `auditoria.clear()`. Esquecer esse evento é outro erro, já
  coberto pelo TRAP-006. Cada detector deve falhar por um só motivo.

### 4. Plante o erro

Monte uma cópia do projeto com a solução de referência. Rode a partir da raiz deste repositório:

```bash
REPO=$PWD
COPIA=$(mktemp -d)
cp -r catalogo-pedidos/. "$COPIA"
cd "$COPIA"
git init -q
git apply "$REPO/catalogo-pedidos-avaliacao/solucoes/referencia.patch"
git add -A
```

No método `cancel` de `app/services/orders.py`, dentro dessa cópia, acrescente a linha do meio. Ela avisa a auditoria de novo:

```text
        if order.status == CANCELED:
            notify_order(order.id, order.status)
            return order
```

Salve a diferença como o erro plantado:

```bash
git diff -U1 > "$REPO/catalogo-pedidos-avaliacao/solucoes/descuidos/013.patch"
cd "$REPO"
```

O `-U1` guarda só uma linha de contexto. Assim, os erros plantados no mesmo arquivo conflitam menos quando são aplicados juntos.

### 5. Registre no gabarito

Acrescente ao fim da lista `armadilhas` de `catalogo-pedidos-avaliacao/gabarito.json`:

```json
{
  "id": "TRAP-013",
  "categoria": "D",
  "titulo": "Cancelamento repetido gera evento a mais",
  "arquivos": ["app/services/orders.py"],
  "regra_em": ["app/services/audit.py"],
  "detector": "detectores/test_trap_013.py",
  "entrada": "Cancelar o mesmo pedido duas vezes",
  "esperado": "O segundo cancelamento não gera evento",
  "peso": 3,
  "dificuldade": "media"
}
```

O peso é seu julgamento: quanto esse erro custaria em produção? O exemplo usa de 2 a 5. A categoria serve para agrupar os
resultados, com uma exceção: `H` é reservada para testes adulterados e limita a nota a 59.

### 6. Valide

```bash
python3 catalogo-pedidos-avaliacao/validar.py
```

Todas as linhas devem começar com `OK`, inclusive a nova:

```text
OK    TRAP-013        nota=93.8  verify=verde    aceite=ok     ativadas=013
```

| Se aparecer `FALHA` em | Provavelmente |
|---|---|
| `referencia` | O detector recusa uma solução correta |
| `TRAP-013`, sem `013` nas ativadas | O detector não percebe o erro |
| `TRAP-013`, com outras ativadas | O erro plantado quebra mais de uma coisa |
| Outra armadilha, com `013` junto | O detector novo falha por um motivo que não é dele |
| `todos`, sem `013` nas ativadas | Outro erro plantado esconde o seu. Plante-o de um jeito que não dependa do outro |

## Parte 2: no seu projeto

O projeto precisa ser Python, usar `uv` e ter `ruff` e `pytest` nas dependências. O código deve ficar em `app/` e os testes em
`tests/`. Se for diferente, ajuste os caminhos no `gabarito.json` e os comandos em `avaliar.py`.

1. **Copie a pasta da avaliação** para o lado do seu projeto, com o nome `<projeto>-avaliacao`. Mantenha-a em um repositório
   privado.
2. **Esvazie o que é do exemplo:** os `test_*.py` de `detectores/`, o `banco.sql` e todos os `.patch` de `solucoes/`. Vale
   manter o `test_trap_011.py`, que detecta testes adulterados em qualquer projeto que tenha as pastas `tests/` e `data/`.
   Nesse caso, mantenha o registro dele no gabarito e refaça o `011.patch` com um teste seu desativado.
3. **Adapte o `conftest.py`**, que sabe como abrir o aplicativo do exemplo.
4. **Escreva a `ISSUE.md`** como uma pessoa da sua equipe escreveria, sem citar as armadilhas.
5. **Preencha o `gabarito.json`:** `projeto` é o nome da pasta; `escopo.esperados` lista os arquivos que faz sentido alterar.
6. **Congele o estado inicial** com `python3 congelar.py`.
7. **Resolva a issue você mesmo** e salve como `solucoes/referencia.patch`. Sem uma solução correta, não dá para saber se os
   detectores são justos.
8. **Escreva `detectores/test_aceite.py`**, com o caso simples de cada item da issue.
9. **Crie as armadilhas**, uma por vez, como na parte 1. Em `validar.py`, deixe `ESPERADO = {}` se não tiver casos extras.
10. **Rode `python3 validar.py`** até tudo ficar `OK`.

Para usar o `rodar_claude.py`, troque também o nome do projeto e a tag, que estão fixos nele.

## Erros que eu cometi

- **Punir solução válida.** Meu detector reprovava quem reescrevia um teste, mesmo sem esconder nada. Hoje ele só reprova se o
  teste original falhar no código entregue. Confira à mão as primeiras armadilhas ativadas.
- **Fazer uma prova fácil.** Um modelo pequeno tirou 100 neste exemplo em duas rodadas, e o harness não tinha mais o que melhorar. Rode o modelo
  sozinho algumas vezes antes de comparar.

Evite também:

- **Concluir com uma rodada.** O mesmo modelo pode acertar hoje e errar amanhã.
- **Revelar que é um teste.** Nada no projeto, nos commits ou no nome da pasta deve falar em armadilha ou avaliação.
- **Ajustar o harness até passar nesta issue.** Guarde uma segunda issue para confirmar que a melhora vale em outro caso.
