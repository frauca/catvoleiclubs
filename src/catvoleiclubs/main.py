from __future__ import annotations

from catvoleiclubs.cache import CLUB_PAGES_DIR
from catvoleiclubs.scraper import scrape_and_save_club_pages_sync


def main() -> None:
    """Run the application entry point."""
    clubs = scrape_and_save_club_pages_sync()
    print(f"Saved {len(clubs)} club pages to {CLUB_PAGES_DIR}")
