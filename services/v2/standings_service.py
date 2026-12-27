from typing import Optional
from core.cache import ttl_cached
from models.v2.standings import (
    ConstructorStandingV2Item,
    ConstructorStandingsBoardResponse,
    DriverStandingV2Item,
    DriverStandingsBoardResponse,
)
from repositories.v2.interfaces.Istandings_repository import IStandingsRepositoryV2
from repositories.v2.standings_repository import StandingsRepositoryV2
from services.v2.interfaces.Istandings_service import IStandingsServiceV2
from utils.query_helpers import get_nationality_code, split_driver_name


class StandingsServiceV2(IStandingsServiceV2):
    def __init__(self, repo: Optional[IStandingsRepositoryV2] = None):
        self.repo = repo or StandingsRepositoryV2()

    @ttl_cached("v2_standings_drivers", year_arg_index=0)
    def get_drivers_board(
        self, year: int, sort_by: Optional[str] = None, sort_dir: Optional[str] = None
    ) -> DriverStandingsBoardResponse:
        rows = self.repo.get_drivers_standings(year, sort_by, sort_dir)
        items = []
        for idx, r in enumerate(rows):
            first_name, last_name = split_driver_name(r.get("driver_name"), "-")
            items.append(
                DriverStandingV2Item(
                    championship_rank=int(r.get("championship_rank") or (idx + 1)),
                    driver_code=r.get("driver_code"),
                    driver_name=r.get("driver_name") or "-",
                    first_name=first_name,
                    last_name=last_name,
                    nationality=r.get("nationality"),
                    nationality_code=get_nationality_code(r.get("nationality")),
                    team_name=r.get("team_name") or "-",
                    total_wins=int(r.get("total_wins") or 0),
                    total_points=float(r.get("total_points") or 0),
                    driver_wiki_url=r.get("driver_wiki_url"),
                    constructor_wiki_url=r.get("constructor_wiki_url"),
                )
            )
        podium = sorted(items, key=lambda x: x.championship_rank)[:3]
        return DriverStandingsBoardResponse(podium=podium, items=items)

    @ttl_cached("v2_standings_constructors", year_arg_index=0)
    def get_constructors_board(
        self, year: int, sort_by: Optional[str] = None, sort_dir: Optional[str] = None
    ) -> ConstructorStandingsBoardResponse:
        rows = self.repo.get_constructors_standings(year, sort_by, sort_dir)
        items = [
            ConstructorStandingV2Item(
                championship_rank=int(r.get("championship_rank") or (idx + 1)),
                constructor_name=r.get("constructor_name") or "-",
                nationality=r.get("nationality"),
                nationality_code=get_nationality_code(r.get("nationality")),
                total_wins=int(r.get("total_wins") or 0),
                total_points=float(r.get("total_points") or 0),
                constructor_wiki_url=r.get("constructor_wiki_url"),
            )
            for idx, r in enumerate(rows)
        ]
        podium = sorted(items, key=lambda x: x.championship_rank)[:3]
        return ConstructorStandingsBoardResponse(podium=podium, items=items)
