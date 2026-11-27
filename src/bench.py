# bench.py v1.0
"""Measure CPU time and peak memory of the three LCS versions; write results/*.csv."""

from __future__ import annotations

import csv
import gc
import platform
import statistics
import sys
import time
import tracemalloc
from pathlib import Path

from datasets import Pair, main_pairs, recursive_series, save
from lcs import ALGORITHMS, Counter, is_subsequence

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
TIME_BUDGET_A = 15.0  # seconds: stop growing version A beyond this
MAX_LEN_A = 16  # version A is exponential: never run it on longer strings


def cpu_time(func, a: str, b: str, reps: int) -> tuple[float, str]:
    samples, out = [], ""
    for _ in range(reps):
        gc.collect()
        t0 = time.process_time()
        out = func(a, b)
        samples.append(time.process_time() - t0)
    return statistics.median(samples), out


def peak_memory(func, a: str, b: str) -> int:
    gc.collect()
    tracemalloc.start()
    func(a, b)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak


def measure(name: str, pair: Pair, reps: int) -> dict:
    func = ALGORITHMS[name]
    counter = Counter()
    func(pair.a, pair.b, counter)
    seconds, out = cpu_time(func, pair.a, pair.b, reps)
    assert is_subsequence(out, pair.a) and is_subsequence(out, pair.b)
    return {
        "pareja": pair.name, "m": len(pair.a), "n": len(pair.b), "version": name,
        "lcs": len(out), "cpu_s": f"{seconds:.6f}", "pico_kib": f"{peak_memory(func, pair.a, pair.b) / 1024:.1f}",
        "operaciones": counter.ops, "profundidad": counter.max_depth,
    }


def write(rows: list[dict], path: Path) -> None:
    with path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    pairs = main_pairs()
    save(pairs, ROOT / "data")
    print(f"Python {platform.python_version()} on {platform.processor() or platform.machine()}")

    rows: list[dict] = []
    for p in pairs:
        reps = 5 if len(p.a) <= 1000 else 3
        for name in ALGORITHMS:
            if name == "A_recursiva" and max(len(p.a), len(p.b)) > MAX_LEN_A:
                continue
            row = measure(name, p, reps)
            rows.append(row)
            print(f"{p.name:3} m={row['m']:5} n={row['n']:5} {name:13} lcs={row['lcs']:5} "
                  f"cpu={row['cpu_s']}s mem={row['pico_kib']}KiB ops={row['operaciones']}", flush=True)
    write(rows, RESULTS / "principal.csv")

    rec_rows: list[dict] = []
    stopped: set[str] = set()
    for p in recursive_series():
        kind = p.name[0]
        if kind in stopped:
            continue
        for name in ("A_recursiva", "C_dinamica"):
            row = measure(name, p, 3)
            row["caso"] = "aleatorio" if kind == "R" else "peor"
            rec_rows.append(row)
            print(f"{p.name:4} {name:12} cpu={row['cpu_s']}s ops={row['operaciones']}", flush=True)
            if name == "A_recursiva" and float(row["cpu_s"]) * 6 > TIME_BUDGET_A:
                stopped.add(kind)
    write(rec_rows, RESULTS / "recursiva.csv")
    print(f"OK -> {RESULTS}", file=sys.stderr)


if __name__ == "__main__":
    main()
