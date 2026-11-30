# WorkflowCheck: resultados dos testes e modelos

## Tabela 1: acertos por categoria

| Categoria | Casos | Acertos | Acerto (%) |
|---|---:|---:|---:|
| Sequências válidas | 8 | 8 | 100,0 |
| Atividades fora de ordem | 8 | 8 | 100,0 |
| Transições indisponíveis | 5 | 5 | 100,0 |
| Sequências incompletas | 6 | 6 | 100,0 |
| Atividades desconhecidas | 3 | 3 | 100,0 |
| **Total** | **30** | **30** | **100,0** |

Acerto (%) = acertos ÷ casos × 100

### Critério do resultado esperado

O resultado esperado de cada caso foi definido à mão, a partir das regras do modelo. Um caso conta como acerto somente quando o status **e** a posição da divergência obtidos são iguais aos esperados.

| Categoria | Status esperado | Critério |
|---|---|---|
| Sequências válidas | ACEITA | Todas as atividades têm transição e a sequência termina em estado final |
| Atividades fora de ordem | TRANSICAO_INVALIDA | A atividade não é permitida no estado atual, mas ainda poderia ocorrer mais adiante (foi antecipada) |
| Transições indisponíveis | TRANSICAO_INVALIDA | A atividade não pode mais ocorrer a partir do estado atual (repetição, fluxo encerrado ou caminho descartado) |
| Sequências incompletas | INCOMPLETA | Todas as atividades são aceitas, mas a sequência termina em estado não final |
| Atividades desconhecidas | DESCONHECIDA | A atividade não pertence ao alfabeto do modelo |

O sistema devolve o mesmo status (TRANSICAO_INVALIDA) para "fora de ordem" e "indisponível". A separação entre as duas é uma classificação dos casos feita para esta tabela, pelo critério acima.

A posição é contada a partir de 0. Em sequências incompletas, ela é o número de atividades lidas.

## Tabela 2: tamanho e estrutura dos modelos

| Modelo | Estados | Transições | Atividades | Estados finais | Estrutura |
|---|---:|---:|---:|---:|---|
| Pagamento | 5 | 4 | 4 | 1 | Sequencial (sem ramificações) |
| Análise de documentos | 6 | 7 | 6 | 1 | Com ramificações e um ciclo |
| Recrutamento | 7 | 8 | 7 | 2 | Com ramificações, sem ciclo |

- **Pagamento** é o único modelo sequencial.
- **Análise de documentos** ramifica em q2 (aprovar ou reprovar) e em q4 (corrigir ou arquivar). O ciclo q1 → q2 → q4 → q1 permite corrigir e reanalisar.
- **Recrutamento** ramifica em q2, q3 e q4. Os estados finais são q5 (contratado) e q6 (encerrado).

## Figuras dos autômatos

Seta sem origem indica o estado inicial; círculo duplo indica estado final.

### Autômato de pagamento

![Autômato de pagamento](../figuras/automato_pagamento.png)

### Autômato de análise de documentos

![Autômato de análise de documentos](../figuras/automato_documentos.png)

### Autômato de recrutamento

![Autômato de recrutamento](../figuras/automato_recrutamento.png)

## Apêndice: os 30 casos

