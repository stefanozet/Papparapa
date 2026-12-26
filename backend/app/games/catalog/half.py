"""'L'altra metà' (5 anni) – find the half that completes the picture.

Half a picture is shown; the options are the missing halves of several
pictures. Vertical cuts come first, horizontal ones (ears against chin) are
the last rungs. The halves are cut by the frontend out of the same emoji.
"""
from __future__ import annotations

from typing import Any

from ..base import AGE5_SECTION, ChoiceGame
from ..difficulty import ramp
from ._pictures import pick_options

FAMILIES = [
    ["🐶", "🐱", "🐰", "🦊", "🐻", "🐼", "🐯", "🐮", "🐷", "🐸"],
    ["🍎", "🍐", "🍓", "🍍", "🍉", "🍇", "🍋"],
    ["🚗", "🚌", "🚜", "🚒", "🚓", "🚑"],
    ["🦋", "🐞", "🐢", "🦀", "🐙", "🐳"],
    ["🏠", "🎁", "👑", "🎈", "🧸", "🎸"],
]
# The families whose members really look alike, for the "near" rungs.
NEAR = FAMILIES[:3]

# (cut, distractors, options), easiest first.
LADDER = {
    "side/far/opt2": ("side", "far", 2),
    "side/far/opt3": ("side", "far", 3),
    "side/far/opt4": ("side", "far", 4),
    "side/far/opt5": ("side", "far", 5),
    "side/near/opt3": ("side", "near", 3),
    "side/near/opt4": ("side", "near", 4),
    "side/near/opt5": ("side", "near", 5),
    "side/near/opt6": ("side", "near", 6),
    "top/near/opt4": ("top", "near", 4),
    "top/near/opt5": ("top", "near", 5),
}

LOOKS = {"side": ("half-left", "half-right"), "top": ("half-top", "half-bottom")}


class HalfGame(ChoiceGame):
    key = "half"
    name = "L'altra metà"
    icon = "🌓"
    color = "#E07A9B"
    section = AGE5_SECTION

    def difficulty_buckets(self) -> dict[str, float]:
        return dict(zip(LADDER, ramp(len(LADDER), 0.0, 1.0)))

    def _one(self, bucket: str) -> dict[str, Any]:
        cut, proximity, n = LADDER[bucket]
        near = proximity == "near"
        options, answer = pick_options(NEAR if near else FAMILIES, n, near)
        shown, missing = LOOKS[cut]
        return {
            "kind": "choice",
            "stimulus": [options[answer]],
            "options": options,
            "answer": answer,
            "stimulus_look": shown,
            "options_look": missing,
        }

    def tutorial(self) -> dict[str, Any]:
        return {
            "id": "t",
            "kind": "choice",
            "stimulus": ["🐶"],
            "options": ["🍓", "🐶", "🚗"],
            "answer": 1,
            "stimulus_look": "half-left",
            "options_look": "half-right",
        }
