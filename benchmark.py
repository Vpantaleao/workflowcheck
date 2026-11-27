"""Benchmark do WorkflowCheck: tempo de validação x tamanho do modelo e da sequência.

Uso:  python benchmark.py
Saídas: benchmark.csv, benchmark.png e a tabela em Markdown no terminal.
Requer: matplotlib

Modelo sintético: n estados, k atividades, transição completa δ(qi, aj) = q((i + j + 1) mod n).
Sequência: passeio aleatório válido (seed fixa), então sempre percorre a sequência inteira.
Cada tempo é a mediana de REPETICOES execuções.
"""
import csv
import random
import statistics
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from afd import AFD

K = 4                 # atividades no alfabeto
REPETICOES = 5
SEMENTE = 42


def gerar(n: int, m: int):
    """Retorna (afd, sequencia, tempo_construcao_s)."""
    rng = random.Random(SEMENTE)
    estados = [f"q{i}" for i in range(n)]
    alfabeto = [f"a{j}" for j in range(K)]
    transicoes = [(estados[i], alfabeto[j], estados[(i + j + 1) % n]) for i in range(n) for j in range(K)]
    sequencia, atual = [], 0
    for _ in range(m):
        j = rng.randrange(K)
        sequencia.append(alfabeto[j])
        atual = (atual + j + 1) % n
    inicio = time.perf_counter()
    afd = AFD(estados, alfabeto, transicoes, "q0", [estados[atual]])
    return afd, sequencia, time.perf_counter() - inicio


def medir(n: int, m: int, experimento: str) -> dict:
    afd, sequencia, t_construcao = gerar(n, m)
    tempos = []
    for _ in range(REPETICOES):
        inicio = time.perf_counter()
        resultado = afd.validar(sequencia)
        tempos.append(time.perf_counter() - inicio)
    t = statistics.median(tempos)
    return {
        "experimento": experimento, "estados": n, "transicoes": len(afd.transicoes),
        "tamanho_sequencia": m, "tempo_construcao_s": t_construcao,
        "tempo_validacao_s": t, "us_por_atividade": 1e6 * t / m,
        "status": resultado.status.value,
    }


def main() -> None:
    linhas = []
    for n in (10, 100, 1_000, 10_000, 100_000):                  # A: cresce o modelo
        linhas.append(medir(n, 100_000, "A: variando estados"))
    for m in (1_000, 10_000, 100_000, 1_000_000):                # B: cresce a sequência
        linhas.append(medir(1_000, m, "B: variando sequência"))

    with open("benchmark.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]))
        w.writeheader()
        w.writerows(linhas)

    print("| Experimento | Estados | Transições | Tam. sequência | Construção (s) | Validação (ms) | µs/atividade |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for l in linhas:
        print(f"| {l['experimento']} | {l['estados']:,} | {l['transicoes']:,} | {l['tamanho_sequencia']:,} | "
              f"{l['tempo_construcao_s']:.4f} | {1000 * l['tempo_validacao_s']:.2f} | {l['us_por_atividade']:.3f} |")

    a = [l for l in linhas if l["experimento"].startswith("A")]
    b = [l for l in linhas if l["experimento"].startswith("B")]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))
    ax1.plot([l["estados"] for l in a], [1000 * l["tempo_validacao_s"] for l in a], "o-", label="validação")
    ax1.set_xscale("log")
    ax1.set_ylim(bottom=0)
    ax1.set(xlabel="Número de estados (sequência fixa: 100.000 atividades)", ylabel="Tempo de validação (ms)",
            title="A: tamanho do modelo")
    ax2.plot([l["tamanho_sequencia"] for l in b], [1000 * l["tempo_validacao_s"] for l in b], "o-", label="validação")
    ax2.set_xscale("log")
    ax2.set_yscale("log")
    ax2.set(xlabel="Tamanho da sequência (modelo fixo: 1.000 estados)", ylabel="Tempo de validação (ms)",
            title="B: tamanho da sequência")
    for ax in (ax1, ax2):
        ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig("benchmark.png", dpi=200)


if __name__ == "__main__":
    main()
