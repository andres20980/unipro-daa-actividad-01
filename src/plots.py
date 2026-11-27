# plots.py v1.1
"""Charts and empirical complexity fit from results/*.csv."""

from __future__ import annotations

import csv
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.size": 11, "legend.fontsize": 11, "axes.titlesize": 11,
                     "axes.labelsize": 11, "xtick.labelsize": 11, "ytick.labelsize": 11})
WIDTH_IN = 14.5 / 2.54  # printed width in the report: text renders at its true size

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
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(WIDTH_IN, 3.4))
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
    ax1.set(xlabel="m · n", ylabel="tiempo de CPU (s)")
    ax2.set(xlabel="m · n", ylabel="memoria máxima (KiB)")
    for ax in (ax1, ax2):
        ax.grid(True, which="major", alpha=0.3)
        ax.set_xticks([1e2, 1e4, 1e6])
    handles, labels = ax1.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False, handlelength=1.5, columnspacing=1.0)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(RESULTS / "fig_principal.png", dpi=200)

    rec = load("recursiva.csv")
    fig, ax = plt.subplots(figsize=(WIDTH_IN, 3.2))
    for caso, ls in (("peor", "-"), ("aleatorio", "--")):
        r = [x for x in rec if x["caso"] == caso and x["version"] == "A_recursiva"]
        ax.semilogy([int(x["m"]) for x in r], [int(x["operaciones"]) for x in r], ls, marker="o",
                    color="#c0392b", label=f"A, caso {'peor' if caso == 'peor' else 'medio'}")
    r = [x for x in rec if x["caso"] == "peor" and x["version"] == "C_dinamica"]
    ax.semilogy([int(x["m"]) for x in r], [int(x["operaciones"]) for x in r], "-", marker="^",
                color="#1e8449", label="C (n² celdas)")
    ns = sorted({int(x["m"]) for x in rec if x["caso"] == "peor" and x["version"] == "A_recursiva"})
    ax.semilogy(ns, [2 * math.comb(2 * n, n) - 1 for n in ns], ":", color="black", label="2·(2n)!/(n!)² − 1")
    ax.set(xlabel="n (= m)", ylabel="llamadas / celdas")
    ax.set_yticks([1e1, 1e3, 1e5, 1e7])
    ax.grid(True, which="major", alpha=0.3)
    fig.legend(loc="upper center", ncol=2, frameon=False, handlelength=2.2, columnspacing=1.2)
    fig.tight_layout(rect=(0, 0, 1, 0.8))
    fig.savefig(RESULTS / "fig_recursiva.png", dpi=200)

    (RESULTS / "ajuste.txt").write_text("\n".join(fit_lines) + "\n")
    print("\n".join(fit_lines))


if __name__ == "__main__":
    main()
