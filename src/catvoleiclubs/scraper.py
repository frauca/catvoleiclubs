from __future__ import annotations

import asyncio
import re
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from playwright.async_api import Browser, BrowserContext, async_playwright

from catvoleiclubs.cache import ClubCache
from catvoleiclubs.parser import _extract_clubs

SOURCE_URL = (
    "https://resultadosvoleibol.isquad.es/listado_clubs.php"
    "?seleccion=0&id=2423&id_ambito=0&id_territorial=17"
    "&id_superficie=1&iframe=0&id_categoria=163&id_competicion=563"
)
OUTPUT_DIR = Path("output")
CLUB_PAGES_DIR = OUTPUT_DIR / "clubs"
CACHE_FILE = OUTPUT_DIR / "clubs_cache.json"
def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.casefold()).strip("-")
    return slug or "club"


def _club_id_from_url(url: str) -> str:
    query = parse_qs(urlparse(url).query)
    return query.get("id", ["unknown"])[0]


async def _build_context(browser: Browser) -> BrowserContext:
    return await browser.new_context(
        locale="es-ES",
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/123.0.0.0 Safari/537.36"
        ),
    )


async def scrape_and_save_club_pages(*, headless: bool = True) -> list[Path]:
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=headless)
        context = await _build_context(browser)

        try:
            cache = ClubCache(CACHE_FILE)
            listing_page = await context.new_page()
            await listing_page.goto(SOURCE_URL, wait_until="domcontentloaded")
            await listing_page.wait_for_load_state("networkidle")
            clubs = await _extract_clubs(listing_page)

            CLUB_PAGES_DIR.mkdir(parents=True, exist_ok=True)

            saved_files: list[Path] = []
            page = await context.new_page()
            for club in clubs:
                club_id = _club_id_from_url(club.url)
                filename = f"{club_id}-{_slugify(club.name)}.html"
                path = CLUB_PAGES_DIR / filename

                if cache.should_download(club, path):
                    await page.goto(club.url, wait_until="domcontentloaded")
                    await page.wait_for_load_state("networkidle")
                    path.write_text(await page.content(), encoding="utf-8")
                    cache.mark_downloaded(club, path)

                saved_files.append(path)

            cache.save()
            return saved_files
        finally:
            await context.close()
            await browser.close()


def scrape_and_save_club_pages_sync(*, headless: bool = True) -> list[Path]:
    return asyncio.run(scrape_and_save_club_pages(headless=headless))
