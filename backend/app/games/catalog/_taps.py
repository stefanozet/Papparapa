"""Shared base for games answered with an ordered list of taps.

The activity carries the expected list as ``answer``; replaying it exactly is
a clean success/failure signal, so these games are ``calibrated``.
"""
from __future__ import annotations

from typing import Any

from ..base import Game


class TapListGame(Game):
    calibrated = True

    def validate(self, activity: dict[str, Any], answer: Any) -> bool:
        try:
            return [int(x) for x in answer] == list(activity["answer"])
        except (TypeError, ValueError, KeyError):
            return False
