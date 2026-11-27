"""Suíte de 30 sequências com resultado esperado definido à mão.

Os três modelos abaixo são cópias locais para a Pessoa A não depender do modelos.py
da Pessoa B. Na integração, dá para trocar MODELOS por os de modelos.py.

Uso:  python suite_validacao.py   (imprime a tabela e grava resultados_suite.csv)
"""
import csv

from afd import AFD, Status

# --- atividades ----------------------------------------------------------------------
SOL, ANA, APR, PAG = "solicitacao", "analise", "aprovacao", "pagamento"
PROT, ANAL, APROV, REPROV, CORR, ARQ = "protocolar", "analisar", "aprovar", "reprovar", "corrigir", "arquivar"
DIV, TRI, ENT, OFE, ACE, REC, REP = (
    "divulgar_vaga", "triar_curriculos", "entrevistar", "oferecer_vaga",
    "aceitar_oferta", "recusar_oferta", "reprovar_candidato",
)


def pagamento() -> AFD:
    """Sequencial: solicitação -> análise -> aprovação -> pagamento."""
    return AFD(
        estados=["q0", "q1", "q2", "q3", "q4"],
        alfabeto=[SOL, ANA, APR, PAG],
        transicoes=[("q0", SOL, "q1"), ("q1", ANA, "q2"), ("q2", APR, "q3"), ("q3", PAG, "q4")],
        inicial="q0", finais=["q4"],
    )


def documentos() -> AFD:
    """Análise de documentos: ramifica em aprovar/reprovar e permite corrigir e reanalisar."""
    return AFD(
        estados=["q0", "q1", "q2", "q3", "q4", "q5"],
        alfabeto=[PROT, ANAL, APROV, REPROV, CORR, ARQ],
        transicoes=[
            ("q0", PROT, "q1"), ("q1", ANAL, "q2"),
            ("q2", APROV, "q3"), ("q2", REPROV, "q4"),
            ("q3", ARQ, "q5"), ("q4", CORR, "q1"), ("q4", ARQ, "q5"),
        ],
        inicial="q0", finais=["q5"],
    )


def recrutamento() -> AFD:
    """Recrutamento: o candidato pode ser reprovado em duas etapas; q5 = contratado, q6 = encerrado."""
    return AFD(
        estados=["q0", "q1", "q2", "q3", "q4", "q5", "q6"],
        alfabeto=[DIV, TRI, ENT, OFE, ACE, REC, REP],
        transicoes=[
            ("q0", DIV, "q1"), ("q1", TRI, "q2"),
            ("q2", ENT, "q3"), ("q2", REP, "q6"),
            ("q3", OFE, "q4"), ("q3", REP, "q6"),
            ("q4", ACE, "q5"), ("q4", REC, "q6"),
        ],
        inicial="q0", finais=["q5", "q6"],
    )


MODELOS = {"pagamento": pagamento, "documentos": documentos, "recrutamento": recrutamento}

A, T, I, D = Status.ACEITA, Status.TRANSICAO_INVALIDA, Status.INCOMPLETA, Status.DESCONHECIDA

# (modelo, sequência, status esperado, posição esperada)
CASOS = [
    # pagamento (10)
    ("pagamento", [SOL, ANA, APR, PAG], A, None),
    ("pagamento", [SOL, PAG], T, 1),
    ("pagamento", [], I, 0),
    ("pagamento", [SOL, ANA], I, 2),
    ("pagamento", [SOL, ANA, APR], I, 3),
    ("pagamento", [ANA, SOL], T, 0),
    ("pagamento", [SOL, SOL], T, 1),
    ("pagamento", [SOL, ANA, APR, PAG, PAG], T, 4),
    ("pagamento", [SOL, ANA, "estornar"], D, 2),
    ("pagamento", [SOL, APR, ANA, PAG], T, 1),
    # documentos (10)
    ("documentos", [PROT, ANAL, APROV, ARQ], A, None),
    ("documentos", [PROT, ANAL, REPROV, ARQ], A, None),
    ("documentos", [PROT, ANAL, REPROV, CORR, ANAL, APROV, ARQ], A, None),
    ("documentos", [PROT, APROV], T, 1),
    ("documentos", [PROT, ANAL, APROV], I, 3),
    ("documentos", [PROT, ANAL, APROV, REPROV], T, 3),
    ("documentos", [PROT, ANAL, REPROV, CORR], I, 4),
    ("documentos", [ARQ], T, 0),
    ("documentos", [PROT, ANAL, "assinar"], D, 2),
    ("documentos", [PROT, ANAL, APROV, ARQ, ARQ], T, 4),
    # recrutamento (10)
    ("recrutamento", [DIV, TRI, ENT, OFE, ACE], A, None),
    ("recrutamento", [DIV, TRI, ENT, OFE, REC], A, None),
    ("recrutamento", [DIV, TRI, REP], A, None),
    ("recrutamento", [DIV, TRI, ENT, REP], A, None),
    ("recrutamento", [DIV, TRI, OFE], T, 2),
    ("recrutamento", [DIV, TRI, ENT], I, 3),
    ("recrutamento", [DIV, ENT], T, 1),
    ("recrutamento", [DIV, TRI, ENT, OFE, ACE, ENT], T, 5),
    ("recrutamento", [DIV, TRI, ENT, "contratar"], D, 3),
    ("recrutamento", [TRI, DIV], T, 0),
]


def executar() -> list[dict]:
    automatos = {nome: fabrica() for nome, fabrica in MODELOS.items()}
    linhas = []
    for modelo, sequencia, status_esp, pos_esp in CASOS:
        r = automatos[modelo].validar(sequencia)
        linhas.append({
            "modelo": modelo,
            "sequencia": " > ".join(sequencia) if sequencia else "(vazia)",
            "esperado": status_esp.value, "pos_esperada": pos_esp,
            "obtido": r.status.value, "pos_obtida": r.posicao,
            "ok": r.status is status_esp and r.posicao == pos_esp,
        })
    return linhas


def principal() -> None:
    linhas = executar()
    for l in linhas:
        marca = "OK  " if l["ok"] else "FALHA"
        print(f"{marca} {l['modelo']:<13} esperado={l['esperado']:<19} obtido={l['obtido']:<19} {l['sequencia']}")
    acertos = sum(l["ok"] for l in linhas)
    print(f"\nAcertos: {acertos}/{len(linhas)} = {100 * acertos / len(linhas):.1f}%")
    for modelo in MODELOS:
        do_modelo = [l for l in linhas if l["modelo"] == modelo]
        print(f"  {modelo}: {sum(l['ok'] for l in do_modelo)}/{len(do_modelo)}")
    with open("resultados_suite.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]))
        w.writeheader()
        w.writerows(linhas)


if __name__ == "__main__":
    principal()
