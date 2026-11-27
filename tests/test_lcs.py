# test_lcs.py v1.0
import random
import sys
import unittest
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lcs import ALGORITHMS, is_subsequence, lcs_dynamic, lcs_hirschberg, lcs_recursive


def brute_force_length(a: str, b: str) -> int:
    """Oracle: longest subsequence of a (all 2^m) that is also a subsequence of b."""
    for k in range(len(a), -1, -1):
        for idx in combinations(range(len(a)), k):
            if is_subsequence("".join(a[i] for i in idx), b):
                return k
    return 0


class TestLCS(unittest.TestCase):
    CASES = [
        ("", "", 0),
        ("", "ABC", 0),
        ("ABC", "", 0),
        ("A", "A", 1),
        ("A", "B", 0),
        ("ABCBDAB", "BDCABA", 4),  # Cormen et al.
        ("AGGTAB", "GXTXAYB", 4),
        ("ABCDEF", "ABCDEF", 6),
        ("AAAA", "AA", 2),
        ("XMJYAUZ", "MZJAWXU", 4),
    ]

    def check(self, func, a: str, b: str, expected: int) -> None:
        s = func(a, b)
        self.assertEqual(len(s), expected, f"{func.__name__}({a!r}, {b!r}) -> {s!r}")
        self.assertTrue(is_subsequence(s, a) and is_subsequence(s, b), s)

    def test_known_cases_all_versions(self) -> None:
        for name, func in ALGORITHMS.items():
            for a, b, expected in self.CASES:
                with self.subTest(version=name, a=a, b=b):
                    self.check(func, a, b, expected)

    def test_tema3_training_example(self) -> None:
        a = "ACCGGTCGAGTGCGCGGAAGCCGGCCGAA"
        b = "GTCGTTCGGAATGCCGTTGCTCTGTAAA"
        for func in (lcs_hirschberg, lcs_dynamic):
            self.check(func, a, b, 20)

    def test_against_brute_force_oracle(self) -> None:
        rng = random.Random(7)
        for _ in range(150):
            a = "".join(rng.choice("ACGT") for _ in range(rng.randint(0, 8)))
            b = "".join(rng.choice("ACGT") for _ in range(rng.randint(0, 8)))
            expected = brute_force_length(a, b)
            for func in ALGORITHMS.values():
                self.check(func, a, b, expected)

    def test_versions_agree_on_long_inputs(self) -> None:
        rng = random.Random(11)
        for size in (50, 300, 700):
            a = "".join(rng.choice("ACGT") for _ in range(size))
            b = "".join(rng.choice("ACGT") for _ in range(size + 13))
            self.assertEqual(len(lcs_hirschberg(a, b)), len(lcs_dynamic(a, b)))

    def test_recursive_matches_dynamic_on_small_inputs(self) -> None:
        rng = random.Random(3)
        for _ in range(40):
            a = "".join(rng.choice("AB") for _ in range(rng.randint(0, 11)))
            b = "".join(rng.choice("AB") for _ in range(rng.randint(0, 11)))
            self.assertEqual(len(lcs_recursive(a, b)), len(lcs_dynamic(a, b)))


if __name__ == "__main__":
    unittest.main()
