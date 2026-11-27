# datasets.py v1.0
"""Reproducible DNA-like string pairs (fixed seed) for the experiments."""

from __future__ import annotations

import random
from dataclasses import dataclass
from pathlib import Path

ALPHABET = "ACGT"
MAIN_SIZES = (12, 100, 500, 1000, 2000, 4000)
SEED = 2026


@dataclass(frozen=True)
class Pair:
    name: str
    a: str
    b: str


def mutate(s: str, rng: random.Random, rate: float = 0.3) -> str:
    """Copy s applying substitutions, insertions and deletions with total probability rate."""
    out: list[str] = []
    for ch in s:
        r = rng.random()
        if r < rate / 3:
            out.append(rng.choice(ALPHABET))
        elif r < 2 * rate / 3:
            out.extend((ch, rng.choice(ALPHABET)))
        elif r >= rate:
            out.append(ch)
    return "".join(out)


def main_pairs() -> list[Pair]:
    """Six pairs of increasing length: b is a 30 % mutated copy of a (similar sequences)."""
    rng = random.Random(SEED)
    pairs = []
    for k, n in enumerate(MAIN_SIZES, start=1):
        a = "".join(rng.choice(ALPHABET) for _ in range(n))
        b = mutate(a, rng)
        pairs.append(Pair(f"P{k}", a, b))
    return pairs


def recursive_series(max_n: int = 16) -> list[Pair]:
    """Small pairs for version A: random (average case) and disjoint alphabets (worst case)."""
    rng = random.Random(SEED + 1)
    pairs = []
    for n in range(2, max_n + 1, 2):
        a = "".join(rng.choice(ALPHABET) for _ in range(n))
        pairs.append(Pair(f"R{n}", a, mutate(a, rng)[:n]))
        pairs.append(Pair(f"W{n}", "".join(rng.choice("AC") for _ in range(n)),
                          "".join(rng.choice("GT") for _ in range(n))))
    return pairs


def save(pairs: list[Pair], folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for p in pairs:
        (folder / f"{p.name}.txt").write_text(f"{p.a}\n{p.b}\n")
