"""'Nascondino' (5 anni) – remember *where* each animal is hiding.

The animals show up for a moment, then every cell is covered by a bush. The
child is asked for one animal at a time and taps the bush it hides behind.
"Memoria lampo" asks what was there; here the place is what counts.
"""
from __future__ import annotations

import random
from typing import Any

from ..base import AGE5_SECTION
from ..difficulty import ramp
from ._taps import TapListGame

ANIMALS = ["🐶", "🐱", "🐰", "🦊", "🐻", "🐼", "🐸", "🐵", "🐷", "🦁"]

# (board side, animals hiding, animals to find), easiest first.
LADDER = {
    "2x2/hide1/find1": (2, 1, 1),
    "2x2/hide2/find1": (2, 2, 1),
    "2x2/hide2/find2": (2, 2, 2),
    "2x2/hide3/find2": (2, 3, 2),
    "3x3/hide2/find2": (3, 2, 2),
    "3x3/hide3/find2": (3, 3, 2),
    "3x3/hide3/find3": (3, 3, 3),
    "3x3/hide4/find2": (3, 4, 2),
    "3x3/hide4/find3": (3, 4, 3),
    "3x3/hide5/find3": (3, 5, 3),
}


class HideGame(TapListGame):
    key = "hide"
    name = "Nascondino"
    icon = "🙈"
    color = "#8A6FC0"
    kind = "hide"
    section = AGE5_SECTION

    def difficulty_buckets(self) -> dict[str, float]:
        return dict(zip(LADDER, ramp(len(LADDER), 0.0, 1.0)))

    def _one(self, bucket: str) -> dict[str, Any]:
        side, hiding, asked = LADDER[bucket]
        board: list[str | None] = [None] * (side * side)
        cells = random.sample(range(side * side), hiding)
        for cell, animal in zip(cells, random.sample(ANIMALS, hiding)):
            board[cell] = animal
        answer = cells[:asked]              # already in random order
        return {
            "kind": "hide", "size": side, "board": board,
            "peek_ms": 1200 + 600 * hiding,
            "asked": [board[c] for c in answer], "answer": answer,
        }

    def tutorial(self) -> dict[str, Any]:
        return {
            "id": "t", "kind": "hide", "size": 2,
            "board": [None, "🐶", "🐱", None], "peek_ms": 2000,
            "asked": ["🐱"], "answer": [2],
        }
