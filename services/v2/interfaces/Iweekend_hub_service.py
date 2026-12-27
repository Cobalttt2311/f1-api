from abc import ABC, abstractmethod
from typing import List, Optional
from models.v2.weekend_hub import (
    WeekendHeaderResponse,
    WeekendPitStopItem,
    WeekendPracticeItem,
    WeekendQualifyingItem,
    WeekendRaceResultItem,
    WeekendSprintQualifyingItem,
    WeekendSprintResultItem,
    WeekendStartingGridItem,
)


class IWeekendHubServiceV2(ABC):
    @abstractmethod
    def get_header(self, year: int, round_no: int) -> WeekendHeaderResponse: ...

    @abstractmethod
    def get_race_results(
        self, year: int, round_no: int, sort_by: Optional[str] = None, sort_dir: Optional[str] = None
    ) -> List[WeekendRaceResultItem]: ...

    @abstractmethod
    def get_starting_grid(
        self, year: int, round_no: int, sort_by: Optional[str] = None, sort_dir: Optional[str] = None
    ) -> List[WeekendStartingGridItem]: ...

    @abstractmethod
    def get_qualifying(
        self, year: int, round_no: int, sort_by: Optional[str] = None, sort_dir: Optional[str] = None
    ) -> List[WeekendQualifyingItem]: ...

    @abstractmethod
    def get_sprint_qualifying(
        self, year: int, round_no: int, sort_by: Optional[str] = None, sort_dir: Optional[str] = None
    ) -> List[WeekendSprintQualifyingItem]: ...

    @abstractmethod
    def get_sprint_results(
        self, year: int, round_no: int, sort_by: Optional[str] = None, sort_dir: Optional[str] = None
    ) -> List[WeekendSprintResultItem]: ...

    @abstractmethod
    def get_pit_stops(
        self, year: int, round_no: int, sort_by: Optional[str] = None, sort_dir: Optional[str] = None
    ) -> List[WeekendPitStopItem]: ...

    @abstractmethod
    def get_practice(
        self,
        year: int,
        round_no: int,
        session: str = "FP1",
        sort_by: Optional[str] = None,
        sort_dir: Optional[str] = None,
    ) -> List[WeekendPracticeItem]: ...
