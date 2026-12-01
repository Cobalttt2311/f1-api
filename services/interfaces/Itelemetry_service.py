from abc import ABC, abstractmethod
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


class ITelemetryService(ABC):
    @abstractmethod
    def get_available_rounds(self, year: int) -> List[TelemetryAvailableRound]: ...

    @abstractmethod
    def get_overview(self, year: int, round_no: int, session: str) -> TelemetryOverview: ...

    @abstractmethod
    def get_lap_comparison(
        self, year: int, round_no: int, session: str, drivers: Optional[str] = None
    ) -> LapComparisonResponse: ...

    @abstractmethod
    def get_stints(self, year: int, round_no: int, session: str) -> List[TyreStintItem]: ...

    @abstractmethod
    def get_sectors(self, year: int, round_no: int, session: str) -> List[SectorSpeedItem]: ...

    @abstractmethod
    def get_practices(
        self, year: int, round_no: int, session: Optional[str] = None
    ) -> List[PracticeResultItem]: ...

    @abstractmethod
    def get_race_laps(
        self, year: int, round_no: int, session: str = "R"
    ) -> List[RaceLapCellItem]: ...

    @abstractmethod
    def get_lap_sessions(self, year: int, round_no: int) -> List[str]: ...

    @abstractmethod
    def get_sprint_qualifying(self, year: int, round_no: int) -> List[SprintQualifyingItem]: ...
