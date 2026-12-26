"""'Uno per fila' (5 anni) – a picture sudoku.

Every row and every column holds each picture exactly once. The empty cells
are filled one at a time, and each can always be worked out from its own row
and column alone: no guessing, and never two right answers.
"""
from __future__ import annotations

import random
from typing import Any

from ..base import AGE5_SECTION
from ..difficulty import ramp
from ._taps import TapListGame

SETS = [
    ["🐶", "🐱", "🐸", "🐤"],
    ["🍎", "🍌", "🍇", "🍊"],
    ["🔴", "🔵", "🟡", "🟢"],
    ["🚗", "🚜", "🚀", "⛵"],
]

# (board side, empty cells), easiest first.
LADDER = {
    "2x2/empty1": (2, 1),
    "3x3/empty1": (3, 1),
    "3x3/empty2": (3, 2),
    "3x3/empty3": (3, 3),
    "3x3/empty4": (3, 4),
    "4x4/empty2": (4, 2),
    "4x4/empty3": (4, 3),
    "4x4/empty4": (4, 4),
    "4x4/empty5": (4, 5),
    "4x4/empty6": (4, 6),
}


def _square(n: int) -> list[int]:
    """A shuffled Latin square, row by row."""
    rows, cols = random.sample(range(n), n), random.sample(range(n), n)
    return [(r + c) % n for r in rows for c in cols]


def candidates(grid: list[int | None], n: int, cell: int) -> set[int]:
    """What the row and the column of ``cell`` still allow there."""
    r, c = divmod(cell, n)
    seen = {grid[r * n + k] for k in range(n)} | {grid[k * n + c] for k in range(n)}
    return set(range(n)) - seen


def _holes(square: list[int], n: int, count: int) -> list[int]:
    """Cells to empty, in the order the child fills them back.

    They are dug one by one, each only if it can be read off its row and
    column at that moment; filling them back in reverse keeps that true.
    """
    while True:
        grid: list[int | None] = list(square)
        dug: list[int] = []
        for cell in random.sample(range(n * n), n * n):
            if len(dug) == count:
                break
            value, grid[cell] = grid[cell], None
            if len(candidates(grid, n, cell)) == 1:
                dug.append(cell)
            else:
                grid[cell] = value
        if len(dug) == count:
            return dug[::-1]


class LatinGame(TapListGame):
    key = "latin"
    name = "Uno per fila"
    icon = "🪟"
    color = "#5E83C9"
    kind = "latin"
    section = AGE5_SECTION

    def difficulty_buckets(self) -> dict[str, float]:
        return dict(zip(LADDER, ramp(len(LADDER), 0.0, 1.0)))

    def _one(self, bucket: str) -> dict[str, Any]:
        n, empty = LADDER[bucket]
        pictures = random.sample(random.choice(SETS), n)
        square = _square(n)
        holes = _holes(square, n, empty)
        return {
            "kind": "latin",
            "size": n,
            "options": pictures,
            "board": [None if i in holes else pictures[v] for i, v in enumerate(square)],
            "holes": holes,
            "answer": [square[h] for h in holes],
        }

    def tutorial(self) -> dict[str, Any]:
        return {
            "id": "t", "kind": "latin", "size": 2, "options": ["🐶", "🐱"],
            "board": ["🐶", "🐱", "🐱", None], "holes": [3], "answer": [0],
        }
