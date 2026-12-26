"""Shared option picking for the games that match a disguised picture.

Pictures are grouped in families: distractors from the same family (near) are
the confusable ones, distractors from different families (far) are easy to
tell apart.
"""
from __future__ import annotations

import random


def pick_options(families: list[list[str]], n: int, near: bool) -> tuple[list[str], int]:
    """``n`` shuffled pictures and the index of the right one.

    Near options all come from one family; far options come from ``n``
    different families, one each.
    """
    if near:
        options = random.sample(random.choice(families), n)
    else:
        options = [random.choice(f) for f in random.sample(families, n)]
    return options, random.randrange(n)
