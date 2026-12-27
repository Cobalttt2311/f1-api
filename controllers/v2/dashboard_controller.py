from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from models.v2.dashboard import (
    DashboardScheduleItem,
    DashboardSpotlight,
    DashboardTopConstructorItem,
    DashboardTopDriverItem,
)
from repositories.v2.dashboard_repository import DashboardRepositoryV2
from repositories.v2.interfaces.Idashboard_repository import IDashboardRepositoryV2
from services.v2.dashboard_service import DashboardServiceV2
from services.v2.interfaces.Idashboard_service import IDashboardServiceV2
from utils.responses.base_response import BaseResponse

router = APIRouter(prefix="/dashboard", tags=["v2 - Dashboard"])


def get_repository() -> IDashboardRepositoryV2:
    return DashboardRepositoryV2()


def get_service(repo: IDashboardRepositoryV2 = Depends(get_repository)) -> IDashboardServiceV2:
    return DashboardServiceV2(repo=repo)


@router.get("/spotlight", response_model=BaseResponse[Optional[DashboardSpotlight]])
def get_dashboard_spotlight(
    year: int = Query(2026, examples=[2026]),
    service: IDashboardServiceV2 = Depends(get_service),
):
    """Lean Hero Spotlight data for the active/upcoming Grand Prix on Dashboard."""
    return BaseResponse.ok(data=service.get_spotlight(year))


@router.get("/schedule", response_model=BaseResponse[List[DashboardScheduleItem]])
def get_dashboard_schedule(
    year: int = Query(2026, examples=[2026]),
    service: IDashboardServiceV2 = Depends(get_service),
):
    """Lean Season Grand Prix Schedule table (round, GP, circuit, date, status only)."""
    return BaseResponse.ok(data=service.get_schedule(year))


@router.get("/top-drivers", response_model=BaseResponse[List[DashboardTopDriverItem]])
def get_dashboard_top_drivers(
    year: int = Query(2026, examples=[2026]),
    limit: int = Query(5, ge=1, le=25),
    service: IDashboardServiceV2 = Depends(get_service),
):
    """Top N championship drivers for Dashboard spotlight cards and Top 5 table."""
    return BaseResponse.ok(data=service.get_top_drivers(year, limit))


@router.get("/top-constructor", response_model=BaseResponse[Optional[DashboardTopConstructorItem]])
def get_dashboard_top_constructor(
    year: int = Query(2026, examples=[2026]),
    service: IDashboardServiceV2 = Depends(get_service),
):
    """Current P1 Constructor spotlight card on Dashboard."""
    return BaseResponse.ok(data=service.get_top_constructor(year))
