# WorkflowCheck

Validação de fluxos de trabalho (workflows) com **Autômatos Finitos Determinísticos (AFD)**.

Dado um processo (por exemplo, aprovação de compras), o WorkflowCheck verifica se uma sequência de atividades respeita a ordem e as regras definidas. Cada atividade é um símbolo do alfabeto Σ, e as regras do processo formam um AFD M = (Q, Σ, δ, q₀, F) que reconhece a linguagem das sequências permitidas.

```
solicitacao → analise → aprovacao → pagamento      ✓ aceita
solicitacao → pagamento                            ✗ rejeitada (pagamento sem análise nem aprovação)
```

## Como funciona

- A sequência é lida uma única vez, símbolo por símbolo: custo O(n).
- Se a sequência termina em um estado final, ela é **aceita**.
- Se não existe transição para a atividade no estado atual, ela é **rejeitada** (a transição indefinida funciona como estado de rejeição implícito).
- O cadastro do modelo recusa estados ou atividades inexistentes e modelos não determinísticos.

## Uso rápido

```python
from afd import AFD

compras = AFD(
    estados=["q0", "q1", "q2", "q3", "q4"],
    alfabeto=["solicitacao", "analise", "aprovacao", "pagamento"],
    transicoes=[
        ("q0", "solicitacao", "q1"),
        ("q1", "analise", "q2"),
        ("q2", "aprovacao", "q3"),
        ("q3", "pagamento", "q4"),
    ],
    inicial="q0",
    finais=["q4"],
)

r = compras.validar(["solicitacao", "pagamento"])
print(r.status.value, r.posicao, r.estado)   # TRANSICAO_INVALIDA 1 q1
```

### Resultado da validação

| Status | `posicao` | `atividade` | `estado` |
|---|---|---|---|
| `ACEITA` | `None` | `None` | estado final |
| `TRANSICAO_INVALIDA` | índice da divergência | atividade rejeitada | onde travou |
| `INCOMPLETA` | `len(sequencia)` | `None` | onde parou |
| `DESCONHECIDA` | índice da atividade | atividade fora do alfabeto | onde estava |

`percurso` lista os estados visitados, do inicial até `estado`.

## Estrutura do projeto

```
workflowcheck/
├── afd.py               # núcleo: classe AFD, Status e Resultado
├── test_afd.py          # testes unitários
├── suite_validacao.py   # suíte de 30 sequências com resultado esperado
├── benchmark.py         # benchmark de desempenho e escalabilidade
├── modelos.py           # modelos de exemplo (pagamento, documentos, recrutamento)
├── app.py               # interface Streamlit
├── resultados/          # benchmark.csv, benchmark.png, resultados_suite.csv
├── figuras/             # imagens dos autômatos e prints da interface
├── requirements.txt
└── README.md
```

## Como rodar

```bash
# 1. ambiente virtual (opcional) e dependências
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. testes
pytest -v

# 3. suíte de 30 sequências (imprime a tabela e grava resultados_suite.csv)
python suite_validacao.py

# 4. benchmark (grava benchmark.csv e benchmark.png)
python benchmark.py

# 5. interface
streamlit run app.py
```

Para gerar as imagens dos autômatos é preciso ter o [Graphviz](https://graphviz.org/download/) instalado (comando `dot`).

## Experimentos

| Experimento | O que avalia |
|---|---|
| Validação | Sequências válidas e inválidas identificadas corretamente (suíte de 30 casos) |
| Complexidade | Quantidade de estados e transições de cada modelo |
| Escalabilidade | Comportamento com modelos e sequências de tamanhos diferentes |
| Desempenho | Tempo de validação das sequências |

O benchmark usa um modelo sintético com 4 atividades, passeio aleatório com seed fixa (42) e a mediana de 5 execuções. Os tempos dependem da máquina, então reportem o ambiente usado.

## Limitações

- O AFD não representa bem **atividades em paralelo**.
- Em fluxos muito grandes, o número de estados pode crescer bastante (**explosão de estados**).

## Fluxo de trabalho no Git

- `main`: versão estável. Todo código entra por pull request.
- `pessoa-a-nucleo`: núcleo, testes, suíte e benchmark.
- `pessoa-b-interface`: interface, modelos de exemplo, `para_dot` e figuras.
- Antes de abrir um pull request, rodar `pytest`.
- Não alterar a assinatura de `validar()` nem os campos de `Resultado`.

