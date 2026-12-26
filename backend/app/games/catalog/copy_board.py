"""'Copia il disegno' (5 anni) – rebuild the model on an empty board.

A small board shows some objects; the child gets them one at a time and taps
the cell where each belongs. Identical objects can go in any free cell of the
model; different ones have to go each in its own place.

The board stops at 3x3 so the number keys 1-9 reach every cell.
"""
from __future__ import annotations

import random
from typing import Any

from ..base import AGE5_SECTION, Game
from ..difficulty import ramp

OBJECTS = ["🌸", "🐸", "⭐", "🚗", "🍎", "🐟", "🎈", "🦋", "🍄", "🐞"]

# (board side, objects, all different?), easiest first.
LADDER = {
    "2x2/n1": (2, 1, False),
    "2x2/n2/same": (2, 2, False),
    "2x2/n2/mixed": (2, 2, True),
    "3x3/n2/same": (3, 2, False),
    "3x3/n2/mixed": (3, 2, True),
    "3x3/n3/same": (3, 3, False),
    "3x3/n3/mixed": (3, 3, True),
    "3x3/n4/mixed": (3, 4, True),
    "3x3/n5/mixed": (3, 5, True),
    "3x3/n6/mixed": (3, 6, True),
}


class CopyBoardGame(Game):
    key = "copy"
    name = "Copia il disegno"
    icon = "🧱"
    color = "#D9694F"
    kind = "copy"
    section = AGE5_SECTION
    calibrated = True       # each board is rebuilt right or wrong

    def difficulty_buckets(self) -> dict[str, float]:
        return dict(zip(LADDER, ramp(len(LADDER), 0.0, 1.0)))

    def _one(self, bucket: str) -> dict[str, Any]:
        size, n, mixed = LADDER[bucket]
        tokens = random.sample(OBJECTS, n) if mixed else [random.choice(OBJECTS)] * n
        model: list[str | None] = [None] * (size * size)
        for cell, token in zip(random.sample(range(size * size), n), tokens):
            model[cell] = token
        return {"kind": "copy", "size": size, "model": model, "tokens": tokens}

    def tutorial(self) -> dict[str, Any]:
        return {
            "id": "t",
            "kind": "copy",
            "size": 2,
            "model": ["🌸", None, None, "🐸"],
            "tokens": ["🌸", "🐸"],
        }

    def validate(self, activity: dict[str, Any], answer: Any) -> bool:
        """Every token on a cell of the model showing it, no cell used twice."""
        try:
            cells = [int(c) for c in answer]
            model, tokens = activity["model"], activity["tokens"]
            return (
                len(cells) == len(tokens)
                and len(set(cells)) == len(cells)
                and all(0 <= c < len(model) for c in cells)
                and all(model[c] == t for c, t in zip(cells, tokens))
            )
        except (TypeError, ValueError, KeyError):
            return False
