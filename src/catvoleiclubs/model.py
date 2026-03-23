from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Club:
    name: str
    url: str
