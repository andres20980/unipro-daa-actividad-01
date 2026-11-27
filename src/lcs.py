# lcs.py v1.0
"""Three algorithms for the Longest Common Subsequence (LCS) problem.

A. Direct recursion (no memoisation)      time O(2^(m+n)) worst case, space O(m+n)
B. Hirschberg divide and conquer          time O(m*n),               space O(m+n)
C. Tabular dynamic programming            time O(m*n),               space O(m*n)

Every function returns one LCS as a string. When several LCS exist, the versions
may return different strings of the same (maximum) length.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field

sys.setrecursionlimit(100_000)


@dataclass
class Counter:
    """Elementary operation counter used to check complexity empirically."""

    ops: int = 0
    max_depth: int = 0
    _depth: int = field(default=0, repr=False)


# --------------------------------------------------------------------------- A
def lcs_recursive(a: str, b: str, counter: Counter | None = None) -> str:
    """Version A: direct recursion on suffixes a[i:], b[j:] without memoisation.

    LCS(i, j) = ""                                   if i = m or j = n
              = a[i] + LCS(i+1, j+1)                 if a[i] = b[j]
              = longest(LCS(i+1, j), LCS(i, j+1))    otherwise
    """
    m, n = len(a), len(b)
    c = counter if counter is not None else Counter()

    def solve(i: int, j: int) -> str:
        c.ops += 1
        c._depth += 1
        c.max_depth = max(c.max_depth, c._depth)
        if i == m or j == n:
            result = ""
        elif a[i] == b[j]:
            result = a[i] + solve(i + 1, j + 1)
        else:
            left = solve(i + 1, j)
            right = solve(i, j + 1)
            result = left if len(left) >= len(right) else right
        c._depth -= 1
        return result

    return solve(0, 0)


# --------------------------------------------------------------------------- B
def lcs_last_row(a: str, b: str, counter: Counter | None = None) -> list[int]:
    """Last row of the LCS length table of a and b using only two rows: O(len(b)) space."""
    prev = [0] * (len(b) + 1)
    for ca in a:
        curr = [0] * (len(b) + 1)
        for j, cb in enumerate(b, start=1):
            if ca == cb:
                curr[j] = prev[j - 1] + 1
            else:
                curr[j] = prev[j] if prev[j] >= curr[j - 1] else curr[j - 1]
        prev = curr
    if counter is not None:
        counter.ops += len(a) * len(b)
    return prev


def lcs_hirschberg(a: str, b: str, counter: Counter | None = None) -> str:
    """Version B: Hirschberg (1975) divide and conquer.

    Divide: split a in half. Conquer: the forward last row of (a_left, b) and the
    backward last row of (a_right, b) give the column k of b where an optimal
    path crosses the middle row. Combine: LCS(a_left, b[:k]) + LCS(a_right, b[k:]).
    """
    c = counter if counter is not None else Counter()

    def solve(x: str, y: str, depth: int) -> str:
        c.max_depth = max(c.max_depth, depth)
        if not x or not y:
            return ""
        if len(x) == 1:
            c.ops += len(y)
            return x if x in y else ""
        mid = len(x) // 2
        left = lcs_last_row(x[:mid], y, c)
        right = lcs_last_row(x[mid:][::-1], y[::-1], c)
        n = len(y)
        k = max(range(n + 1), key=lambda j: left[j] + right[n - j])
        return solve(x[:mid], y[:k], depth + 1) + solve(x[mid:], y[k:], depth + 1)

    return solve(a, b, 1)


# --------------------------------------------------------------------------- C
def lcs_dynamic(a: str, b: str, counter: Counter | None = None) -> str:
    """Version C: bottom-up table L[i][j] = LCS length of a[:i], b[:j] plus traceback."""
    m, n = len(a), len(b)
    table = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        ai, row, up = a[i - 1], table[i], table[i - 1]
        for j in range(1, n + 1):
            if ai == b[j - 1]:
                row[j] = up[j - 1] + 1
            else:
                row[j] = up[j] if up[j] >= row[j - 1] else row[j - 1]
    if counter is not None:
        counter.ops += m * n
        counter.max_depth = 1

    out: list[str] = []
    i, j = m, n
    while i > 0 and j > 0:
        if a[i - 1] == b[j - 1]:
            out.append(a[i - 1])
            i, j = i - 1, j - 1
        elif table[i - 1][j] >= table[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return "".join(reversed(out))


ALGORITHMS = {
    "A_recursiva": lcs_recursive,
    "B_hirschberg": lcs_hirschberg,
    "C_dinamica": lcs_dynamic,
}


def is_subsequence(s: str, t: str) -> bool:
    """True if s is a subsequence of t."""
    it = iter(t)
    return all(ch in it for ch in s)
