from __future__ import annotations

import asyncio

from playwright.async_api import Browser, BrowserContext, async_playwright

from catvoleiclubs.cache import CLUB_PAGES_DIR, ClubCache
from catvoleiclubs.model import Club
from catvoleiclubs.parser import extract_club_details, extract_clubs

SOURCE_URL = (
    "https://resultadosvoleibol.isquad.es/listado_clubs.php"
    "?seleccion=0&id=2423&id_ambito=0&id_territorial=17"
    "&id_superficie=1&iframe=0&id_categoria=163&id_competicion=563"
)


async def _build_context(browser: Browser) -> BrowserContext:
    return await browser.new_context(
        locale="es-ES",
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/123.0.0.0 Safari/537.36"
        ),
    )


async def _load_clubs(context: BrowserContext, cache: ClubCache) -> list[Club]:
    if not cache.should_refresh_listing() and cache.entries:
        return cache.get_cached_clubs()

    listing_page = await context.new_page()
    try:
        await listing_page.goto(SOURCE_URL, wait_until="domcontentloaded")
        await listing_page.wait_for_load_state("networkidle")
        clubs = extract_clubs(await listing_page.content(), SOURCE_URL)
        cache.mark_listing_downloaded(clubs)
        return clubs
    finally:
        await listing_page.close()


async def scrape_and_save_club_pages(*, headless: bool = True) -> list[Club]:
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=headless)
        context = await _build_context(browser)

        try:
            cache = ClubCache()
            clubs = await _load_clubs(context, cache)

            page = await context.new_page()
            detailed_clubs: list[Club] = []
            for club in clubs:
                path = cache.club_file_path(club)
                if cache.should_download(club, path):
                    await page.goto(club.url, wait_until="domcontentloaded")
                    await page.wait_for_load_state("networkidle")
                    html = await page.content()
                    cache.save_html(club, html)
                else:
                    html = cache.get_html(club)

                detailed_clubs.append(extract_club_details(html, club))

            cache.save()
            return detailed_clubs
        finally:
            await context.close()
            await browser.close()


def scrape_and_save_club_pages_sync(*, headless: bool = True) -> list[Club]:
    return asyncio.run(scrape_and_save_club_pages(headless=headless))
