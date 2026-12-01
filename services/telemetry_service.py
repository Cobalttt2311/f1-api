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


def _format_lap_time(ms: Optional[float], sec: Optional[float]) -> Optional[str]:
    total_ms = ms if ms is not None else (sec * 1000.0 if sec is not None else None)
    if total_ms is None or total_ms < 0:
        return None
    rounded_ms = int(round(total_ms))
    mins = rounded_ms // 60000
    rem_ms = rounded_ms % 60000
    secs = rem_ms // 1000
    millis = rem_ms % 1000
    if mins > 0:
        return f"{mins}:{secs:02d}.{millis:03d}"
    return f"{secs}.{millis:03d}"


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
        result: List[RaceLapCellItem] = []
        for r in rows:
            item = dict(r)
            if not item.get("lap_time_str"):
                item["lap_time_str"] = _format_lap_time(
                    item.get("lap_time_ms"),
                    item.get("lap_time_sec"),
                )
            result.append(RaceLapCellItem(**item))
        return result

    def get_lap_sessions(self, year: int, round_no: int) -> List[str]:
        return self.repo.get_lap_sessions(year, round_no)

    def get_sprint_qualifying(self, year: int, round_no: int) -> List[SprintQualifyingItem]:
        rows = self.repo.get_sprint_qualifying(year, round_no)
        return [SprintQualifyingItem(**r) for r in rows]
