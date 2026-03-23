from __future__ import annotations

import asyncio
from dataclasses import asdict, dataclass
from typing import Iterable
from urllib.parse import urljoin

from playwright.async_api import Browser, BrowserContext, Page, async_playwright

SOURCE_URL = (
    "https://resultadosvoleibol.isquad.es/listado_clubs.php"
    "?seleccion=0&id=2423&id_ambito=0&id_territorial=17"
    "&id_superficie=1&iframe=0&id_categoria=163&id_competicion=563"
)


@dataclass(frozen=True)
class Club:
    name: str
    url: str


def _normalize_name(value: str) -> str:
    return " ".join(value.split())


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
    # The site appears to use regular anchors for club navigation. We keep the
    # matcher broad in this first pass and filter to links that look club-related.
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


async def fetch_clubs(source_url: str = SOURCE_URL, *, headless: bool = True) -> list[Club]:
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(headless=headless)
        context = await _build_context(browser)

        try:
            page = await context.new_page()
            await page.goto(source_url, wait_until="domcontentloaded")
            await page.wait_for_load_state("networkidle")
            return await _extract_clubs(page)
        finally:
            await context.close()
            await browser.close()


def fetch_clubs_sync(source_url: str = SOURCE_URL, *, headless: bool = True) -> list[Club]:
    return asyncio.run(fetch_clubs(source_url, headless=headless))


def clubs_as_dicts(clubs: Iterable[Club]) -> list[dict[str, str]]:
    return [asdict(club) for club in clubs]
