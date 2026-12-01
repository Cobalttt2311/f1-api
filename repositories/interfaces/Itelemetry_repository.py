from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class ITelemetryRepository(ABC):
    @abstractmethod
    def get_available_rounds(self, year: int) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_overview(self, year: int, round_no: int, session: str) -> Dict[str, Any]: ...

    @abstractmethod
    def get_lap_comparison(
        self, year: int, round_no: int, session: str, drivers: Optional[List[str]] = None
    ) -> Dict[str, Any]: ...

    @abstractmethod
    def get_stints(self, year: int, round_no: int, session: str) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_sectors(self, year: int, round_no: int, session: str) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_practices(
        self, year: int, round_no: int, session: Optional[str] = None
    ) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_race_laps(
        self, year: int, round_no: int, session: str = "R"
    ) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_lap_sessions(self, year: int, round_no: int) -> List[str]: ...

    @abstractmethod
    def get_sprint_qualifying(self, year: int, round_no: int) -> List[Dict[str, Any]]: ...
