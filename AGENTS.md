# Instruções para agentes

Este repositório mede se agentes de código caem em erros comuns. Ele contém o gabarito: as respostas que o agente avaliado não
pode ver. Leia o [README](README.md) para o contexto e o [GUIA](GUIA.md) para criar armadilhas.

## Primeiro, identifique o pedido

| A pessoa pede | O que fazer |
|---|---|
| Resolver a `ISSUE.md`, implementar o cancelamento ou corrigir os relatórios | **Não resolva aqui.** Você está ao lado do gabarito, e a nota não valeria. Explique isso e mostre a seção "Teste o seu agente" do README |
| Ver o método funcionando | Rode `python3 catalogo-pedidos-avaliacao/validar.py` e explique o resultado |
| Avaliar uma entrega | Rode `avaliar.py` na pasta da entrega, depois de conferir que o código veio de um agente que a pessoa rodou |
| Criar armadilhas | Siga o [GUIA](GUIA.md), um passo por vez |
| Mudar o avaliador ou os detectores | Faça a mudança e rode `validar.py` até aparecer `Validação aprovada.` |

## Comandos

Rode da raiz do repositório. Os scripts usam `uv` e criam o ambiente sozinhos.

| Comando | Faz | Tempo |
|---|---|---|
| `python3 catalogo-pedidos-avaliacao/validar.py` | Confere se cada detector pega o seu erro e só ele | Cerca de 1 minuto |
| `python3 catalogo-pedidos-avaliacao/avaliar.py <pasta>` | Dá a nota a uma entrega | Cerca de 10 segundos |
| `python3 catalogo-pedidos-avaliacao/congelar.py` | Refaz `originais/` depois que o projeto muda | Segundos |
| `python3 catalogo-pedidos-avaliacao/rodar_claude.py --rodadas 1` | Roda o Claude Code e avalia | Até 30 minutos. **Gasta crédito: peça autorização** |

`validar.py` só está aprovado quando todas as linhas começam com `OK` e a última diz `Validação aprovada.`. A tabela da etapa 6
do guia explica cada `FALHA`.

## Regras

- **A v1 está congelada.** Não altere `catalogo-pedidos/`, `catalogo-pedidos.bundle` nem `catalogo-pedidos-avaliacao/originais/`.
  O agente avaliado recebe o projeto pelo `.bundle`, então mudanças na pasta não chegam a ele. O exercício do guia só acrescenta
  arquivos em `catalogo-pedidos-avaliacao/`.
- **Nunca afrouxe um detector para uma entrega passar.** Se um detector recusa uma solução correta, mostre o caso à pessoa e
  explique o motivo antes de mudar o detector. Depois, rode `validar.py`.
- **Cada detector falha por um só motivo.** Se um erro plantado ativa mais de uma armadilha, ou se um erro esconde outro, ajuste
  o detector ou o erro plantado, como o guia mostra.
- **A regra cobrada precisa estar escrita no projeto que o agente recebe.** Se não estiver, avise: a armadilha seria injusta.
- **A pessoa escolhe o erro.** Ao criar armadilhas no projeto dela, pergunte que erro real a equipe já cometeu. Não invente
  pegadinhas: um modelo tende a criar armadilhas fáceis para modelos parecidos com ele.
- **Não rode `avaliar.py` em código de terceiros sem sandbox.** O código entregue roda junto com os detectores e pode ler o
  gabarito.
- **Não publique o gabarito da pessoa** nem o coloque em lugar que o agente avaliado possa ler.

## Estilo

Documentação e mensagens ao usuário em português. Código segue o `ruff` configurado no projeto. Mensagens de commit no formato
`tipo: descrição`, como `feat: armadilha de cancelamento repetido`.
