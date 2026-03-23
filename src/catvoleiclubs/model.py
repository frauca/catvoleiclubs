from __future__ import annotations

from dataclasses import dataclass, field

KNOWN_AGES = (
    "SENIOR",
    "JUNIOR",
    "JUVENIL",
    "CADETE",
    "INFANTIL",
    "ALEVIN",
    "BENJAMIN",
    "PREBENJAMIN",
)

KNOWN_DIVISIONS = (
    "SUPERLLIGA",
    "SUPERLIGA",
    "SUPERLLIGA 2",
    "SUPERLIGA 2",
    "PRIMERA DIVISION",
    "SEGUNDA DIVISION",
    "TERCERA DIVISION",
    "CUARTA DIVISION",
    "AMATEUR SEGUNDA DIVISION",
    "PREFERENTE",
    "PREFERENT",
    "AMATEUR PRIMERA DIVISION",
    "PRIMERA DIVISION NACIONAL"

)


@dataclass(frozen=True)
class Category:
    text: str
    division: str | None = None
    age: str | None = None


@dataclass(frozen=True)
class Team:
    id: str
    name: str
    url: str
    category: Category | None = None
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
