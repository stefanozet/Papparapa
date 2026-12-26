"""'Nelle ceste' (5 anni) – sort the objects by category.

Objects arrive one at a time and the child taps the basket they belong to;
two examples on each basket show what it holds. Later rungs use sibling
categories (sea, farm and sky animals), which are harder to keep apart.
"""
from __future__ import annotations

import random
from typing import Any

from ..base import AGE5_SECTION
from ..difficulty import ramp
from ._taps import TapListGame

FAR = [
    ["🐶", "🐱", "🐰", "🐻", "🐷", "🐸"],          # animals
    ["🍎", "🍌", "🍓", "🍉", "🍐", "🍊"],          # fruit
    ["🚗", "🚌", "🚑", "🚜", "🚓", "🚚"],          # vehicles
    ["👕", "👖", "🧦", "🧢", "🧤", "🧣"],          # clothes
    ["🎺", "🎸", "🥁", "🎻", "🎹", "🎷"],          # instruments
]

NEAR = [
    [                                               # animals: sea, farm, sky
        ["🐟", "🐙", "🐳", "🦀", "🐬", "🦈"],
        ["🐄", "🐖", "🐑", "🐎", "🐐", "🐇"],
        ["🦅", "🦉", "🦜", "🦇", "🦋", "🐝"],
    ],
    [                                               # vehicles: road, water, air
        ["🚗", "🚌", "🚑", "🚜", "🚓", "🚚"],
        ["⛵", "🚤", "🛶", "🚢", "⛴️", "🛳️"],
        ["🚁", "🚀", "✈️", "🛩️", "🛸", "🪂"],
    ],
    [                                               # food: fruit, vegetables, sweets
        ["🍎", "🍌", "🍓", "🍉", "🍐", "🍊"],
        ["🥕", "🥦", "🌽", "🥬", "🧅", "🥔"],
        ["🍭", "🍩", "🍪", "🍰", "🧁", "🍫"],
    ],
]

# (baskets, objects to sort, categories), easiest first.
LADDER = {
    "b2/i3/far": (2, 3, "far"),
    "b2/i4/far": (2, 4, "far"),
    "b3/i4/far": (3, 4, "far"),
    "b3/i5/far": (3, 5, "far"),
    "b4/i5/far": (4, 5, "far"),
    "b2/i3/near": (2, 3, "near"),
    "b2/i4/near": (2, 4, "near"),
    "b3/i4/near": (3, 4, "near"),
    "b3/i5/near": (3, 5, "near"),
    "b3/i6/near": (3, 6, "near"),
}

EXAMPLES = 2        # objects printed on each basket, never handed out to sort


class BasketsGame(TapListGame):
    key = "baskets"
    name = "Nelle ceste"
    icon = "🧺"
    color = "#C98A4B"
    kind = "sort"
    section = AGE5_SECTION

    def difficulty_buckets(self) -> dict[str, float]:
        return dict(zip(LADDER, ramp(len(LADDER), 0.0, 1.0)))

    def _one(self, bucket: str) -> dict[str, Any]:
        n_baskets, n_items, proximity = LADDER[bucket]
        pool = random.choice(NEAR) if proximity == "near" else FAR
        # Each category is shuffled, then split into examples and objects.
        categories = [random.sample(c, len(c)) for c in random.sample(pool, n_baskets)]

        # Every basket receives at least one object, the rest is random.
        answer = list(range(n_baskets))
        answer += [random.randrange(n_baskets) for _ in range(n_items - n_baskets)]
        random.shuffle(answer)
        supply = [iter(c[EXAMPLES:]) for c in categories]
        return {
            "kind": "sort",
            "baskets": [c[:EXAMPLES] for c in categories],
            "items": [next(supply[b]) for b in answer],
            "answer": answer,
        }

    def tutorial(self) -> dict[str, Any]:
        return {
            "id": "t",
            "kind": "sort",
            "baskets": [["🐶", "🐱"], ["🍎", "🍌"]],
            "items": ["🍓", "🐰"],
            "answer": [1, 0],
        }
