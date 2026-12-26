"""'Trova tutti' (5 anni) – tap every copy of the cue, and nothing else.

A board mixes copies of one or two cue pictures with other pictures. The order
of the taps doesn't matter; the board is done when every copy is found. It
stops at 3x3 so the number keys 1-9 reach every cell.
"""
from __future__ import annotations

import random
from typing import Any

from ..base import AGE5_SECTION, Game
from ..difficulty import ramp

FAMILIES = [
    ["🐶", "🐱", "🐰", "🦊", "🐻", "🐼", "🐯"],
    ["🍎", "🍐", "🍓", "🍉", "🍇", "🍋", "🍊"],
    ["🚗", "🚌", "🚜", "🚒", "🚓", "🚑"],
    ["💙", "💚", "💛", "🧡", "💜", "🤎"],
]

# (board side, copies to find, distractors, cue pictures), easiest first.
LADDER = {
    "2x2/find2/far": (2, 2, "far", 1),
    "3x3/find2/far": (3, 2, "far", 1),
    "3x3/find3/far": (3, 3, "far", 1),
    "3x3/find4/far": (3, 4, "far", 1),
    "3x3/find5/far": (3, 5, "far", 1),
    "3x3/find3/near": (3, 3, "near", 1),
    "3x3/find4/near": (3, 4, "near", 1),
    "3x3/find5/near": (3, 5, "near", 1),
    "3x3/find4/near/cues2": (3, 4, "near", 2),
    "3x3/find6/near/cues2": (3, 6, "near", 2),
}


class FindAllGame(Game):
    key = "findall"
    name = "Trova tutti"
    icon = "🎯"
    color = "#D65A7E"
    kind = "findall"
    section = AGE5_SECTION
    calibrated = True

    def difficulty_buckets(self) -> dict[str, float]:
        return dict(zip(LADDER, ramp(len(LADDER), 0.0, 1.0)))

    def _one(self, bucket: str) -> dict[str, Any]:
        side, copies, proximity, n_cues = LADDER[bucket]
        family = random.choice(FAMILIES)
        cues = random.sample(family, n_cues)
        if proximity == "near":
            others = [p for p in family if p not in cues]
        else:
            others = [p for f in FAMILIES if f is not family for p in f]
        # Copies are split evenly between the cues.
        board = [cues[i % n_cues] for i in range(copies)]
        board += random.choices(others, k=side * side - copies)
        random.shuffle(board)
        return {"kind": "findall", "cues": cues, "size": side, "board": board}

    def tutorial(self) -> dict[str, Any]:
        return {
            "id": "t",
            "kind": "findall",
            "cues": ["🐶"],
            "size": 2,
            "board": ["🐶", "🍎", "🚗", "🐶"],
        }

    def validate(self, activity: dict[str, Any], answer: Any) -> bool:
        """The tapped cells are all the copies, each tapped once."""
        try:
            wanted = [i for i, p in enumerate(activity["board"]) if p in activity["cues"]]
            return sorted(int(c) for c in answer) == wanted
        except (TypeError, ValueError, KeyError):
            return False
