from typing import Optional
from fastapi import APIRouter, Depends, Query
from models.v2.standings import (
    ConstructorStandingsBoardResponse,
    DriverStandingsBoardResponse,
)
from repositories.v2.interfaces.Istandings_repository import IStandingsRepositoryV2
from repositories.v2.standings_repository import StandingsRepositoryV2
from services.v2.interfaces.Istandings_service import IStandingsServiceV2
from services.v2.standings_service import StandingsServiceV2
from utils.responses.base_response import BaseResponse

router = APIRouter(prefix="/standings", tags=["v2 - Standings"])


def get_repository() -> IStandingsRepositoryV2:
    return StandingsRepositoryV2()


def get_service(repo: IStandingsRepositoryV2 = Depends(get_repository)) -> IStandingsServiceV2:
    return StandingsServiceV2(repo=repo)


@router.get("/drivers", response_model=BaseResponse[DriverStandingsBoardResponse])
def get_drivers_standings_board(
    year: int = Query(2026, examples=[2026]),
    sort_by: Optional[str] = Query("championship_rank"),
    sort_dir: Optional[str] = Query("asc"),
    service: IStandingsServiceV2 = Depends(get_service),
):
    """Podium top 3 + server-sorted Driver Championship Standings table."""
    return BaseResponse.ok(data=service.get_drivers_board(year, sort_by, sort_dir))


@router.get("/constructors", response_model=BaseResponse[ConstructorStandingsBoardResponse])
def get_constructors_standings_board(
    year: int = Query(2026, examples=[2026]),
    sort_by: Optional[str] = Query("championship_rank"),
    sort_dir: Optional[str] = Query("asc"),
    service: IStandingsServiceV2 = Depends(get_service),
):
    """Podium top 3 + server-sorted Constructor Championship Standings table."""
    return BaseResponse.ok(data=service.get_constructors_board(year, sort_by, sort_dir))
