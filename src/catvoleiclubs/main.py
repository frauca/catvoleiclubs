from __future__ import annotations

import json

from catvoleiclubs.scraper import clubs_as_dicts, fetch_clubs_sync


def main() -> None:
    """Run the application entry point."""
    clubs = fetch_clubs_sync()
    print(json.dumps(clubs_as_dicts(clubs), indent=2, ensure_ascii=False))
