"""Núcleo do WorkflowCheck: Autômato Finito Determinístico (AFD).

Contrato com a interface (Pessoa B):
    AFD(estados, alfabeto, transicoes, inicial, finais)
    afd.validar(sequencia) -> Resultado

Formalmente, M = (Q, Σ, δ, q0, F):
    Q  -> estados        Σ -> alfabeto (atividades)
    δ  -> transicoes     q0 -> inicial        F -> finais
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Iterable, Optional


class Status(str, Enum):
    ACEITA = "ACEITA"                          # consumiu tudo e parou em estado final
    TRANSICAO_INVALIDA = "TRANSICAO_INVALIDA"  # atividade conhecida, mas sem transição no estado atual
    INCOMPLETA = "INCOMPLETA"                  # consumiu tudo, mas parou em estado não final
    DESCONHECIDA = "DESCONHECIDA"              # atividade fora do alfabeto


class ModeloInvalido(ValueError):
    """Cadastro inconsistente: estado/atividade inexistente ou modelo não determinístico."""


@dataclass(frozen=True)
class Resultado:
    """Resultado de uma validação.

    status    -> um dos quatro Status
    posicao   -> índice (a partir de 0) da primeira divergência; None se ACEITA.
                 Em INCOMPLETA é len(sequencia): o ponto onde faltou atividade.
    atividade -> atividade que causou a divergência; None se ACEITA ou INCOMPLETA
    estado    -> estado em que o autômato estava quando parou
    percurso  -> estados visitados, do inicial até `estado`
    """
    status: Status
    posicao: Optional[int]
    atividade: Optional[str]
    estado: Optional[str]
    percurso: list = field(default_factory=list)

    @property
    def aceita(self) -> bool:
        return self.status is Status.ACEITA


class AFD:
    def __init__(self, estados, alfabeto, transicoes, inicial, finais):
        self.estados = tuple(dict.fromkeys(estados))      # mantém a ordem, sem repetição
        self.alfabeto = tuple(dict.fromkeys(alfabeto))
        self.inicial = inicial
        self.finais = frozenset(finais)
        self._estados = frozenset(self.estados)
        self._alfabeto = frozenset(self.alfabeto)
        self._delta: dict = {}                            # (origem, atividade) -> destino
        self._cadastrar(transicoes)
        # lista de (origem, atividade, destino), sem repetidas, na ordem de cadastro
        self.transicoes = tuple((o, a, d) for (o, a), d in self._delta.items())

    def _cadastrar(self, transicoes) -> None:
        if not self.estados:
            raise ModeloInvalido("O conjunto de estados não pode ser vazio.")
        if self.inicial not in self._estados:
            raise ModeloInvalido(f"Estado inicial '{self.inicial}' não está nos estados.")
        invalidos = self.finais - self._estados
        if invalidos:
            raise ModeloInvalido(f"Estados finais inexistentes: {sorted(map(str, invalidos))}.")
        for transicao in transicoes:
            try:
                origem, atividade, destino = transicao
            except (TypeError, ValueError):
                raise ModeloInvalido(
                    f"Transição {transicao!r} deve ter a forma (origem, atividade, destino)."
                ) from None
            if origem not in self._estados:
                raise ModeloInvalido(f"Estado de origem '{origem}' não cadastrado.")
            if destino not in self._estados:
                raise ModeloInvalido(f"Estado de destino '{destino}' não cadastrado.")
            if atividade not in self._alfabeto:
                raise ModeloInvalido(f"Atividade '{atividade}' não está no alfabeto.")
            chave = (origem, atividade)
            if chave in self._delta and self._delta[chave] != destino:
                raise ModeloInvalido(
                    f"Modelo não determinístico: de '{origem}' com '{atividade}' "
                    f"há destinos '{self._delta[chave]}' e '{destino}'."
                )
            self._delta[chave] = destino

    def validar(self, sequencia: Iterable[str]) -> Resultado:
        """Lê a sequência uma única vez: O(n). Transição indefinida = rejeição implícita."""
        delta, alfabeto = self._delta, self._alfabeto
        estado = self.inicial
        percurso = [estado]
        for i, atividade in enumerate(sequencia):
            if atividade not in alfabeto:
                return Resultado(Status.DESCONHECIDA, i, atividade, estado, percurso)
            proximo = delta.get((estado, atividade))
            if proximo is None:
                return Resultado(Status.TRANSICAO_INVALIDA, i, atividade, estado, percurso)
            estado = proximo
            percurso.append(estado)
        if estado in self.finais:
            return Resultado(Status.ACEITA, None, None, estado, percurso)
        return Resultado(Status.INCOMPLETA, len(percurso) - 1, None, estado, percurso)

    def __repr__(self) -> str:
        return (f"AFD(|Q|={len(self.estados)}, |Σ|={len(self.alfabeto)}, "
                f"|δ|={len(self.transicoes)}, q0={self.inicial!r}, F={sorted(map(str, self.finais))})")

    def para_dot(self, percurso: Optional[Iterable[str]] = None) -> str:
        """Descreve o autômato na linguagem DOT (Graphviz).

        percurso -> estados a destacar, normalmente Resultado.percurso
        """
        def citar(texto) -> str:
            return '"' + str(texto).replace("\\", "\\\\").replace('"', '\\"') + '"'

        def livre(nome: str) -> str:                      # identificador de nó ainda não usado
            while nome in usados:
                nome += "_"
            usados.add(nome)
            return nome

        visitados = set(percurso or ())
        usados: set = set()
        ids = {e: livre(str(e)) for e in self.estados}    # 1 e "1" viram nós diferentes
        entrada = livre("__inicio__")                     # nó invisível de onde sai a seta inicial

        linhas = [
            "digraph AFD {",
            "    rankdir=LR;",
            '    node [shape=circle, fontname="Helvetica"];',
            '    edge [fontname="Helvetica", fontsize=11];',
            f'    {citar(entrada)} [shape=point, style=invis, label="", width=0];',
        ]
        for estado in self.estados:
            atributos = ["shape=doublecircle" if estado in self.finais else "shape=circle"]
            if estado in visitados:
                atributos.append('style=filled, fillcolor="#ffd966", penwidth=2')
            if ids[estado] != str(estado):
                atributos.append(f"label={citar(estado)}")
            linhas.append(f"    {citar(ids[estado])} [{', '.join(atributos)}];")
        linhas.append(f"    {citar(entrada)} -> {citar(ids[self.inicial])};")
        for origem, atividade, destino in self.transicoes:
            linhas.append(f"    {citar(ids[origem])} -> {citar(ids[destino])} [label={citar(atividade)}];")
        linhas.append("}")
        return "\n".join(linhas)
