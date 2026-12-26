"""'Il coccodrillo affamato' (5 anni) – tap the group with the most objects.

The hungry crocodile 🐊 always wants the biggest group. Unlike "Conta e
abbina" no exact count is needed at first: a big gap can be seen at a glance,
and only the later rungs (one object of difference) call for counting.
"""
from __future__ import annotations

import random
from typing import Any

from ..base import AGE5_SECTION, ChoiceGame
from ..difficulty import ramp

FOODS = ["🍎", "🐟", "🍪", "🍓", "🍌", "🍇", "🍕", "🍩"]

# Easiest first. ``max`` caps a group, ``gap`` is how far the runner-up is
# from the biggest group, ``mixed`` gives each group its own food.
LADDER = {
    "5/gap3/opt2": {"max": 5, "gap": 3, "options": 2, "mixed": False},
    "5/gap2/opt2": {"max": 5, "gap": 2, "options": 2, "mixed": False},
    "5/gap1/opt2": {"max": 5, "gap": 1, "options": 2, "mixed": False},
    "6/gap2/opt3": {"max": 6, "gap": 2, "options": 3, "mixed": False},
    "6/gap1/opt3": {"max": 6, "gap": 1, "options": 3, "mixed": False},
    "7/gap1/opt3": {"max": 7, "gap": 1, "options": 3, "mixed": False},
    "7/gap1/opt3/mixed": {"max": 7, "gap": 1, "options": 3, "mixed": True},
    "8/gap1/opt3/mixed": {"max": 8, "gap": 1, "options": 3, "mixed": True},
    "8/gap1/opt4/mixed": {"max": 8, "gap": 1, "options": 4, "mixed": True},
    "9/gap1/opt4/mixed": {"max": 9, "gap": 1, "options": 4, "mixed": True},
}


class MoreGame(ChoiceGame):
    key = "more"
    name = "Il coccodrillo affamato"
    icon = "🐊"
    color = "#5FA55A"
    section = AGE5_SECTION

    def difficulty_buckets(self) -> dict[str, float]:
        return dict(zip(LADDER, ramp(len(LADDER), 0.0, 1.0)))

    def _one(self, bucket: str) -> dict[str, Any]:
        step = LADDER[bucket]
        n = step["options"]
        # The runner-up sits exactly ``gap`` below the biggest group; the
        # others are smaller still, all different from each other.
        most = random.randint(step["gap"] + n - 1, step["max"])
        second = most - step["gap"]
        counts = [most, second] + random.sample(range(1, second), n - 2)
        random.shuffle(counts)
        foods = random.sample(FOODS, n) if step["mixed"] else [random.choice(FOODS)] * n
        return {
            "kind": "choice",
            "stimulus": ["🐊"],
            "options": [food * count for food, count in zip(foods, counts)],
            "answer": counts.index(most),
        }

    def tutorial(self) -> dict[str, Any]:
        return {
            "id": "t",
            "kind": "choice",
            "stimulus": ["🐊"],
            "options": ["🐟", "🐟🐟🐟🐟"],
            "answer": 1,
        }
