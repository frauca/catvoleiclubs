from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Team:
    id: str
    name: str
    url: str
    category: str | None = None
    season: str | None = None


@dataclass(frozen=True)
class Club:
    id: str
    name: str
    url: str
    logo_url: str | None = None
    phone: str | None = None
    email: str | None = None
    website: str | None = None
    president: str | None = None
    pavilion: str | None = None
    map_url: str | None = None
    address_query: str | None = None
    teams: list[Team] = field(default_factory=list)
