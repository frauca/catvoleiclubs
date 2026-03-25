from __future__ import annotations

from catvoleiclubs.cache import CLUB_PAGES_DIR
from catvoleiclubs.exporter.cadet import write_cadet
from catvoleiclubs.exporter.juvenil import write_juvenil
from catvoleiclubs.scraper import scrape_and_save_club_pages_sync


def main() -> None:
    """Run the application entry point."""
    clubs = scrape_and_save_club_pages_sync()
    print(f"Saved {len(clubs)} club pages to {CLUB_PAGES_DIR}")
    cadet_files = write_cadet(clubs)
    juvenil_files = write_juvenil(clubs)
    print(f"Saved cadet outputs: csv={cadet_files.csv_file}, excel={cadet_files.excel_file}")
    print(f"Saved juvenil outputs: csv={juvenil_files.csv_file}, excel={juvenil_files.excel_file}")
