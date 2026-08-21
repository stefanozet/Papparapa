"""'Conta e abbina' – count the objects and pick the group of the same size.

Fully procedural and wordless: a group of objects is shown (e.g. 🍎🍎🍎) and
the child taps, among three groups, the one holding the *same amount*.

The ten levels are an explicit ladder (see ``LADDER``): first the groups grow
one object at a time (up to 3 → up to 6), then the symbols stop helping — each
option gets its own symbol, then symbols mix *inside* an option, then inside
the cue too — and on the last rungs the objects are spaced apart and the
groups reach 8, so a group can no longer be judged by how wide or how uniform
it looks and has to be counted for real.
"""
from __future__ import annotations

import random
from typing import Any

from ..base import ChoiceGame

# Single-codepoint emojis only, so a group is just its symbols concatenated
# (and tests can count objects with len()).
ITEMS = [
    "🍎", "🐟", "🔵", "⭐", "🎈", "🐤", "🌸",
    "🍪", "🐞", "🦆", "🌙", "🍋", "🐸", "🍇",
]

# Blank inserted between objects on the top levels. An EN SPACE is neither
# collapsed by HTML (a plain space would be) nor unbreakable (a non-breaking
# space would be, and a long group could no longer wrap inside its button),
# so the gap shows up and the group still lays out.
GAP = "\u2002"

# The ten levels, easiest first. ``max`` is how many objects a group can hold;
# ``symbols`` says how much help the symbols give:
#   "shared"        – the cue has its own symbol, every option shares another
#   "per_option"    – each option gets its own symbol as well
#   "mixed_options" – every option mixes two symbols
#   "mixed_all"     – the cue mixes two symbols too
# ``gaps`` spaces the objects out inside every group.
LADDER = [
    {"bucket": "3/shared",         "max": 3, "symbols": "shared",        "gaps": False},
    {"bucket": "4/shared",         "max": 4, "symbols": "shared",        "gaps": False},
    {"bucket": "5/shared",         "max": 5, "symbols": "shared",        "gaps": False},
    {"bucket": "6/shared",         "max": 6, "symbols": "shared",        "gaps": False},
    {"bucket": "6/per-option",     "max": 6, "symbols": "per_option",    "gaps": False},
    {"bucket": "7/per-option",     "max": 7, "symbols": "per_option",    "gaps": False},
    {"bucket": "7/mixed-options",  "max": 7, "symbols": "mixed_options", "gaps": False},
    {"bucket": "7/mixed-all",      "max": 7, "symbols": "mixed_all",     "gaps": False},
    {"bucket": "7/mixed-all+gaps", "max": 7, "symbols": "mixed_all",     "gaps": True},
    {"bucket": "8/mixed-all+gaps", "max": 8, "symbols": "mixed_all",     "gaps": True},
]

STEPS = {step["bucket"]: step for step in LADDER}


def _palette(pool: list[str], mixed: bool, n: int) -> list[str]:
    """Symbols one group is built from, *removed* from ``pool``.

    Drawing from a single shared pool is what keeps every group of a quiz on
    its own symbols: no option can be matched to the cue by looking.
    """
    return [pool.pop() for _ in range(2 if mixed and n > 1 else 1)]


def _group(palette: list[str], n: int) -> list[str]:
    """``n`` objects built from ``palette``, every symbol of it used at least once."""
    if n <= len(palette):
        items = palette[:n]
    else:
        items = palette + [random.choice(palette) for _ in range(n - len(palette))]
    random.shuffle(items)
    return items


def _spaced(items: list[str]) -> list[str]:
    """Blanks between some of the objects, never all of them — uneven gaps are
    what makes the group look like a different amount than it is."""
    if len(items) < 2:
        return list(items)
    gaps = [random.choice((0, 1, 1, 2)) for _ in items[1:]]
    if not any(gaps):                       # at least one gap, or nothing changed
        gaps[random.randrange(len(gaps))] = 1
    out = [items[0]]
    for gap, item in zip(gaps, items[1:]):
        out.extend([GAP] * gap)
        out.append(item)
    return out


class CountGame(ChoiceGame):
    key = "count"
    name = "Conta e abbina"
    icon = "🔢"
    color = "#E8A33D"

    def difficulty_buckets(self) -> dict[str, float]:
        # One bucket per rung, evenly spaced over [0, 1], so level L always
        # lands on LADDER[L - 1] (``target_difficulty(L)`` is (L - 1) / 9).
        last = len(LADDER) - 1
        return {step["bucket"]: round(i / last, 3) for i, step in enumerate(LADDER)}

    def _one(self, bucket: str) -> dict[str, Any]:
        step = STEPS[bucket]
        hi = step["max"]
        n = random.randint(1, hi)
        counts = [n] + random.sample([c for c in range(1, hi + 1) if c != n], 2)
        random.shuffle(counts)

        style = step["symbols"]
        pool = random.sample(ITEMS, len(ITEMS))     # shuffled; groups pop from it
        cue = _palette(pool, style == "mixed_all", n)
        if style == "shared":
            shared = _palette(pool, False, 1)
            palettes = [shared] * 3
        elif style == "per_option":
            palettes = [_palette(pool, False, 1) for _ in counts]
        else:                                       # mixed_options / mixed_all
            palettes = [_palette(pool, True, c) for c in counts]

        stimulus = _group(cue, n)
        options = [_group(p, c) for p, c in zip(palettes, counts)]
        if step["gaps"]:
            stimulus = _spaced(stimulus)
            options = [_spaced(o) for o in options]

        return {
            "kind": "choice",
            "stimulus": stimulus,
            "options": ["".join(o) for o in options],
            "answer": counts.index(n),
        }

    def tutorial(self) -> dict[str, Any]:
        return {
            "id": "t",
            "kind": "choice",
            "stimulus": ["🍎", "🍎"],
            "options": ["🐟", "🐟🐟", "🐟🐟🐟"],
            "answer": 1,
        }
