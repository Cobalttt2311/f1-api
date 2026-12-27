from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from models.v2.directory import (
    CircuitDetailV2Response,
    CircuitDirectoryCardItem,
    ConstructorDirectoryItem,
    DriverDirectoryItem,
    DriverProfileV2Response,
    SeasonConstructorCardItem,
    SeasonDriverCardItem,
)
from repositories.v2.directory_repository import DirectoryRepositoryV2
from repositories.v2.interfaces.Idirectory_repository import IDirectoryRepositoryV2
from services.v2.directory_service import DirectoryServiceV2
from services.v2.interfaces.Idirectory_service import IDirectoryServiceV2
from utils.query_helpers import PaginatedData
from utils.responses.base_response import BaseResponse

drivers_router = APIRouter(prefix="/drivers", tags=["v2 - Drivers"])
constructors_router = APIRouter(prefix="/constructors", tags=["v2 - Constructors"])
circuits_router = APIRouter(prefix="/circuits", tags=["v2 - Circuits"])


def get_repository() -> IDirectoryRepositoryV2:
    return DirectoryRepositoryV2()


def get_service(repo: IDirectoryRepositoryV2 = Depends(get_repository)) -> IDirectoryServiceV2:
    return DirectoryServiceV2(repo=repo)


@drivers_router.get("/season", response_model=BaseResponse[List[SeasonDriverCardItem]])
def get_season_drivers(
    year: int = Query(2026),
    search: Optional[str] = Query(None),
    service: IDirectoryServiceV2 = Depends(get_service),
):
    """Season driver lineup cards with permanent number & ID joined directly in SQL."""
    return BaseResponse.ok(data=service.get_season_drivers(year, search))


@drivers_router.get("/directory", response_model=BaseResponse[PaginatedData[DriverDirectoryItem]])
def get_drivers_directory(
    search: Optional[str] = Query(None),
    sort_by: Optional[str] = Query("full_name"),
    sort_dir: Optional[str] = Query("asc"),
    page: int = Query(1, ge=1),
    limit: int = Query(15, ge=1, le=100),
    service: IDirectoryServiceV2 = Depends(get_service),
):
    """Paginated, server-searched & server-sorted all-time Drivers archive."""
    return BaseResponse.ok(data=service.get_drivers_directory(search, sort_by, sort_dir, page, limit))


@drivers_router.get("/profile", response_model=BaseResponse[Optional[DriverProfileV2Response]])
def get_driver_profile_v2(
    driver_id: int = Query(..., ge=1),
    year: Optional[int] = Query(None),
    service: IDirectoryServiceV2 = Depends(get_service),
):
    """Pre-formatted Driver dossier modal payload."""
    return BaseResponse.ok(data=service.get_driver_profile(driver_id, year))


@constructors_router.get("/season", response_model=BaseResponse[List[SeasonConstructorCardItem]])
def get_season_constructors(
    year: int = Query(2026),
    search: Optional[str] = Query(None),
    service: IDirectoryServiceV2 = Depends(get_service),
):
    """Season constructor cards with embedded driver lineup chips."""
    return BaseResponse.ok(data=service.get_season_constructors(year, search))


@constructors_router.get("/directory", response_model=BaseResponse[PaginatedData[ConstructorDirectoryItem]])
def get_constructors_directory(
    search: Optional[str] = Query(None),
    sort_by: Optional[str] = Query("constructor_name"),
    sort_dir: Optional[str] = Query("asc"),
    page: int = Query(1, ge=1),
    limit: int = Query(15, ge=1, le=100),
    service: IDirectoryServiceV2 = Depends(get_service),
):
    """Paginated, server-searched & server-sorted all-time Constructors archive."""
    return BaseResponse.ok(data=service.get_constructors_directory(search, sort_by, sort_dir, page, limit))


@circuits_router.get("/directory", response_model=BaseResponse[PaginatedData[CircuitDirectoryCardItem]])
def get_circuits_directory(
    search: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(12, ge=1, le=100),
    service: IDirectoryServiceV2 = Depends(get_service),
):
    """Fast paginated Circuits grid cards (without heavy historical results scan)."""
    return BaseResponse.ok(data=service.get_circuits_directory(search, page, limit))


@circuits_router.get("/detail", response_model=BaseResponse[Optional[CircuitDetailV2Response]])
def get_circuit_detail(
    circuit_id: int = Query(..., ge=1),
    service: IDirectoryServiceV2 = Depends(get_service),
):
    """Combined circuit specs, lap record, and past Grand Prix winners for modal."""
    return BaseResponse.ok(data=service.get_circuit_detail(circuit_id))
