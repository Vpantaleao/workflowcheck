"""Testes da parte de interface: para_dot, modelos de exemplo e app Streamlit."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from afd import AFD
from suite_validacao import CASOS

APP = str(Path(__file__).with_name("app.py"))


def simples() -> AFD:
    return AFD(
        estados=["q0", "q1", "q2"], alfabeto=["a", "b"],
        transicoes=[("q0", "a", "q1"), ("q1", "b", "q2")],
        inicial="q0", finais=["q2"],
    )


def linha_do_no(dot: str, estado: str) -> str:
    return next(l for l in dot.splitlines() if l.strip().startswith(f'"{estado}" ['))


# para_dot ---------------------------------------------------------------------------
def test_dot_tem_seta_de_entrada_no_inicial():
    dot = simples().para_dot()
    assert dot.startswith("digraph")
    assert '"__inicio__" [shape=point' in dot
    assert '"__inicio__" -> "q0";' in dot


def test_dot_usa_circulo_duplo_so_nos_finais():
    dot = simples().para_dot()
    assert "shape=doublecircle" in linha_do_no(dot, "q2")
    assert "doublecircle" not in linha_do_no(dot, "q0")
    assert "doublecircle" not in linha_do_no(dot, "q1")


def test_dot_rotula_as_setas():
    dot = simples().para_dot()
    assert '"q0" -> "q1" [label="a"];' in dot
    assert '"q1" -> "q2" [label="b"];' in dot


def test_dot_destaca_somente_os_estados_do_percurso():
    dot = simples().para_dot(["q0", "q1"])
    assert "fillcolor" in linha_do_no(dot, "q0")
    assert "fillcolor" in linha_do_no(dot, "q1")
    assert "fillcolor" not in linha_do_no(dot, "q2")


def test_dot_sem_percurso_nao_destaca_nada():
    assert "fillcolor" not in simples().para_dot()


def test_dot_escapa_aspas_e_barras():
    afd = AFD(['e"1', "e\\2"], ['diz "oi"'], [('e"1', 'diz "oi"', "e\\2")], 'e"1', ["e\\2"])
    dot = afd.para_dot()
    assert r'"e\"1" -> "e\\2" [label="diz \"oi\""];' in dot


def test_dot_seta_de_entrada_nao_colide_com_nome_de_estado():
    afd = AFD(["__inicio__", "q1"], ["a"], [("__inicio__", "a", "q1")], "__inicio__", ["q1"])
    dot = afd.para_dot()
    assert '"__inicio___" [shape=point' in dot
    assert '"__inicio___" -> "__inicio__";' in dot


# modelos.py -------------------------------------------------------------------------
def test_modelos_atendem_a_suite_de_30_sequencias():
    from modelos import MODELOS

    automatos = {nome: fabrica() for nome, fabrica in MODELOS.items()}
    for modelo, sequencia, status, posicao in CASOS:
        r = automatos[modelo].validar(sequencia)
        assert (r.status, r.posicao) == (status, posicao), (modelo, sequencia)


def test_cada_modelo_tem_exemplo_aceito():
    from modelos import EXEMPLOS, MODELOS

    assert set(EXEMPLOS) == set(MODELOS)
    for nome, fabrica in MODELOS.items():
        assert fabrica().validar(EXEMPLOS[nome]).aceita, nome


# leitura dos campos -----------------------------------------------------------------
def test_ler_lista_ignora_espacos_vazios_e_quebras_de_linha():
    from app import ler_lista

    assert ler_lista(" a, b ,,\nc,\n") == ["a", "b", "c"]
    assert ler_lista("   ") == []


def test_ler_transicoes():
    from app import ler_transicoes

    texto = "q0, solicitacao -> q1\n\n  q1 , aceitar oferta->q2  \n"
    assert ler_transicoes(texto) == [("q0", "solicitacao", "q1"), ("q1", "aceitar oferta", "q2")]


@pytest.mark.parametrize("ruim", [
    "q0, a q1",           # sem ->
    "q0 -> q1",           # sem atividade
    "q0, a ->",           # sem destino
    ", a -> q1",          # sem origem
    "q0, a -> q1 -> q2",  # duas setas
])
def test_ler_transicoes_recusa_linha_malformada_e_informa_o_numero(ruim):
    from app import ler_transicoes

    with pytest.raises(ValueError, match="Linha 2"):
        ler_transicoes(f"q0, a -> q1\n{ruim}")


# interface --------------------------------------------------------------------------
def abrir(modelo: str = "pagamento") -> AppTest:
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.button(key=f"carregar_{modelo}").click().run()
    return at


def validar(at: AppTest, sequencia: str) -> AppTest:
    at.text_area(key="sequencia").input(sequencia)
    at.button(key="validar").click().run()
    assert not at.exception
    return at


@pytest.mark.parametrize("modelo", ["pagamento", "documentos", "recrutamento"])
def test_botao_carrega_o_modelo_e_o_exemplo_e_aceito(modelo):
    at = abrir(modelo)
    at.button(key="validar").click().run()
    assert not at.exception
    assert len(at.success) == 1 and len(at.error) == 0


def test_veredito_vermelho_na_transicao_invalida():
    at = validar(abrir(), "solicitacao, pagamento")
    assert len(at.success) == 0
    mensagem = at.error[0].value
    assert "passo 2" in mensagem and "`pagamento`" in mensagem
    assert "`q1`" in mensagem and "`analise`" in mensagem


def test_veredito_vermelho_na_sequencia_incompleta():
    at = validar(abrir(), "solicitacao, analise")
    mensagem = at.error[0].value
    assert "incompleta" in mensagem.lower()
    assert "`q2`" in mensagem and "`aprovacao`" in mensagem


def test_veredito_vermelho_na_atividade_desconhecida():
    at = validar(abrir(), "solicitacao, estornar")
    mensagem = at.error[0].value
    assert "passo 2" in mensagem and "`estornar`" in mensagem and "alfabeto" in mensagem


def test_rotulo_mostra_a_seta_como_ela_deve_ser_digitada():
    # fora de um trecho de código, o Streamlit exibe "->" como "→"
    assert "`origem, atividade -> destino`" in abrir().text_area(key="transicoes").label


def test_linha_sem_seta_mostra_erro_em_vez_de_quebrar():
    at = abrir()
    at.text_area(key="transicoes").input("q0, solicitacao q1")
    at.button(key="validar").click().run()
    assert not at.exception
    assert "Linha 1" in at.error[0].value and "->" in at.error[0].value


def test_modelo_inconsistente_mostra_a_mensagem_do_afd():
    at = abrir()
    at.text_input(key="inicial").input("qX")
    at.button(key="validar").click().run()
    assert not at.exception
    assert "qX" in at.error[0].value


# nomes com caracteres especiais -----------------------------------------------------
def test_erro_do_modelo_mostra_o_nome_exatamente_como_digitado():
    at = abrir()
    at.text_area(key="transicoes").input("q0, solicitacao -> __fim__ $a$")
    at.button(key="validar").click().run()
    assert r"\_\_fim\_\_ \$a\$" in at.error[0].value


def test_atividade_com_crase_nao_quebra_o_trecho_de_codigo():
    at = validar(abrir(), "solicitacao, es`tornar")
    assert "`` es`tornar ``" in at.error[0].value


def test_dot_nao_funde_estados_diferentes_com_o_mesmo_texto():
    dot = AFD([1, "1"], ["a"], [(1, "a", "1")], 1, ["1"]).para_dot()
    assert '"1" -> "1_" [label="a"];' in dot
    assert 'label="1"' in linha_do_no(dot, "1_")
