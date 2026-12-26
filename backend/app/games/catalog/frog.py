"""'Il salto della rana' (5 anni) – follow the arrows, one leaf at a time.

A first taste of coding: a row of arrows is a little program and the child
runs it, tapping the leaf where each hop lands. At first the arrow to follow
is highlighted; later the child has to keep the place alone.
"""
from __future__ import annotations

import random
from typing import Any

from ..base import AGE5_SECTION
from ..difficulty import ramp
from ._taps import TapListGame

SIZE = 3            # 3x3 leaves: the number keys 1-9 reach every one
MOVES = {"➡️": (0, 1), "⬅️": (0, -1), "⬇️": (1, 0), "⬆️": (-1, 0)}

# (hops, highlight the current arrow?), easiest first.
LADDER = {
    "hops1/guided": (1, True),
    "hops2/guided": (2, True),
    "hops3/guided": (3, True),
    "hops4/guided": (4, True),
    "hops5/guided": (5, True),
    "hops3/alone": (3, False),
    "hops4/alone": (4, False),
    "hops5/alone": (5, False),
    "hops6/alone": (6, False),
    "hops7/alone": (7, False),
}


def _walk(hops: int) -> tuple[int, list[str], list[int]]:
    """A random path that never lands twice on a leaf: start, arrows, leaves."""
    while True:                             # dead ends are common but cheap
        r, c = random.randrange(SIZE), random.randrange(SIZE)
        start, seen = r * SIZE + c, {(r, c)}
        arrows: list[str] = []
        leaves: list[int] = []
        while len(arrows) < hops:
            free = [
                (arrow, r + dr, c + dc)
                for arrow, (dr, dc) in MOVES.items()
                if 0 <= r + dr < SIZE and 0 <= c + dc < SIZE
                and (r + dr, c + dc) not in seen
            ]
            if not free:
                break
            arrow, r, c = random.choice(free)
            seen.add((r, c))
            arrows.append(arrow)
            leaves.append(r * SIZE + c)
        else:
            return start, arrows, leaves


class FrogGame(TapListGame):
    key = "frog"
    name = "Il salto della rana"
    icon = "🐸"
    color = "#58A868"
    kind = "steps"
    section = AGE5_SECTION

    def difficulty_buckets(self) -> dict[str, float]:
        return dict(zip(LADDER, ramp(len(LADDER), 0.0, 1.0)))

    def _one(self, bucket: str) -> dict[str, Any]:
        hops, guided = LADDER[bucket]
        start, arrows, leaves = _walk(hops)
        return {
            "kind": "steps", "size": SIZE, "start": start,
            "arrows": arrows, "guided": guided, "answer": leaves,
        }

    def tutorial(self) -> dict[str, Any]:
        return {
            "id": "t", "kind": "steps", "size": SIZE, "start": 0,
            "arrows": ["➡️", "⬇️"], "guided": True, "answer": [1, 4],
        }