| Nº | Modelo | Sequência | Categoria | Resultado esperado | Posição | Acertou |
|---:|---|---|---|---|---:|---|
| 1 | Pagamento | solicitacao → analise → aprovacao → pagamento | Sequências válidas | ACEITA | – | sim |
| 2 | Pagamento | solicitacao → pagamento | Atividades fora de ordem | TRANSICAO_INVALIDA | 1 | sim |
| 3 | Pagamento | (vazia) | Sequências incompletas | INCOMPLETA | 0 | sim |
| 4 | Pagamento | solicitacao → analise | Sequências incompletas | INCOMPLETA | 2 | sim |
| 5 | Pagamento | solicitacao → analise → aprovacao | Sequências incompletas | INCOMPLETA | 3 | sim |
| 6 | Pagamento | analise → solicitacao | Atividades fora de ordem | TRANSICAO_INVALIDA | 0 | sim |
| 7 | Pagamento | solicitacao → solicitacao | Transições indisponíveis | TRANSICAO_INVALIDA | 1 | sim |
| 8 | Pagamento | solicitacao → analise → aprovacao → pagamento → pagamento | Transições indisponíveis | TRANSICAO_INVALIDA | 4 | sim |
| 9 | Pagamento | solicitacao → analise → estornar | Atividades desconhecidas | DESCONHECIDA | 2 | sim |
| 10 | Pagamento | solicitacao → aprovacao → analise → pagamento | Atividades fora de ordem | TRANSICAO_INVALIDA | 1 | sim |
| 11 | Análise de documentos | protocolar → analisar → aprovar → arquivar | Sequências válidas | ACEITA | – | sim |
| 12 | Análise de documentos | protocolar → analisar → reprovar → arquivar | Sequências válidas | ACEITA | – | sim |
| 13 | Análise de documentos | protocolar → analisar → reprovar → corrigir → analisar → aprovar → arquivar | Sequências válidas | ACEITA | – | sim |
| 14 | Análise de documentos | protocolar → aprovar | Atividades fora de ordem | TRANSICAO_INVALIDA | 1 | sim |
| 15 | Análise de documentos | protocolar → analisar → aprovar | Sequências incompletas | INCOMPLETA | 3 | sim |
| 16 | Análise de documentos | protocolar → analisar → aprovar → reprovar | Transições indisponíveis | TRANSICAO_INVALIDA | 3 | sim |
| 17 | Análise de documentos | protocolar → analisar → reprovar → corrigir | Sequências incompletas | INCOMPLETA | 4 | sim |
| 18 | Análise de documentos | arquivar | Atividades fora de ordem | TRANSICAO_INVALIDA | 0 | sim |
| 19 | Análise de documentos | protocolar → analisar → assinar | Atividades desconhecidas | DESCONHECIDA | 2 | sim |
| 20 | Análise de documentos | protocolar → analisar → aprovar → arquivar → arquivar | Transições indisponíveis | TRANSICAO_INVALIDA | 4 | sim |
| 21 | Recrutamento | divulgar_vaga → triar_curriculos → entrevistar → oferecer_vaga → aceitar_oferta | Sequências válidas | ACEITA | – | sim |
| 22 | Recrutamento | divulgar_vaga → triar_curriculos → entrevistar → oferecer_vaga → recusar_oferta | Sequências válidas | ACEITA | – | sim |
| 23 | Recrutamento | divulgar_vaga → triar_curriculos → reprovar_candidato | Sequências válidas | ACEITA | – | sim |
| 24 | Recrutamento | divulgar_vaga → triar_curriculos → entrevistar → reprovar_candidato | Sequências válidas | ACEITA | – | sim |
| 25 | Recrutamento | divulgar_vaga → triar_curriculos → oferecer_vaga | Atividades fora de ordem | TRANSICAO_INVALIDA | 2 | sim |
| 26 | Recrutamento | divulgar_vaga → triar_curriculos → entrevistar | Sequências incompletas | INCOMPLETA | 3 | sim |
| 27 | Recrutamento | divulgar_vaga → entrevistar | Atividades fora de ordem | TRANSICAO_INVALIDA | 1 | sim |
| 28 | Recrutamento | divulgar_vaga → triar_curriculos → entrevistar → oferecer_vaga → aceitar_oferta → entrevistar | Transições indisponíveis | TRANSICAO_INVALIDA | 5 | sim |
| 29 | Recrutamento | divulgar_vaga → triar_curriculos → entrevistar → contratar | Atividades desconhecidas | DESCONHECIDA | 3 | sim |
| 30 | Recrutamento | triar_curriculos → divulgar_vaga | Atividades fora de ordem | TRANSICAO_INVALIDA | 0 | sim |
