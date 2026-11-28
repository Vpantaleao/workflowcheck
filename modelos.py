"""Modelos de exemplo: pagamento, análise de documentos e recrutamento.

Cada modelo é uma função que devolve um AFD novo. MODELOS mapeia nome -> função,
com os mesmos nomes usados em suite_validacao.py.
"""
from afd import AFD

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

# uma sequência aceita de cada modelo, usada para preencher a interface
EXEMPLOS = {
    "pagamento": [SOL, ANA, APR, PAG],
    "documentos": [PROT, ANAL, REPROV, CORR, ANAL, APROV, ARQ],
    "recrutamento": [DIV, TRI, ENT, OFE, ACE],
}
