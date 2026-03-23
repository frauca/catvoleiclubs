from __future__ import annotations

import csv
from dataclasses import asdict
from pathlib import Path
from typing import Iterable, TypeVar

from catvoleiclubs.cache import OUTPUT_DIR

LISTS_DIR = OUTPUT_DIR / "lists"
CSV_DIR = LISTS_DIR / "csv"
EXCEL_DIR = LISTS_DIR / "excel"

RowT = TypeVar("RowT")


def write_csv(rows: Iterable[RowT], name: str, fieldnames: list[str]) -> Path:
    CSV_DIR.mkdir(parents=True, exist_ok=True)
    EXCEL_DIR.mkdir(parents=True, exist_ok=True)

    destination = CSV_DIR / f"{name}.csv"
    with destination.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(asdict(row))

    return destination
