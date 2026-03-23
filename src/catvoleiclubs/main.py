from __future__ import annotations

from catvoleiclubs.cache import CLUB_PAGES_DIR
from catvoleiclubs.exporter.cadet import write_cadet
from catvoleiclubs.scraper import scrape_and_save_club_pages_sync


def main() -> None:
    """Run the application entry point."""
    clubs = scrape_and_save_club_pages_sync()
    print(f"Saved {len(clubs)} club pages to {CLUB_PAGES_DIR}")
    export_files = write_cadet(clubs)
    print(f"Saved outputs: csv={export_files.csv_file}, excel={export_files.excel_file}")
