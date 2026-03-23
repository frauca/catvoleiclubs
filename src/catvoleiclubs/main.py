from __future__ import annotations

from catvoleiclubs.scraper import CLUB_PAGES_DIR, scrape_and_save_club_pages_sync


def main() -> None:
    """Run the application entry point."""
    saved_files = scrape_and_save_club_pages_sync()
    print(f"Saved {len(saved_files)} club pages to {CLUB_PAGES_DIR}")
