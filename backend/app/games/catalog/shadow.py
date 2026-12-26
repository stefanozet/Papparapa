"""'Di chi è l'ombra?' (5 anni) – match a picture with its shadow.

First the cue is a black shadow and the options are in colour; then it flips:
the cue is in colour and the child tells the shadows apart by outline alone.
The shadow is the same emoji painted black by the frontend, so it always
matches the picture whatever emoji font the device uses.
"""
from __future__ import annotations

from typing import Any

from ..base import AGE5_SECTION, ChoiceGame
from ..difficulty import ramp
from ._pictures import pick_options

# Only pictures with a telling outline: round faces and balls all cast the
# same shadow.
FAMILIES = [
    ["🐘", "🐄", "🐎", "🐖", "🐑", "🐪", "🐕"],
    ["🚗", "🚌", "🚜", "🚲", "🛵", "🚒"],
    ["🍌", "🍐", "🍓", "🍍", "🍒", "🍇"],
    ["🐟", "🐙", "🦀", "🐬", "🐳", "🦐"],
    ["🔑", "🎸", "⚓", "🔨", "☂️", "👑"],
]
# The families whose members really look alike, for the "near" rungs.
NEAR = FAMILIES[:3]

# (cue is the shadow?, distractors, options), easiest first.
LADDER = {
    "cue/far/opt2": ("cue", "far", 2),
    "cue/far/opt3": ("cue", "far", 3),
    "cue/far/opt4": ("cue", "far", 4),
    "options/far/opt3": ("options", "far", 3),
    "options/far/opt4": ("options", "far", 4),
    "cue/near/opt3": ("cue", "near", 3),
    "cue/near/opt4": ("cue", "near", 4),
    "options/near/opt3": ("options", "near", 3),
    "options/near/opt4": ("options", "near", 4),
    "options/near/opt5": ("options", "near", 5),
}


class ShadowGame(ChoiceGame):
    key = "shadow"
    name = "Di chi è l'ombra?"
    icon = "🔦"
    color = "#6C63B5"
    section = AGE5_SECTION

    def difficulty_buckets(self) -> dict[str, float]:
        return dict(zip(LADDER, ramp(len(LADDER), 0.0, 1.0)))

    def _one(self, bucket: str) -> dict[str, Any]:
        side, proximity, n = LADDER[bucket]
        near = proximity == "near"
        options, answer = pick_options(NEAR if near else FAMILIES, n, near)
        return {
            "kind": "choice",
            "stimulus": [options[answer]],
            "options": options,
            "answer": answer,
            "stimulus_look" if side == "cue" else "options_look": "shadow",
        }

    def tutorial(self) -> dict[str, Any]:
        return {
            "id": "t",
            "kind": "choice",
            "stimulus": ["🐘"],
            "options": ["🍌", "🐘", "🚗"],
            "answer": 1,
            "stimulus_look": "shadow",
        }
