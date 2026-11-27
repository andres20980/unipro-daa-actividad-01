# plots.py v1.0
"""Charts and empirical complexity fit from results/*.csv."""

from __future__ import annotations

import csv
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTS = Path(__file__).resolve().parents[1] / "results"
STYLE = {"A_recursiva": ("#c0392b", "o", "A · recursiva"),
         "B_hirschberg": ("#2471a3", "s", "B · Hirschberg"),
         "C_dinamica": ("#1e8449", "^", "C · PD tabular")}


def load(name: str) -> list[dict]:
    with (RESULTS / name).open() as fh:
        return list(csv.DictReader(fh))


def slope(xs: list[float], ys: list[float]) -> float:
    lx, ly = [math.log(x) for x in xs], [math.log(y) for y in ys]
    mx, my = sum(lx) / len(lx), sum(ly) / len(ly)
    return sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)


def main() -> None:
    rows = load("principal.csv")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.8))
    fit_lines = []
    for v, (color, marker, label) in STYLE.items():
        r = [x for x in rows if x["version"] == v]
        if not r:
            continue
        mn = [int(x["m"]) * int(x["n"]) for x in r]
        cpu = [max(float(x["cpu_s"]), 1e-6) for x in r]
        mem = [float(x["pico_kib"]) for x in r]
        ax1.loglog(mn, cpu, marker=marker, color=color, label=label)
        ax2.loglog(mn, mem, marker=marker, color=color, label=label)
        big = [i for i, x in enumerate(r) if int(x["m"]) >= 500]
        if len(big) >= 2 and v != "A_recursiva":
            fit_lines.append(f"{v}: tiempo ~ (m·n)^{slope([mn[i] for i in big], [cpu[i] for i in big]):.2f}, "
                             f"memoria ~ (m·n)^{slope([mn[i] for i in big], [mem[i] for i in big]):.2f}")
    ax1.set(xlabel="m · n", ylabel="tiempo de CPU (s)", title="Tiempo de CPU")
    ax2.set(xlabel="m · n", ylabel="pico de memoria (KiB)", title="Memoria máxima")
    for ax in (ax1, ax2):
        ax.grid(True, which="both", alpha=0.3)
        ax.legend()
    fig.tight_layout()
    fig.savefig(RESULTS / "fig_principal.png", dpi=200)

    rec = load("recursiva.csv")
    fig, ax = plt.subplots(figsize=(10, 3.4))
    for caso, ls in (("peor", "-"), ("aleatorio", "--")):
        for v, color in (("A_recursiva", "#c0392b"), ("C_dinamica", "#1e8449")):
            r = [x for x in rec if x["caso"] == caso and x["version"] == v]
            ax.semilogy([int(x["m"]) for x in r], [int(x["operaciones"]) for x in r], ls, marker="o",
                        color=color, label=f"{STYLE[v][2]} ({caso})")
    ns = sorted({int(x["m"]) for x in rec if x["caso"] == "peor" and x["version"] == "A_recursiva"})
    ax.semilogy(ns, [2 * math.comb(2 * n, n) - 1 for n in ns], ":", color="black", label="2·(2n)!/(n!)² − 1 (teórico)")
    ax.set(xlabel="n (= m)", ylabel="operaciones (llamadas / celdas)", title="Crecimiento de la versión A")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(RESULTS / "fig_recursiva.png", dpi=200)

    (RESULTS / "ajuste.txt").write_text("\n".join(fit_lines) + "\n")
    print("\n".join(fit_lines))


if __name__ == "__main__":
    main()
