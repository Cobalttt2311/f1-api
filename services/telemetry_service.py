from typing import List, Optional
from models.telemetry import (
    LapComparisonResponse,
    PracticeResultItem,
    RaceLapCellItem,
    SectorSpeedItem,
    TelemetryAvailableRound,
    TelemetryOverview,
    TyreStintItem,
)
from repositories.interfaces.Itelemetry_repository import ITelemetryRepository
from repositories.telemetry_repository import TelemetryRepository
from services.interfaces.Itelemetry_service import ITelemetryService


class TelemetryService(ITelemetryService):
    def __init__(self, repo: Optional[ITelemetryRepository] = None):
        self.repo = repo or TelemetryRepository()

    def get_available_rounds(self, year: int) -> List[TelemetryAvailableRound]:
        rows = self.repo.get_available_rounds(year)
        return [TelemetryAvailableRound(**r) for r in rows]

    def get_overview(self, year: int, round_no: int, session: str) -> TelemetryOverview:
        data = self.repo.get_overview(year, round_no, session)
        return TelemetryOverview(**data)

    def get_lap_comparison(
        self, year: int, round_no: int, session: str, drivers: Optional[str] = None
    ) -> LapComparisonResponse:
        driver_list = [d.strip() for d in drivers.split(",") if d.strip()] if drivers else None
        data = self.repo.get_lap_comparison(year, round_no, session, driver_list)
        return LapComparisonResponse(**data)

    def get_stints(self, year: int, round_no: int, session: str) -> List[TyreStintItem]:
        rows = self.repo.get_stints(year, round_no, session)
        return [TyreStintItem(**r) for r in rows]

    def get_sectors(self, year: int, round_no: int, session: str) -> List[SectorSpeedItem]:
        rows = self.repo.get_sectors(year, round_no, session)
        return [SectorSpeedItem(**r) for r in rows]

    def get_practices(
        self, year: int, round_no: int, session: Optional[str] = None
    ) -> List[PracticeResultItem]:
        rows = self.repo.get_practices(year, round_no, session)
        return [PracticeResultItem(**r) for r in rows]

    def get_race_laps(
        self, year: int, round_no: int, session: str = "R"
    ) -> List[RaceLapCellItem]:
        rows = self.repo.get_race_laps(year, round_no, session)
        return [RaceLapCellItem(**r) for r in rows]
