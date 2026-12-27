from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class IWeekendHubRepositoryV2(ABC):
    @abstractmethod
    def get_season_rounds_banner(self, year: int) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_race_results(
        self, year: int, round_no: int, sort_by: Optional[str], sort_dir: Optional[str]
    ) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_starting_grid(
        self, year: int, round_no: int, sort_by: Optional[str], sort_dir: Optional[str]
    ) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_qualifying(
        self, year: int, round_no: int, sort_by: Optional[str], sort_dir: Optional[str]
    ) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_sprint_qualifying(
        self, year: int, round_no: int, sort_by: Optional[str], sort_dir: Optional[str]
    ) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_sprint_results(
        self, year: int, round_no: int, sort_by: Optional[str], sort_dir: Optional[str]
    ) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_pit_stops(
        self, year: int, round_no: int, sort_by: Optional[str], sort_dir: Optional[str]
    ) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_practice(
        self, year: int, round_no: int, session: str, sort_by: Optional[str], sort_dir: Optional[str]
    ) -> List[Dict[str, Any]]: ...
