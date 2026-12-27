from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Tuple


class IRaceAnalyticsRepositoryV2(ABC):
    @abstractmethod
    def get_available_fastf1_rounds(self, year: int) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_calendar_fallback_rounds(self, year: int) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_overview(self, year: int, round_no: int, session_type: str = "Q") -> Dict[str, Any]: ...

    @abstractmethod
    def get_lap_comparison(
        self, year: int, round_no: int, session_type: str = "Q", drivers: Optional[List[str]] = None
    ) -> Dict[str, Any]: ...

    @abstractmethod
    def get_stints(self, year: int, round_no: int, session_type: str = "R") -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_sectors(self, year: int, round_no: int, session_type: str = "Q") -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_lap_sessions(self, year: int, round_no: int) -> List[str]: ...

    @abstractmethod
    def get_race_laps(self, year: int, round_no: int, session_type: str = "R") -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_lap_chart_raw(
        self, year: int, round_no: int
    ) -> Tuple[str, List[Dict[str, Any]], List[Dict[str, Any]]]: ...
