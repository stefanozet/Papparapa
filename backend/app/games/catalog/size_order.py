"""'Dal più piccolo al più grande' (5 anni) – put the objects in size order.

The same object is shown in several sizes; the child taps them in the order
drawn by the row of empty slots, which grow (or shrink) from left to right.
"""
from __future__ import annotations

import random
from typing import Any

from ..base import AGE5_SECTION
from ..difficulty import ramp
from ._taps import TapListGame

OBJECTS = ["🐘", "🐻", "🌳", "🎈", "⭐", "🚗", "🐟", "🏠", "🍎", "🎁"]

SMALLEST = 1.0      # rem; the biggest (3.9) still fits a 96px button
WIDE, CLOSE = 0.95, 0.55   # rem between one size and the next

# (objects, step between sizes, direction), easiest first.
LADDER = {
    "n2/up": (2, WIDE, "up"),
    "n3/up": (3, WIDE, "up"),
    "n3/down": (3, WIDE, "down"),
    "n4/up": (4, WIDE, "up"),
    "n4/down": (4, WIDE, "down"),
    "n4-close/up": (4, CLOSE, "up"),
    "n4-close/down": (4, CLOSE, "down"),
    "n5-close/up": (5, CLOSE, "up"),
    "n5-close/down": (5, CLOSE, "down"),
    "n6-close/up": (6, CLOSE, "up"),
}


def _activity(glyph: str, sizes: list[float], direction: str) -> dict[str, Any]:
    order = sorted(range(len(sizes)), key=sizes.__getitem__, reverse=direction == "down")
    return {
        "kind": "order",
        "items": [{"glyph": glyph, "size": s} for s in sizes],
        "answer": order,
    }


class SizeOrderGame(TapListGame):
    key = "size"
    name = "Dal più piccolo al più grande"
    icon = "🐘"
    color = "#4C9BD6"
    kind = "order"
    section = AGE5_SECTION

    def difficulty_buckets(self) -> dict[str, float]:
        return dict(zip(LADDER, ramp(len(LADDER), 0.0, 1.0)))

    def _one(self, bucket: str) -> dict[str, Any]:
        n, step, direction = LADDER[bucket]
        sizes = [round(SMALLEST + step * i, 2) for i in range(n)]
        random.shuffle(sizes)
        return _activity(random.choice(OBJECTS), sizes, direction)

    def tutorial(self) -> dict[str, Any]:
        return {"id": "t", **_activity("🐘", [1.95, 1.0, 2.9], "up")}
