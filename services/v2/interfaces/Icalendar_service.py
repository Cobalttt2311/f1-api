from abc import ABC, abstractmethod
from typing import List, Optional
from models.v2.calendar import (
    CalendarRoundDetailResponse,
    CalendarRoundsResponse,
    PracticeViewResponse,
    SprintViewItem,
)


class ICalendarServiceV2(ABC):
    @abstractmethod
    def get_rounds(self, year: int) -> CalendarRoundsResponse: ...

    @abstractmethod
    def get_round_detail(
        self, year: int, round_no: int, tz: str = "WIB"
    ) -> Optional[CalendarRoundDetailResponse]: ...

    @abstractmethod
    def get_practices_view(
        self, year: int, round_no: int, tz: str = "WIB"
    ) -> PracticeViewResponse: ...

    @abstractmethod
    def get_sprints_view(self, year: int, tz: str = "WIB") -> List[SprintViewItem]: ...
