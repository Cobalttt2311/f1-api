from typing import Optional
from fastapi import APIRouter, Depends, Query
from models.v2.race_analytics import (
    LapChartV2Response,
    LaptimeRecordsV2Response,
    QualifyingComparisonV2Response,
    QualifyingMetaResponse,
    RaceAnalyticsRoundsResponse,
    TyreStrategyV2Response,
)
from repositories.v2.interfaces.Irace_analytics_repository import IRaceAnalyticsRepositoryV2
from repositories.v2.race_analytics_repository import RaceAnalyticsRepositoryV2
from services.v2.interfaces.Irace_analytics_service import IRaceAnalyticsServiceV2
from services.v2.race_analytics_service import RaceAnalyticsServiceV2
from utils.responses.base_response import BaseResponse

router = APIRouter(prefix="/race-analytics", tags=["v2 - Race Analytics"])


def get_repository() -> IRaceAnalyticsRepositoryV2:
    return RaceAnalyticsRepositoryV2()


def get_service(
    repo: IRaceAnalyticsRepositoryV2 = Depends(get_repository),
) -> IRaceAnalyticsServiceV2:
    return RaceAnalyticsServiceV2(repo=repo)


@router.get("/rounds", response_model=BaseResponse[RaceAnalyticsRoundsResponse])
def get_race_analytics_rounds(
    year: int = Query(2026),
    service: IRaceAnalyticsServiceV2 = Depends(get_service),
):
    """Unified round selector (FastF1 rounds with calendar fallback for Lap Chart)."""
    return BaseResponse.ok(data=service.get_rounds(year))


@router.get("/qualifying-meta", response_model=BaseResponse[QualifyingMetaResponse])
def get_qualifying_meta(
    year: int = Query(2026),
    round_no: int = Query(1, ge=1),
    sort_dir: str = Query("asc", description="Sort timing tower by best lap: asc or desc"),
    service: IRaceAnalyticsServiceV2 = Depends(get_service),
):
    """Weather summary, selectable driver list, and server-computed Qualifying Timing Tower."""
    return BaseResponse.ok(data=service.get_qualifying_meta(year, round_no, sort_dir))


@router.get("/qualifying-comparison", response_model=BaseResponse[QualifyingComparisonV2Response])
def get_qualifying_comparison(
    year: int = Query(2026),
    round_no: int = Query(1, ge=1),
    drivers: Optional[str] = Query(None, description="Comma-separated driver codes, e.g. RUS,ANT"),
    service: IRaceAnalyticsServiceV2 = Depends(get_service),
):
    """Server-computed breakdown % (Full Throttle/Heavy Braking/Cornering), delta traces, corner zones, and track map SVG geometry."""
    return BaseResponse.ok(data=service.get_qualifying_comparison(year, round_no, drivers))


@router.get("/tyre-strategy", response_model=BaseResponse[TyreStrategyV2Response])
def get_tyre_strategy(
    year: int = Query(2026),
    round_no: int = Query(1, ge=1),
    session: str = Query("R", description="R or S"),
    service: IRaceAnalyticsServiceV2 = Depends(get_service),
):
    """Pre-grouped tyre strategy timeline with available sessions, percentages, and pit stop count."""
    return BaseResponse.ok(data=service.get_tyre_strategy(year, round_no, session))


@router.get("/laptime-records", response_model=BaseResponse[LaptimeRecordsV2Response])
def get_laptime_records(
    year: int = Query(2026),
    round_no: int = Query(1, ge=1),
    session: str = Query("R", description="R, Q, S, SQ, FP1, FP2, or FP3"),
    service: IRaceAnalyticsServiceV2 = Depends(get_service),
):
    """Pre-computed laptime progression & lap-by-lap matrix with purple/green/yellow pill statuses."""
    return BaseResponse.ok(data=service.get_laptime_records(year, round_no, session))


@router.get("/lap-chart", response_model=BaseResponse[LapChartV2Response])
def get_lap_chart_v2(
    year: int = Query(2026),
    round_no: int = Query(1, ge=1),
    service: IRaceAnalyticsServiceV2 = Depends(get_service),
):
    """Pre-joined, server-ranked Lap Chart board for F1 broadcast bump chart SVG."""
    return BaseResponse.ok(data=service.get_lap_chart(year, round_no))
