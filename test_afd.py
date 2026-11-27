"""Testes unitários do núcleo. Rodar com:  pytest -v

Categorias:  1) cadastro do modelo   2) sequência aceita   3) transição inválida
             4) sequência incompleta  5) atividade desconhecida
(+ propriedades gerais e a suíte de 30 sequências)
"""
import pytest

from afd import AFD, ModeloInvalido, Status
from suite_validacao import CASOS, MODELOS, SOL, ANA, APR, PAG, executar


def criar(**mudancas) -> AFD:
    args = dict(
        estados=["q0", "q1", "q2"], alfabeto=["a", "b"],
        transicoes=[("q0", "a", "q1"), ("q1", "b", "q2")],
        inicial="q0", finais=["q2"],
    )
    args.update(mudancas)
    return AFD(**args)


@pytest.fixture
def compras() -> AFD:
    return MODELOS["pagamento"]()


# 1) cadastro ------------------------------------------------------------------------
@pytest.mark.parametrize("mudanca", [
    dict(estados=[]),                                            # sem estados
    dict(inicial="qX"),                                          # inicial inexistente
    dict(finais=["qX"]),                                         # final inexistente
    dict(transicoes=[("qX", "a", "q1")]),                        # origem inexistente
    dict(transicoes=[("q0", "a", "qX")]),                        # destino inexistente
    dict(transicoes=[("q0", "z", "q1")]),                        # atividade fora do alfabeto
    dict(transicoes=[("q0", "a", "q1"), ("q0", "a", "q2")]),     # não determinístico
    dict(transicoes=[("q0", "a")]),                              # transição malformada
])
def test_cadastro_invalido_e_recusado(mudanca):
    with pytest.raises(ModeloInvalido):
        criar(**mudanca)


def test_cadastro_valido_e_transicao_repetida_identica_e_aceita():
    afd = criar(transicoes=[("q0", "a", "q1"), ("q0", "a", "q1"), ("q1", "b", "q2")])
    assert len(afd.transicoes) == 2


# 2) aceita --------------------------------------------------------------------------
def test_aceita_sequencia_correta(compras):
    r = compras.validar([SOL, ANA, APR, PAG])
    assert r.status is Status.ACEITA and r.aceita
    assert r.posicao is None and r.atividade is None
    assert r.estado == "q4"
    assert r.percurso == ["q0", "q1", "q2", "q3", "q4"]


def test_sequencia_vazia_e_aceita_se_inicial_for_final():
    afd = criar(finais=["q0"])
    assert afd.validar([]).status is Status.ACEITA


# 3) transição inválida --------------------------------------------------------------
def test_pagamento_logo_apos_solicitacao_e_rejeitado(compras):
    r = compras.validar([SOL, PAG])
    assert r.status is Status.TRANSICAO_INVALIDA
    assert (r.posicao, r.atividade, r.estado) == (1, PAG, "q1")
    assert r.percurso == ["q0", "q1"]


def test_atividade_depois_do_estado_final_e_invalida(compras):
    r = compras.validar([SOL, ANA, APR, PAG, PAG])
    assert r.status is Status.TRANSICAO_INVALIDA
    assert (r.posicao, r.estado) == (4, "q4")


def test_para_na_primeira_divergencia(compras):
    r = compras.validar([ANA, SOL, ANA])
    assert r.posicao == 0 and r.percurso == ["q0"]


# 4) incompleta ----------------------------------------------------------------------
def test_incompleta_no_meio_do_fluxo(compras):
    r = compras.validar([SOL, ANA])
    assert r.status is Status.INCOMPLETA
    assert (r.posicao, r.atividade, r.estado) == (2, None, "q2")
    assert r.percurso == ["q0", "q1", "q2"]


def test_sequencia_vazia_e_incompleta_se_inicial_nao_for_final(compras):
    r = compras.validar([])
    assert (r.status, r.posicao, r.estado) == (Status.INCOMPLETA, 0, "q0")


# 5) desconhecida --------------------------------------------------------------------
def test_atividade_fora_do_alfabeto(compras):
    r = compras.validar([SOL, "estornar", ANA])
    assert r.status is Status.DESCONHECIDA
    assert (r.posicao, r.atividade, r.estado) == (1, "estornar", "q1")


# propriedades gerais ----------------------------------------------------------------
def test_validar_nao_altera_o_automato_e_e_repetivel(compras):
    seq = [SOL, ANA, APR, PAG]
    assert compras.validar(seq) == compras.validar(seq)


def test_aceita_qualquer_iteravel(compras):
    assert compras.validar(iter([SOL, ANA, APR, PAG])).aceita
    assert compras.validar((SOL, ANA, APR, PAG)).aceita


def test_modelo_com_ramificacao_e_laco():
    docs = MODELOS["documentos"]()
    seq = ["protocolar", "analisar", "reprovar", "corrigir", "analisar", "aprovar", "arquivar"]
    assert docs.validar(seq).aceita


# suíte de 30 sequências -------------------------------------------------------------
def test_suite_tem_30_casos_e_todos_batem():
    linhas = executar()
    assert len(linhas) == len(CASOS) == 30
    assert all(l["ok"] for l in linhas), [l for l in linhas if not l["ok"]]
