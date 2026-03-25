from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

from catvoleiclubs.cache import OUTPUT_DIR

GOOGLE_DIRECTIONS_FILE = OUTPUT_DIR / "google_directions.json"


@dataclass(slots=True)
class DistanceResult:
    club_id: str | None
    original_url: str
    query_address: str | None
    searched_queries: list[str]
    coordinates: tuple[float, float] | None
    distance_km: float | None


def _normalize_url(url: str) -> str:
    return url.replace("\\u0026", "&").strip()


def _parse_coordinates(value: Any) -> tuple[float, float] | None:
    if not isinstance(value, dict):
        return None

    lat = value.get("lat")
    lng = value.get("lng")
    if lat is None or lng is None:
        return None

    try:
        return (float(lat), float(lng))
    except (TypeError, ValueError):
        return None


def _parse_distance_km(value: Any) -> float | None:
    if value is None:
        return None

    if isinstance(value, (int, float)):
        return float(value)

    if not isinstance(value, str):
        return None

    normalized = value.strip().lower().replace("km", "").strip()
    normalized = normalized.replace(",", ".")
    try:
        return float(normalized)
    except ValueError:
        return None


@lru_cache(maxsize=1)
def _google_directions_by_url() -> dict[str, dict[str, Any]]:
    if not GOOGLE_DIRECTIONS_FILE.exists():
        return {}

    items = json.loads(GOOGLE_DIRECTIONS_FILE.read_text(encoding="utf-8-sig"))
    if not isinstance(items, list):
        return {}

    directions: dict[str, dict[str, Any]] = {}
    for item in items:
        if not isinstance(item, dict):
            continue

        url = item.get("url")
        if not isinstance(url, str) or not url.strip():
            continue

        directions[_normalize_url(url)] = item

    return directions


def resolve_distance_from_map_url(
    map_url: str,
    club_name: str | None = None,
    club_id: str | None = None,
) -> DistanceResult:
    item = _google_directions_by_url().get(_normalize_url(map_url))
    if item is None:
        return DistanceResult(
            club_id=club_id,
            original_url=map_url,
            query_address=None,
            searched_queries=[],
            coordinates=None,
            distance_km=None,
        )

    return DistanceResult(
        club_id=club_id,
        original_url=map_url,
        query_address=item.get("adreça"),
        searched_queries=[],
        coordinates=_parse_coordinates(item.get("coordenades")),
        distance_km=_parse_distance_km(item.get("distancia_avinguda_roma_113")),
    )
