from __future__ import annotations

from urllib.parse import urljoin

from playwright.async_api import Page

from catvoleiclubs.model import Club


def _normalize_name(value: str) -> str:
    return " ".join(value.split())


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
