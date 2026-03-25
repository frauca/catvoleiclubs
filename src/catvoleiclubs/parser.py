from __future__ import annotations

import re
from html import unescape
from urllib.parse import parse_qs, urljoin, urlparse

from catvoleiclubs.exporter.distance import resolve_distance_from_map_url
from catvoleiclubs.model import Category, Club, KNOWN_AGES, Team


def _normalize_name(value: str) -> str:
    return " ".join(value.split())


def _normalize_text(value: str, *, upper: bool = False) -> str:
    value = unescape(value)
    value = re.sub(r"<br\s*/?>", " ", value, flags=re.IGNORECASE)
    value = re.sub(r"<[^>]+>", " ", value)
    value = _normalize_name(value)
    if upper:
        value = value.upper()
    return value


def _club_id_from_url(url: str) -> str:
    query = parse_qs(urlparse(url).query)
    return query.get("id", ["unknown"])[0]


def extract_clubs(html: str, base_url: str) -> list[Club]:
    anchors = re.finditer(
        r"<a[^>]*href=\"([^\"]+)\"[^>]*>(.*?)</a>",
        html,
        flags=re.IGNORECASE | re.DOTALL,
    )
    clubs: list[Club] = []
    seen: set[tuple[str, str]] = set()

    for anchor in anchors:
        raw_href = unescape(anchor.group(1)).strip()
        name = _normalize_text(anchor.group(2))
        href = urljoin(base_url, raw_href)
        href_lower = raw_href.lower()

        if not raw_href or not name:
            continue

        if "club.php" not in href_lower:
            continue

        key = (name.casefold(), href)
        if key in seen:
            continue

        seen.add(key)
        clubs.append(Club(id=_club_id_from_url(href), name=name, url=href))

    clubs.sort(key=lambda club: club.name.casefold())
    return clubs


def _extract_first_group(pattern: str, html: str) -> str | None:
    match = re.search(pattern, html, flags=re.IGNORECASE | re.DOTALL)
    if not match:
        return None

    value = _normalize_text(match.group(1))
    return value or None


def _extract_href_after_label(label: str, html: str) -> str | None:
    pattern = (
        rf'<div class="etiqueta_gris">\s*{re.escape(label)}\s*</div>.*?'
        rf'<a[^>]*href="([^"]+)"'
    )
    match = re.search(pattern, html, flags=re.IGNORECASE | re.DOTALL)
    if not match:
        return None

    href = unescape(match.group(1)).strip()
    if not href or href == "//":
        return None

    if href.startswith("//"):
        return f"https:{href}"

    return href


def _extract_text_after_label(label: str, html: str) -> str | None:
    pattern = (
        rf'<div class="etiqueta_gris">\s*{re.escape(label)}\s*</div>\s*'
        rf'<div class="etiqueta_negra">(.*?)</div>'
    )
    return _extract_first_group(pattern, html)


def _parse_category(text: str) -> Category:
    normalized = _normalize_text(text, upper=True)
    for age in KNOWN_AGES:
        suffix = f" {age}"
        if normalized.endswith(suffix) or normalized == age:
            division = normalized[: -len(suffix)].strip() or None
            return Category(text=normalized, division=division, age=age)

        prefix = f"{age} "
        if normalized.startswith(prefix):
            division = normalized[len(prefix) :].strip() or None
            return Category(text=normalized, division=division, age=age)

    return Category(text=normalized, division=normalized, age="SENIOR")


def _extract_teams(html: str, base_url: str) -> list[Team]:
    team_matches = re.finditer(
        r'<a href="(equipo\.php[^"]+)">\s*(.*?)\s*</a>\s*</b>\s*</td>\s*'
        r'<td>(.*?)</td>\s*<td>(.*?)</td>',
        html,
        flags=re.IGNORECASE | re.DOTALL,
    )

    teams: list[Team] = []
    for match in team_matches:
        raw_url, raw_name, raw_category, raw_season = match.groups()
        url = urljoin(base_url, unescape(raw_url))
        team_id = parse_qs(urlparse(url).query).get("id_equipo", ["unknown"])[0]
        teams.append(
            Team(
                id=team_id,
                name=_normalize_text(raw_name),
                url=url,
                category=_parse_category(raw_category),
                season=_normalize_text(raw_season),
            )
        )

    return teams


def extract_club_details(html: str, club: Club) -> Club:
    logo_url = _extract_first_group(r'<div class="logo">.*?<img src="([^"]+)"', html)
    if logo_url:
        logo_url = urljoin(club.url, logo_url)

    email = _extract_href_after_label("E-MAIL", html)
    if email and email.startswith("mailto:"):
        email = email.removeprefix("mailto:").strip() or None

    website = _extract_href_after_label("WEB", html)
    map_url = _extract_first_group(r'<iframe[^>]*id="mapa-google"[^>]*src="([^"]+)"', html)
    if map_url:
        map_url = urljoin(club.url, map_url)

    address_query = None
    coordinates = None
    distance_to_barcelona_km = None
    if map_url:
        distance_result = resolve_distance_from_map_url(map_url, club.name, club.id)
        address_query = distance_result.query_address
        coordinates = distance_result.coordinates
        distance_to_barcelona_km = distance_result.distance_km

    return Club(
        id=club.id,
        name=_extract_first_group(r'<h3 class="centrado">\s*(.*?)\s*</h3>', html) or club.name,
        url=club.url,
        logo_url=logo_url,
        phone=_extract_text_after_label("TELÃ‰FONO", html)
        or _extract_text_after_label("TELÃƒâ€°FONO", html),
        email=email,
        website=website,
        president=_extract_text_after_label("PRESIDENTE", html),
        pavilion=_extract_text_after_label("PABELLÃ“N", html)
        or _extract_text_after_label("PABELLÃƒâ€œN", html),
        map_url=map_url,
        address_query=address_query,
        coordinates=coordinates,
        distance_to_barcelona_km=distance_to_barcelona_km,
        teams=_extract_teams(html, club.url),
    )
