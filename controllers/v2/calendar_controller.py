from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from models.v2.calendar import (
    CalendarRoundDetailResponse,
    CalendarRoundsResponse,
    PracticeViewResponse,
    SprintViewItem,
)
from repositories.v2.calendar_repository import CalendarRepositoryV2
from repositories.v2.interfaces.Icalendar_repository import ICalendarRepositoryV2
from services.v2.calendar_service import CalendarServiceV2
from services.v2.interfaces.Icalendar_service import ICalendarServiceV2
from utils.responses.base_response import BaseResponse

calendar_router = APIRouter(prefix="/calendar", tags=["v2 - Calendar"])
practices_router = APIRouter(prefix="/practices", tags=["v2 - Practices"])
sprints_router = APIRouter(prefix="/sprints", tags=["v2 - Sprints"])


def get_repository() -> ICalendarRepositoryV2:
    return CalendarRepositoryV2()


def get_service(repo: ICalendarRepositoryV2 = Depends(get_repository)) -> ICalendarServiceV2:
    return CalendarServiceV2(repo=repo)


@calendar_router.get("/rounds", response_model=BaseResponse[CalendarRoundsResponse])
def get_calendar_rounds(
    year: int = Query(2026, examples=[2026]),
    service: ICalendarServiceV2 = Depends(get_service),
):
    """Lean GP Calendar left rail + precomputed next session countdown target."""
    return BaseResponse.ok(data=service.get_rounds(year))


@calendar_router.get("/round-detail", response_model=BaseResponse[Optional[CalendarRoundDetailResponse]])
def get_calendar_round_detail(
    year: int = Query(2026, examples=[2026]),
    round_no: int = Query(1, ge=1),
    tz: str = Query("WIB", description="WIB or UTC"),
    service: ICalendarServiceV2 = Depends(get_service),
):
    """Selected Grand Prix session schedule and track metadata formatted in requested timezone."""
    return BaseResponse.ok(data=service.get_round_detail(year, round_no, tz))


@practices_router.get("/view", response_model=BaseResponse[PracticeViewResponse])
def get_practices_view(
    year: int = Query(2026, examples=[2026]),
    round_no: int = Query(1, ge=1),
    tz: str = Query("WIB", description="WIB or UTC"),
    service: ICalendarServiceV2 = Depends(get_service),
):
    """Combined lean round options + formatted FP1/FP2/FP3 timetable."""
    return BaseResponse.ok(data=service.get_practices_view(year, round_no, tz))


@sprints_router.get("/view", response_model=BaseResponse[List[SprintViewItem]])
def get_sprints_view(
    year: int = Query(2026, examples=[2026]),
    tz: str = Query("WIB", description="WIB or UTC"),
    service: ICalendarServiceV2 = Depends(get_service),
):
    """Season Sprint weekends pre-formatted in requested timezone."""
    return BaseResponse.ok(data=service.get_sprints_view(year, tz))
