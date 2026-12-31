"""Recompute every answer that can be computed and compare it with the key. Run: python tools/check_answers.py

The keys of this suite were written by hand from the puzzles; this check is the proof that the
numbers are right. It prints nothing and exits 0 when all agree.
"""

from __future__ import annotations

import datetime
import json
import math
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def key(n: int) -> str:
    return json.loads((ROOT / "key" / f"case_{n:02d}.json").read_text(encoding="utf-8"))["answer"]


def main() -> None:
    expected: dict[int, str] = {}
    expected[1] = str((240 - 200) // 2)  # notebook and pen, in cents
    expected[2] = str(30 - 2)  # algae: 4 patches is two doublings ahead
    expected[3] = datetime.date(2029, 3, 1).strftime("%A")  # 1 March 2028 is a Wednesday
    assert datetime.date(2028, 3, 1).strftime("%A") == "Wednesday"
    outcomes = [(a, b) for a in range(1, 7) for b in range(1, 7) if 6 in (a, b)]
    expected[4] = str(Fraction(sum(1 for a, b in outcomes if a + b >= 8), len(outcomes)))
    expected[5] = str(math.factorial(3))  # 4 people around a round table
    expected[6] = str("strawberry raspberry".count("r"))
    arrive = (
        datetime.datetime(2026, 3, 3, 22, 30)
        - datetime.timedelta(hours=9)
        + datetime.timedelta(hours=11, minutes=15)
        - datetime.timedelta(hours=8)
    )
    expected[11] = arrive.strftime("%H:%M")
    expected[12] = str(4 // 2 * 18)  # 4 g of H2 is 2 mol, so 2 mol of water, 18 g each
    expected[15] = str(30 * 3 * 120 // 12)
    ash = datetime.date(2025, 4, 20) - datetime.timedelta(days=46)
    expected[16] = f"{ash:%B} {ash.day}"
    expected[17] = str((datetime.date(2024, 3, 15) - datetime.date(2024, 1, 15)).days)
    expected[18] = str(round(1000 * 1.1**3 / 2 * 1.1**2))
    expected[20] = str(round(math.sqrt(2 * 10 * 20)))
    # knights and knaves: a person is a knight (1) when what they say is true
    solutions = [
        (a, b) for a in (0, 1) for b in (0, 1) if a == int(b == 0) and b == int(a == b)
    ]
    assert solutions == [(1, 0)]
    expected[19] = "knight knave"
    for n, want in expected.items():
        assert key(n) == want, (n, key(n), want)


if __name__ == "__main__":
    main()
