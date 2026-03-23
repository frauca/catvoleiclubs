from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from catvoleiclubs.model import Club

CACHE_MAX_AGE = timedelta(days=365)
LISTING_CACHE_MAX_AGE = timedelta(days=30)
OUTPUT_DIR = Path("output")
CLUB_PAGES_DIR = OUTPUT_DIR / "clubs"
CACHE_FILE = OUTPUT_DIR / "clubs_cache.json"


@dataclass
class CacheEntry:
    id: str
    name: str
    url: str
    file_path: str
    last_downloaded: str | None = None


class ClubCache:
    def __init__(self, cache_file: Path = CACHE_FILE, club_pages_dir: Path = CLUB_PAGES_DIR) -> None:
        self.cache_file = cache_file
        self.club_pages_dir = club_pages_dir
        self.listing_last_downloaded: str | None = None
        self.entries = self._load()

    def _slugify(self, value: str) -> str:
        slug = re.sub(r"[^a-z0-9]+", "-", value.casefold()).strip("-")
        return slug or "club"

    def club_file_path(self, club: Club) -> Path:
        filename = f"{club.id}-{self._slugify(club.name)}.html"
        return self.club_pages_dir / filename

    def _club_id_from_url(self, url: str) -> str:
        query = parse_qs(urlparse(url).query)
        return query.get("id", ["unknown"])[0]

    def _load(self) -> dict[str, CacheEntry]:
        if not self.cache_file.exists():
            return {}

        raw_payload = json.loads(self.cache_file.read_text(encoding="utf-8"))
        if isinstance(raw_payload, list):
            raw_entries = raw_payload
        else:
            self.listing_last_downloaded = raw_payload.get("listing_last_downloaded")
            raw_entries = raw_payload.get("clubs", [])
        return {
            raw_entry["url"]: CacheEntry(
                id=raw_entry.get("id", self._club_id_from_url(raw_entry["url"])),
                name=raw_entry["name"],
                url=raw_entry["url"],
                file_path=raw_entry.get("file_path", ""),
                last_downloaded=raw_entry.get("last_downloaded"),
            )
            for raw_entry in raw_entries
        }

    def save(self) -> None:
        self.cache_file.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "listing_last_downloaded": self.listing_last_downloaded,
            "clubs": [
                asdict(entry)
                for entry in sorted(self.entries.values(), key=lambda entry: entry.name.casefold())
            ],
        }
        self.cache_file.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def get_cached_clubs(self) -> list[Club]:
        clubs = [
            Club(
                id=entry.id,
                name=entry.name,
                url=entry.url,
            )
            for entry in self.entries.values()
        ]
        clubs.sort(key=lambda club: club.name.casefold())
        return clubs

    def should_refresh_listing(self) -> bool:
        if self.listing_last_downloaded is None:
            return True

        downloaded_at = datetime.fromisoformat(self.listing_last_downloaded)
        return datetime.now(UTC) - downloaded_at >= LISTING_CACHE_MAX_AGE

    def mark_listing_downloaded(self, clubs: list[Club]) -> None:
        self.listing_last_downloaded = datetime.now(UTC).isoformat()
        for club in clubs:
            self.register_club(club)

    def register_club(self, club: Club, file_path: Path | None = None) -> CacheEntry:
        entry = self.entries.get(club.url)
        if entry is None:
            entry = CacheEntry(
                id=club.id,
                name=club.name,
                url=club.url,
                file_path=str(file_path) if file_path is not None else "",
            )
            self.entries[club.url] = entry
        else:
            entry.id = club.id
            entry.name = club.name
            if file_path is not None:
                entry.file_path = str(file_path)

        return entry

    def should_download(self, club: Club, file_path: Path) -> bool:
        entry = self.register_club(club, file_path)
        if entry.last_downloaded is None:
            return True

        downloaded_at = datetime.fromisoformat(entry.last_downloaded)
        is_stale = datetime.now(UTC) - downloaded_at >= CACHE_MAX_AGE
        return is_stale or not file_path.exists()

    def mark_downloaded(self, club: Club, file_path: Path) -> None:
        entry = self.register_club(club, file_path)
        entry.last_downloaded = datetime.now(UTC).isoformat()

    def get_html(self, club: Club) -> str:
        return self.club_file_path(club).read_text(encoding="utf-8")

    def save_html(self, club: Club, html: str) -> Path:
        self.club_pages_dir.mkdir(parents=True, exist_ok=True)
        file_path = self.club_file_path(club)
        file_path.write_text(html, encoding="utf-8")
        self.mark_downloaded(club, file_path)
        return file_path
