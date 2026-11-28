"""Interface do WorkflowCheck. Rodar com:  streamlit run app.py"""
import re

import streamlit as st

from afd import AFD, ModeloInvalido, Resultado, Status
from modelos import EXEMPLOS, MODELOS

ROTULOS = {"pagamento": "Pagamento", "documentos": "Análise de documentos", "recrutamento": "Recrutamento"}


# --- texto do usuário em Markdown ----------------------------------------------------
def codigo(texto) -> str:
    """Trecho de código que exibe o texto como está, mesmo que ele contenha crases."""
    texto = str(texto)
    maior = max((len(crases) for crases in re.findall("`+", texto)), default=0)
    cerca = "`" * (maior + 1)
    return f"{cerca} {texto} {cerca}" if maior else f"{cerca}{texto}{cerca}"


def escapar(texto) -> str:
    """Impede que caracteres do texto sejam lidos como formatação."""
    return re.sub(r"([\\`*_{}\[\]()<>#+\-.!|~$:])", r"\\\1", str(texto))


# --- leitura dos campos --------------------------------------------------------------
def ler_lista(texto: str) -> list[str]:
    """Itens separados por vírgula ou quebra de linha; ignora vazios."""
    return [item.strip() for item in texto.replace("\n", ",").split(",") if item.strip()]


def ler_transicoes(texto: str) -> list[tuple[str, str, str]]:
    """Uma transição por linha, no formato  origem, atividade -> destino."""
    transicoes = []
    for numero, linha in enumerate(texto.splitlines(), start=1):
        linha = linha.strip()
        if not linha:
            continue
        lados = linha.split("->")
        esquerda = [parte.strip() for parte in lados[0].split(",")]
        if len(lados) != 2 or len(esquerda) != 2 or not all(esquerda) or not lados[1].strip():
            raise ValueError(
                f"Linha {numero} das transições inválida: {codigo(linha)}. "
                "Use o formato `origem, atividade -> destino`."
            )
        transicoes.append((esquerda[0], esquerda[1], lados[1].strip()))
    return transicoes


# --- veredito ------------------------------------------------------------------------
def mensagem(afd: AFD, r: Resultado) -> str:
    if r.status is Status.ACEITA:
        return f"**Sequência aceita.** Terminou no estado final {codigo(r.estado)}."

    esperadas = ", ".join(codigo(a) for o, a, _ in afd.transicoes if o == r.estado)
    esperadas = f"Atividades possíveis em {codigo(r.estado)}: {esperadas}." if esperadas \
        else f"Nenhuma atividade é permitida em {codigo(r.estado)}."

    if r.status is Status.TRANSICAO_INVALIDA:
        return (f"**Sequência rejeitada: transição inválida.** No passo {r.posicao + 1}, a atividade "
                f"{codigo(r.atividade)} não é permitida no estado {codigo(r.estado)}. {esperadas}")
    if r.status is Status.DESCONHECIDA:
        return (f"**Sequência rejeitada: atividade desconhecida.** No passo {r.posicao + 1}, "
                f"{codigo(r.atividade)} não pertence ao alfabeto do modelo. {esperadas}")
    return (f"**Sequência rejeitada: incompleta.** Parou no estado {codigo(r.estado)}, que não é final, "
            f"após {r.posicao} atividade(s). {esperadas}")


# --- tela ----------------------------------------------------------------------------
def carregar(nome: str) -> None:
    afd = MODELOS[nome]()
    st.session_state.update(
        estados=", ".join(afd.estados),
        atividades=", ".join(afd.alfabeto),
        transicoes="\n".join(f"{o}, {a} -> {d}" for o, a, d in afd.transicoes),
        inicial=afd.inicial,
        finais=", ".join(e for e in afd.estados if e in afd.finais),
        sequencia=", ".join(EXEMPLOS[nome]),
    )


def main() -> None:
    st.set_page_config(page_title="WorkflowCheck", layout="wide")
    st.title("WorkflowCheck")
    st.caption("Validação de workflows com Autômatos Finitos Determinísticos")

    for coluna, nome in zip(st.columns(len(MODELOS)), MODELOS):
        coluna.button(f"Carregar: {ROTULOS[nome]}", key=f"carregar_{nome}",
                      on_click=carregar, args=(nome,))

    modelo, execucao = st.columns(2, gap="large")
    with modelo:
        st.subheader("Modelo")
        estados = st.text_input("Estados (separados por vírgula)", key="estados", placeholder="q0, q1, q2")
        atividades = st.text_input("Atividades (separadas por vírgula)", key="atividades",
                                   placeholder="solicitacao, analise")
        transicoes = st.text_area("Transições (uma por linha: `origem, atividade -> destino`)", key="transicoes",
                                  height=220, placeholder="q0, solicitacao -> q1\nq1, analise -> q2")
        inicial = st.text_input("Estado inicial", key="inicial", placeholder="q0")
        finais = st.text_input("Estados finais (separados por vírgula)", key="finais", placeholder="q2")

    with execucao:
        st.subheader("Validação")
        sequencia = st.text_area("Sequência de atividades (separadas por vírgula)", key="sequencia",
                                 placeholder="solicitacao, analise")
        if not st.button("Validar", key="validar", type="primary"):
            return
        try:
            afd = AFD(ler_lista(estados), ler_lista(atividades), ler_transicoes(transicoes),
                      inicial.strip(), ler_lista(finais))
        except ValueError as erro:                       # inclui ModeloInvalido
            if isinstance(erro, ModeloInvalido):         # mensagem em texto puro, com nomes do usuário
                st.error(f"**Modelo inválido.** {escapar(erro)}")
            else:                                        # ler_transicoes já devolve Markdown
                st.error(f"**Erro de preenchimento.** {erro}")
            return

        r = afd.validar(ler_lista(sequencia))
        (st.success if r.aceita else st.error)(mensagem(afd, r))
        st.markdown("**Percurso:** " + " → ".join(codigo(e) for e in r.percurso))

    st.subheader("Autômato")
    st.caption("Estados do percurso em destaque; círculo duplo indica estado final.")
    st.graphviz_chart(afd.para_dot(r.percurso))


if __name__ == "__main__":
    main()
