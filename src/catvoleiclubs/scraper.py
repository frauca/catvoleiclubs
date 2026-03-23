from __future__ import annotations

import asyncio
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import parse_qs, urljoin, urlparse

from playwright.async_api import Browser, BrowserContext, Page, async_playwright

SOURCE_URL = (
    "https://resultadosvoleibol.isquad.es/listado_clubs.php"
    "?seleccion=0&id=2423&id_ambito=0&id_territorial=17"
    "&id_superficie=1&iframe=0&id_categoria=163&id_competicion=563"
)
OUTPUT_DIR = Path("output")
CLUB_PAGES_DIR = OUTPUT_DIR / "clubs"


@dataclass(frozen=True)
class Club:
    name: str
    url: str


def _normalize_name(value: str) -> str:
    return " ".join(value.split())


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


async def _extract_clubs(page: Page) -> list[Club]:
    anchors: list[dict[str, str]] = await page.locator("a[href]").evaluate_all(
        """
        (elements) =>
            elements.map((element) => ({
                href: element.getAttribute("href") || "",
                text: (element.textContent || "").trim(),
            }))
        """
    )

    clubs: list[Club] = []
    seen: set[tuple[str, str]] = set()

    for anchor in anchors:
        raw_href = anchor["href"].strip()
        name = _normalize_name(anchor["text"])
        href = urljoin(page.url, raw_href)
        href_lower = raw_href.lower()

        if not raw_href or not name:
            continue

        if "club.php" not in href_lower:
            continue

        key = (name.casefold(), href)
        if key in seen:
            continue

        seen.add(key)
        clubs.append(Club(name=name, url=href))

    clubs.sort(key=lambda club: club.name.casefold())
    return clubs


async def scrape_and_save_club_pages(*, headless: bool = True) -> list[Path]:
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=headless)
        context = await _build_context(browser)

        try:
            listing_page = await context.new_page()
            await listing_page.goto(SOURCE_URL, wait_until="domcontentloaded")
            await listing_page.wait_for_load_state("networkidle")
            clubs = await _extract_clubs(listing_page)

            CLUB_PAGES_DIR.mkdir(parents=True, exist_ok=True)

            saved_files: list[Path] = []
            page = await context.new_page()
            for club in clubs:
                await page.goto(club.url, wait_until="domcontentloaded")
                await page.wait_for_load_state("networkidle")
                club_id = _club_id_from_url(club.url)
                filename = f"{club_id}-{_slugify(club.name)}.html"
                path = CLUB_PAGES_DIR / filename
                path.write_text(await page.content(), encoding="utf-8")
                saved_files.append(path)

            return saved_files
        finally:
            await context.close()
            await browser.close()


def scrape_and_save_club_pages_sync(*, headless: bool = True) -> list[Path]:
    return asyncio.run(scrape_and_save_club_pages(headless=headless))
