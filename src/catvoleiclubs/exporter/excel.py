from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Iterable, TypeVar

from openpyxl import Workbook

from catvoleiclubs.exporter.csv import EXCEL_DIR

RowT = TypeVar("RowT")


def write_excel(rows: Iterable[RowT], name: str, fieldnames: list[str]) -> Path:
    EXCEL_DIR.mkdir(parents=True, exist_ok=True)

    destination = EXCEL_DIR / f"{name}.xlsx"
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = name
    worksheet.append(fieldnames)

    for row in rows:
        row_dict = asdict(row)
        worksheet.append([row_dict[field] for field in fieldnames])

    workbook.save(destination)
    return destination
