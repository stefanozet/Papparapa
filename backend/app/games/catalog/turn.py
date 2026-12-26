"""'Gira e rigira' (5 anni) – find the picture turned the same way as the cue.

Every option is the same picture, turned differently. Turns get finer (half,
quarter, eighth) and on the last rungs a mirrored copy joins in, the hardest
difference to notice at this age.
"""
from __future__ import annotations

import random
from typing import Any

from ..base import AGE5_SECTION, ChoiceGame
from ..difficulty import ramp

UPRIGHT = ["🏠", "🌲", "🍦", "👕", "🐘", "🍄", "🎈", "🐓"]
# Seen from the side and different upside down: their mirror image can't be
# mistaken for a turn of the picture itself.
SIDEWAYS = ["🐘", "🐌", "👟", "🦕", "🐪", "🚜", "🐓"]

# (degrees between turns, options, with the mirrored copy?), easiest first.
LADDER = {
    "180/opt2": (180, 2, False),
    "90/opt3": (90, 3, False),
    "90/opt4": (90, 4, False),
    "45/opt3": (45, 3, False),
    "45/opt4": (45, 4, False),
    "45/opt5": (45, 5, False),
    "45/opt6": (45, 6, False),
    "mirror/opt2": (90, 2, True),
    "mirror/opt3": (90, 3, True),
    "mirror/opt4": (90, 4, True),
}


class TurnGame(ChoiceGame):
    key = "turn"
    name = "Gira e rigira"
    icon = "🧭"
    color = "#4FA3A5"
    section = AGE5_SECTION

    def difficulty_buckets(self) -> dict[str, float]:
        return dict(zip(LADDER, ramp(len(LADDER), 0.0, 1.0)))

    def _one(self, bucket: str) -> dict[str, Any]:
        step, n, mirror = LADDER[bucket]
        picture = random.choice(SIDEWAYS if mirror else UPRIGHT)
        # A turn is (degrees, mirrored?).
        turns = [(deg, False) for deg in range(0, 360, step)]
        right = random.choice(turns)
        others = [t for t in turns if t != right]
        if mirror:
            options = [right, (right[0], True)] + random.sample(others, n - 2)
        else:
            options = [right] + random.sample(others, n - 1)
        random.shuffle(options)
        return {
            "kind": "choice",
            "stimulus": [picture],
            "options": [picture] * n,
            "stimulus_turn": list(right),
            "options_turn": [list(t) for t in options],
            "answer": options.index(right),
        }

    def tutorial(self) -> dict[str, Any]:
        return {
            "id": "t",
            "kind": "choice",
            "stimulus": ["🏠"],
            "options": ["🏠", "🏠"],
            "stimulus_turn": [180, False],
            "options_turn": [[0, False], [180, False]],
            "answer": 1,
        }
