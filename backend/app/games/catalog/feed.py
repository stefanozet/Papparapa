"""'La merenda' (5 anni) – give each animal exactly one piece of food.

Instead of picking an answer the child *builds* the quantity: ➕ adds a piece,
➖ takes one away, 👍 serves. One-to-one matching solves the first rungs, where
food and animals line up; later the food sits in a narrower tray and some
pieces are already there, too few or too many.
"""
from __future__ import annotations

import random
from typing import Any

from ..base import AGE5_SECTION, Game
from ..difficulty import ramp

MEALS = [
    ("🐰", "🥕"), ("🐵", "🍌"), ("🐶", "🦴"), ("🐭", "🧀"),
    ("🐻", "🍯"), ("🐱", "🐟"), ("🐔", "🌽"),
]

COLUMNS = 5         # animals per row
NARROW = 3          # food per row once the two groups stop lining up
MAX_FOOD = 12       # the tray holds no more than this

# (fewest and most animals, food already there, food per row), easiest first.
LADDER = {
    "3/empty": (1, 3, "none", COLUMNS),
    "4/empty": (2, 4, "none", COLUMNS),
    "5/empty": (3, 5, "none", COLUMNS),
    "5/some": (3, 5, "few", COLUMNS),
    "5/empty/tray": (3, 5, "none", NARROW),
    "6/empty/tray": (4, 6, "none", NARROW),
    "7/some/tray": (4, 7, "few", NARROW),
    "7/extra/tray": (4, 7, "many", NARROW),
    "8/any/tray": (6, 8, "any", NARROW),
    "10/any/tray": (8, 10, "any", NARROW),
}


class FeedGame(Game):
    key = "feed"
    name = "La merenda"
    icon = "🥕"
    color = "#E58A3C"
    kind = "feed"
    section = AGE5_SECTION
    calibrated = True

    def difficulty_buckets(self) -> dict[str, float]:
        return dict(zip(LADDER, ramp(len(LADDER), 0.0, 1.0)))

    def _one(self, bucket: str) -> dict[str, Any]:
        lo, hi, start, columns = LADDER[bucket]
        animal, food = random.choice(MEALS)
        count = random.randint(lo, hi)
        if start == "any":
            start = random.choice(("few", "many"))
        given = {
            "none": 0,
            "few": random.randint(1, count - 1) if count > 1 else 0,
            "many": count + random.randint(1, 2),
        }[start]
        return {
            "kind": "feed", "animal": animal, "food": food, "count": count,
            "given": given, "columns": columns, "max_food": MAX_FOOD,
        }

    def tutorial(self) -> dict[str, Any]:
        return {
            "id": "t", "kind": "feed", "animal": "🐰", "food": "🥕", "count": 2,
            "given": 0, "columns": COLUMNS, "max_food": MAX_FOOD,
        }

    def validate(self, activity: dict[str, Any], answer: Any) -> bool:
        try:
            return int(answer) == int(activity["count"])
        except (TypeError, ValueError, KeyError):
            return False
