from __future__ import annotations

from catvoleiclubs.exporter.csv import write_csv
from catvoleiclubs.exporter.excel import write_excel
from catvoleiclubs.exporter.models import ExportFiles, ListRow
from catvoleiclubs.model import Club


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
    filtered_clubs.sort(
        key=lambda club: (
            club.distance_to_barcelona_km if club.distance_to_barcelona_km is not None else float("inf"),
            club.name.casefold(),
        )
    )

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


def write_cadet(clubs: list[Club]) -> ExportFiles:
    rows = build_cadet_rows(clubs)
    csv_file = write_csv(
        rows=rows,
        name="cadet",
        fieldnames=list(ListRow.__dataclass_fields__.keys()),
    )
    excel_file = write_excel(
        rows=rows,
        name="cadet",
        fieldnames=list(ListRow.__dataclass_fields__.keys()),
    )
    return ExportFiles(csv_file=str(csv_file), excel_file=str(excel_file))
