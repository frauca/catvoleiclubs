from __future__ import annotations

from pathlib import Path

from catvoleiclubs.exporter.csv import CSV_DIR, write_csv
from catvoleiclubs.exporter.models import ListRow
from catvoleiclubs.model import Club

CADET_CSV_FILE = CSV_DIR / "cadet.csv"


def _count_cadet_teams(club: Club, division: str) -> int:
    return sum(
        1
        for team in club.teams
        if team.category is not None
        and team.category.age == "CADETE"
        and team.category.division == division
    )


def build_cadet_rows(clubs: list[Club]) -> list[ListRow]:
    rows: list[ListRow] = []

    filtered_clubs = [
        club
        for club in clubs
        if any(team.category is not None and team.category.age == "CADETE" for team in club.teams)
    ]
    filtered_clubs.sort(key=lambda club: club.name.casefold())

    for index, club in enumerate(filtered_clubs, start=1):
        rows.append(
            ListRow(
                id=index,
                club_name=club.name,
                address=club.address_query or "",
                phone=club.phone or "",
                email=club.email or "",
                primera=_count_cadet_teams(club, "PRIMERA DIVISION"),
                segunda=_count_cadet_teams(club, "SEGUNDA DIVISION"),
                tercera=_count_cadet_teams(club, "TERCERA DIVISION"),
                cuarta=_count_cadet_teams(club, "CUARTA DIVISION"),
            )
        )

    return rows


def write_cadet_csv(clubs: list[Club], destination: Path = CADET_CSV_FILE) -> Path:
    rows = build_cadet_rows(clubs)
    return write_csv(
        rows=rows,
        destination=destination,
        fieldnames=list(ListRow.__dataclass_fields__.keys()),
    )
