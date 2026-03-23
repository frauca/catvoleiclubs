from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

from catvoleiclubs.model import Club

CACHE_MAX_AGE = timedelta(days=365)


@dataclass
class CacheEntry:
    name: str
    url: str
    file_path: str
    last_downloaded: str | None = None


class ClubCache:
    def __init__(self, cache_file: Path) -> None:
        self.cache_file = cache_file
        self.entries = self._load()

    def _load(self) -> dict[str, CacheEntry]:
        if not self.cache_file.exists():
            return {}

        raw_entries = json.loads(self.cache_file.read_text(encoding="utf-8"))
        return {
            raw_entry["url"]: CacheEntry(**raw_entry)
            for raw_entry in raw_entries
        }

    def save(self) -> None:
        self.cache_file.parent.mkdir(parents=True, exist_ok=True)
        payload = [
            asdict(entry)
            for entry in sorted(self.entries.values(), key=lambda entry: entry.name.casefold())
        ]
        self.cache_file.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def register_club(self, club: Club, file_path: Path) -> CacheEntry:
        entry = self.entries.get(club.url)
        if entry is None:
            entry = CacheEntry(
                name=club.name,
                url=club.url,
                file_path=str(file_path),
            )
            self.entries[club.url] = entry
        else:
            entry.name = club.name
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
