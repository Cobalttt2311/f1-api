from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from models.v2.weekend_hub import (
    WeekendHeaderResponse,
    WeekendPitStopItem,
    WeekendPracticeItem,
    WeekendQualifyingItem,
    WeekendRaceResultItem,
    WeekendSprintQualifyingItem,
    WeekendSprintResultItem,
    WeekendStartingGridItem,
)
from repositories.v2.interfaces.Iweekend_hub_repository import IWeekendHubRepositoryV2
from repositories.v2.weekend_hub_repository import WeekendHubRepositoryV2
from services.v2.interfaces.Iweekend_hub_service import IWeekendHubServiceV2
from services.v2.weekend_hub_service import WeekendHubServiceV2
from utils.responses.base_response import BaseResponse

router = APIRouter(prefix="/weekend-hub", tags=["v2 - Weekend Hub"])


def get_repository() -> IWeekendHubRepositoryV2:
    return WeekendHubRepositoryV2()


def get_service(repo: IWeekendHubRepositoryV2 = Depends(get_repository)) -> IWeekendHubServiceV2:
    return WeekendHubServiceV2(repo=repo)


@router.get("/header", response_model=BaseResponse[WeekendHeaderResponse])
def get_weekend_header(
    year: int = Query(2026, examples=[2026]),
    round_no: int = Query(1, ge=1),
    service: IWeekendHubServiceV2 = Depends(get_service),
):
    """Lean Grand Prix banner, round picker options, and available session tabs."""
    return BaseResponse.ok(data=service.get_header(year, round_no))


@router.get("/race-results", response_model=BaseResponse[List[WeekendRaceResultItem]])
def get_weekend_race_results(
    year: int = Query(2026),
    round_no: int = Query(1, ge=1),
    sort_by: Optional[str] = Query("finish_position"),
    sort_dir: Optional[str] = Query("asc"),
    service: IWeekendHubServiceV2 = Depends(get_service),
):
    return BaseResponse.ok(data=service.get_race_results(year, round_no, sort_by, sort_dir))


@router.get("/starting-grid", response_model=BaseResponse[List[WeekendStartingGridItem]])
def get_weekend_starting_grid(
    year: int = Query(2026),
    round_no: int = Query(1, ge=1),
    sort_by: Optional[str] = Query("starting_grid_position"),
    sort_dir: Optional[str] = Query("asc"),
    service: IWeekendHubServiceV2 = Depends(get_service),
):
    return BaseResponse.ok(data=service.get_starting_grid(year, round_no, sort_by, sort_dir))


@router.get("/qualifying", response_model=BaseResponse[List[WeekendQualifyingItem]])
def get_weekend_qualifying(
    year: int = Query(2026),
    round_no: int = Query(1, ge=1),
    sort_by: Optional[str] = Query("quali_rank"),
    sort_dir: Optional[str] = Query("asc"),
    service: IWeekendHubServiceV2 = Depends(get_service),
):
    return BaseResponse.ok(data=service.get_qualifying(year, round_no, sort_by, sort_dir))


@router.get("/sprint-qualifying", response_model=BaseResponse[List[WeekendSprintQualifyingItem]])
def get_weekend_sprint_qualifying(
    year: int = Query(2026),
    round_no: int = Query(1, ge=1),
    sort_by: Optional[str] = Query("position"),
    sort_dir: Optional[str] = Query("asc"),
    service: IWeekendHubServiceV2 = Depends(get_service),
):
    return BaseResponse.ok(data=service.get_sprint_qualifying(year, round_no, sort_by, sort_dir))


@router.get("/sprint-results", response_model=BaseResponse[List[WeekendSprintResultItem]])
def get_weekend_sprint_results(
    year: int = Query(2026),
    round_no: int = Query(1, ge=1),
    sort_by: Optional[str] = Query("finish_position"),
    sort_dir: Optional[str] = Query("asc"),
    service: IWeekendHubServiceV2 = Depends(get_service),
):
    return BaseResponse.ok(data=service.get_sprint_results(year, round_no, sort_by, sort_dir))


@router.get("/pit-stops", response_model=BaseResponse[List[WeekendPitStopItem]])
def get_weekend_pit_stops(
    year: int = Query(2026),
    round_no: int = Query(1, ge=1),
    sort_by: Optional[str] = Query("stop_number"),
    sort_dir: Optional[str] = Query("asc"),
    service: IWeekendHubServiceV2 = Depends(get_service),
):
    return BaseResponse.ok(data=service.get_pit_stops(year, round_no, sort_by, sort_dir))


@router.get("/practice", response_model=BaseResponse[List[WeekendPracticeItem]])
def get_weekend_practice(
    year: int = Query(2026),
    round_no: int = Query(1, ge=1),
    session: str = Query("FP1", description="FP1, FP2, or FP3"),
    sort_by: Optional[str] = Query("position"),
    sort_dir: Optional[str] = Query("asc"),
    service: IWeekendHubServiceV2 = Depends(get_service),
):
    return BaseResponse.ok(data=service.get_practice(year, round_no, session, sort_by, sort_dir))
