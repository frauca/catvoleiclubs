from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ListRow:
    id: int
    club_name: str
    address: str
    phone: str
    email: str
    primera: int
    segunda: int
    tercera: int
    cuarta: int


@dataclass(frozen=True)
class ExportFiles:
    csv_file: str
    excel_file: str
