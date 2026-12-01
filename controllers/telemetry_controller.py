from fastapi import APIRouter, Depends, Path, Query
from typing import List, Optional
from models.telemetry import (
    LapComparisonResponse,
    PracticeResultItem,
    RaceLapCellItem,
    SectorSpeedItem,
    SprintQualifyingItem,
    TelemetryAvailableRound,
    TelemetryOverview,
    TyreStintItem,
)
from repositories.interfaces.Itelemetry_repository import ITelemetryRepository
from repositories.telemetry_repository import TelemetryRepository
from services.interfaces.Itelemetry_service import ITelemetryService
from services.telemetry_service import TelemetryService
from utils.responses.base_response import BaseResponse

router = APIRouter(prefix="/telemetry", tags=["Telemetry (FastF1)"])


def get_repository() -> ITelemetryRepository:
    return TelemetryRepository()


def get_service(repo: ITelemetryRepository = Depends(get_repository)) -> ITelemetryService:
    return TelemetryService(repo=repo)


@router.get("/{year}/available-rounds", response_model=BaseResponse[List[TelemetryAvailableRound]])
def get_available_rounds(
    year: int = Path(..., examples=[2026]),
    service: ITelemetryService = Depends(get_service),
):
    """List rounds in a season that have FastF1 telemetry ingested."""
    data = service.get_available_rounds(year)
    return BaseResponse.ok(data=data, message="Telemetry available rounds retrieved successfully.")


@router.get("/{year}/{round_no}/overview", response_model=BaseResponse[TelemetryOverview])
def get_telemetry_overview(
    year: int = Path(..., examples=[2026]),
    round_no: int = Path(..., examples=[1]),
    session: str = Query("R", description="Session type: Q or R", examples=["R"]),
    service: ITelemetryService = Depends(get_service),
):
    """Get weather summary and available drivers for a FastF1 telemetry session."""
    data = service.get_overview(year, round_no, session)
    return BaseResponse.ok(data=data, message="Telemetry overview retrieved successfully.")


@router.get("/{year}/{round_no}/lap-comparison", response_model=BaseResponse[LapComparisonResponse])
def get_lap_comparison(
    year: int = Path(..., examples=[2026]),
    round_no: int = Path(..., examples=[1]),
    session: str = Query("Q", description="Session type: Q or R", examples=["Q"]),
    drivers: Optional[str] = Query(
        None,
        description="Comma-separated driver codes (e.g. RUS,ANT). Defaults to fastest 2 drivers.",
        examples=["RUS,ANT"],
    ),
    service: ITelemetryService = Depends(get_service),
):
    """Get downsampled Speed/Throttle/Brake/Gear/XY telemetry and circuit corners for live replay."""
    data = service.get_lap_comparison(year, round_no, session, drivers)
    return BaseResponse.ok(data=data, message="Lap telemetry comparison retrieved successfully.")


@router.get("/{year}/{round_no}/stints", response_model=BaseResponse[List[TyreStintItem]])
def get_tyre_stints(
    year: int = Path(..., examples=[2026]),
    round_no: int = Path(..., examples=[1]),
    session: str = Query("R", description="Session type: R or S", examples=["R"]),
    service: ITelemetryService = Depends(get_service),
):
    """Get tyre compound stints per driver for a race or sprint session."""
    data = service.get_stints(year, round_no, session)
    return BaseResponse.ok(data=data, message="Tyre stints retrieved successfully.")


@router.get("/{year}/{round_no}/sectors", response_model=BaseResponse[List[SectorSpeedItem]])
def get_sector_speeds(
    year: int = Path(..., examples=[2026]),
    round_no: int = Path(..., examples=[1]),
    session: str = Query("Q", description="Session type: Q, S, or R", examples=["Q"]),
    service: ITelemetryService = Depends(get_service),
):
    """Get best sector times (S1, S2, S3) and speed traps per driver."""
    data = service.get_sectors(year, round_no, session)
    return BaseResponse.ok(data=data, message="Sector times & speed traps retrieved successfully.")


@router.get("/{year}/{round_no}/practices", response_model=BaseResponse[List[PracticeResultItem]])
def get_practice_results(
    year: int = Path(..., examples=[2026]),
    round_no: int = Path(..., examples=[1]),
    session: Optional[str] = Query(
        None, description="Optional practice session filter: FP1, FP2, or FP3", examples=["FP1"]
    ),
    service: ITelemetryService = Depends(get_service),
):
    """Get FP1, FP2, and FP3 leaderboard results from FastF1."""
    data = service.get_practices(year, round_no, session)
    return BaseResponse.ok(data=data, message="Practice session results retrieved successfully.")


@router.get("/{year}/{round_no}/race-laps", response_model=BaseResponse[List[RaceLapCellItem]])
def get_race_laps_matrix(
    year: int = Path(..., examples=[2026]),
    round_no: int = Path(..., examples=[1]),
    session: str = Query("R", description="Session type: R, Q, S, FP1, FP2, or FP3", examples=["R"]),
    service: ITelemetryService = Depends(get_service),
):
    """Get lap-by-lap times (in minutes & seconds) and Pit Out (PO) markers per driver."""
    data = service.get_race_laps(year, round_no, session)
    return BaseResponse.ok(data=data, message="Laptime records retrieved successfully.")


@router.get("/{year}/{round_no}/lap-sessions", response_model=BaseResponse[List[str]])
def get_available_lap_sessions(
    year: int = Path(..., examples=[2026]),
    round_no: int = Path(..., examples=[1]),
    service: ITelemetryService = Depends(get_service),
):
    """List session types (R, Q, S, SQ, FP1, FP2, FP3) that have lap-by-lap data for a round."""
    data = service.get_lap_sessions(year, round_no)
    return BaseResponse.ok(data=data, message="Available laptime sessions retrieved successfully.")


@router.get("/{year}/{round_no}/sprint-qualifying", response_model=BaseResponse[List[SprintQualifyingItem]])
def get_sprint_qualifying_results(
    year: int = Path(..., examples=[2026]),
    round_no: int = Path(..., examples=[1]),
    service: ITelemetryService = Depends(get_service),
):
    """Get Sprint Qualifying (SQ1, SQ2, SQ3) classification for a sprint weekend."""
    data = service.get_sprint_qualifying(year, round_no)
    return BaseResponse.ok(data=data, message="Sprint Qualifying results retrieved successfully.")
