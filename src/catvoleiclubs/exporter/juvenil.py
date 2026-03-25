from __future__ import annotations

from catvoleiclubs.exporter.csv import write_csv
from catvoleiclubs.exporter.excel import write_excel
from catvoleiclubs.exporter.models import ExportFiles, ListRow
from catvoleiclubs.model import Club

NEAR_DISTANCE_KM = 20.0


def _count_juvenil_teams(club: Club, division: str) -> int:
    return sum(
        1
        for team in club.teams
        if team.category is not None
        and team.category.age == "JUVENIL"
        and team.category.division == division
    )


def _division_counts(club: Club) -> tuple[int, int, int, int]:
    return (
        _count_juvenil_teams(club, "PRIMERA DIVISION"),
        _count_juvenil_teams(club, "SEGUNDA DIVISION"),
        _count_juvenil_teams(club, "TERCERA DIVISION"),
        _count_juvenil_teams(club, "CUARTA DIVISION"),
    )


def _priority_key(club: Club) -> tuple[float, int, int, int, int, float, str]:
    primera, segunda, tercera, cuarta = _division_counts(club)
    distance = club.distance_to_barcelona_km
    near_bucket = 0 if distance is not None and distance <= NEAR_DISTANCE_KM else 1
    weighted_score = primera + (segunda * 2) + (tercera * 4) + (cuarta * 4)
    sortable_distance = distance if distance is not None else float("inf")
    return (
        near_bucket,
        -weighted_score,
        -cuarta,
        -tercera,
        -segunda,
        sortable_distance,
        club.name.casefold(),
    )


def build_juvenil_rows(clubs: list[Club]) -> list[ListRow]:
    rows: list[ListRow] = []

    filtered_clubs = [
        club
        for club in clubs
        if any(team.category is not None and team.category.age == "JUVENIL" for team in club.teams)
    ]
    filtered_clubs.sort(key=_priority_key)

    for index, club in enumerate(filtered_clubs, start=1):
        primera, segunda, tercera, cuarta = _division_counts(club)
        rows.append(
            ListRow(
                id=index,
                club_name=club.name,
                address=club.address_query or "",
                phone=club.phone or "",
                email=club.email or "",
                primera=primera,
                segunda=segunda,
                tercera=tercera,
                cuarta=cuarta,
            )
        )

    return rows


def write_juvenil(clubs: list[Club]) -> ExportFiles:
    rows = build_juvenil_rows(clubs)
    csv_file = write_csv(
        rows=rows,
        name="juvenil",
        fieldnames=list(ListRow.__dataclass_fields__.keys()),
    )
    excel_file = write_excel(
        rows=rows,
        name="juvenil",
        fieldnames=list(ListRow.__dataclass_fields__.keys()),
    )
    return ExportFiles(csv_file=str(csv_file), excel_file=str(excel_file))
