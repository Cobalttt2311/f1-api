from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, Path, Query
from models.v2.season_insights import (
    HallOfFameCardItem,
    HallOfFameDetailItem,
    SeasonInsightsChartBundleResponse,
    SeasonInsightsTableResponse,
    TeammateH2HItem,
)
from repositories.v2.interfaces.Iseason_insights_repository import ISeasonInsightsRepositoryV2
from repositories.v2.season_insights_repository import SeasonInsightsRepositoryV2
from services.v2.interfaces.Iseason_insights_service import ISeasonInsightsServiceV2
from services.v2.season_insights_service import SeasonInsightsServiceV2
from utils.responses.base_response import BaseResponse

season_insights_router = APIRouter(prefix="/season-insights", tags=["v2 - Season Insights"])
hall_of_fame_router = APIRouter(prefix="/hall-of-fame", tags=["v2 - Hall of Fame"])
seasons_router = APIRouter(prefix="/seasons", tags=["v2 - Seasons & System"])
system_router = APIRouter(prefix="/system", tags=["v2 - Seasons & System"])


def get_repository() -> ISeasonInsightsRepositoryV2:
    return SeasonInsightsRepositoryV2()


def get_service(
    repo: ISeasonInsightsRepositoryV2 = Depends(get_repository),
) -> ISeasonInsightsServiceV2:
    return SeasonInsightsServiceV2(repo=repo)


# --- SEASONS & SYSTEM ---
@seasons_router.get("", response_model=BaseResponse[List[int]])
def list_seasons_v2(service: ISeasonInsightsServiceV2 = Depends(get_service)):
    """Compact list of available F1 season years (integers only)."""
    return BaseResponse.ok(data=service.get_seasons())


@system_router.get("/last-sync", response_model=BaseResponse[Optional[Dict[str, Any]]])
def get_last_sync_v2(service: ISeasonInsightsServiceV2 = Depends(get_service)):
    """Latest ETL synchronization timestamp (WIB & UTC)."""
    return BaseResponse.ok(data=service.get_last_sync())


# --- SEASON INSIGHTS ---
@season_insights_router.get("/teammate-h2h", response_model=BaseResponse[List[TeammateH2HItem]])
def get_teammate_h2h(
    year: int = Query(2026),
    service: ISeasonInsightsServiceV2 = Depends(get_service),
):
    """Pre-paired teammate qualifying head-to-head faceoff cards with split %."""
    return BaseResponse.ok(data=service.get_teammate_h2h(year))


@season_insights_router.get("/driver-form", response_model=BaseResponse[SeasonInsightsChartBundleResponse])
def get_driver_form_v2(
    year: int = Query(2026),
    service: ISeasonInsightsServiceV2 = Depends(get_service),
):
    """Driver rolling form rows bundled with standings order (single HTTP call)."""
    return BaseResponse.ok(data=service.get_driver_form_bundle(year))


@season_insights_router.get("/points-progression", response_model=BaseResponse[SeasonInsightsChartBundleResponse])
def get_points_progression_v2(
    year: int = Query(2026),
    service: ISeasonInsightsServiceV2 = Depends(get_service),
):
    """Cumulative points progression rows bundled with standings order (single HTTP call)."""
    return BaseResponse.ok(data=service.get_points_progression_bundle(year))


@season_insights_router.get("/table/{metric}", response_model=BaseResponse[SeasonInsightsTableResponse])
def get_season_insights_table(
    metric: str = Path(..., description="Seasonal insight key (biggest-movers, pit-stops-eff)"),
    year: int = Query(2026),
    sort_by: Optional[str] = Query(None),
    sort_dir: Optional[str] = Query(None),
    service: ISeasonInsightsServiceV2 = Depends(get_service),
):
    """Server-sorted Season Insights table capped to top 50 rows with pre-filtered visible columns."""
    return BaseResponse.ok(data=service.get_insights_table(metric, year, sort_by, sort_dir))


# --- HALL OF FAME & HISTORICAL RECORDS ---
@hall_of_fame_router.get("/cards", response_model=BaseResponse[List[HallOfFameCardItem]])
def get_hof_cards(service: ISeasonInsightsServiceV2 = Depends(get_service)):
    """Lean Hall of Fame grid cards (slug, driver_name, image_path — no bio payload)."""
    return BaseResponse.ok(data=service.get_hall_of_fame_cards())


@hall_of_fame_router.get("/records/{metric}", response_model=BaseResponse[SeasonInsightsTableResponse])
def get_hall_of_fame_records(
    metric: str = Path(..., description="Historical record key (all-time-winners, circuit-masters, pole-to-win, etc.)"),
    year: int = Query(2026),
    sort_by: Optional[str] = Query(None),
    sort_dir: Optional[str] = Query(None),
    service: ISeasonInsightsServiceV2 = Depends(get_service),
):
    """Server-sorted Hall of Fame historical records table."""
    return BaseResponse.ok(data=service.get_insights_table(metric, year, sort_by, sort_dir))


@hall_of_fame_router.get("/{slug}", response_model=BaseResponse[Optional[HallOfFameDetailItem]])
def get_hof_detail(
    slug: str = Path(..., description="Champion slug"),
    service: ISeasonInsightsServiceV2 = Depends(get_service),
):
    """Full editorial biography & nationality loaded on demand when opening the modal."""
    return BaseResponse.ok(data=service.get_hall_of_fame_detail(slug))
