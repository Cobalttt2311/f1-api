from abc import ABC, abstractmethod
from typing import Optional
from models.v2.standings import (
    ConstructorStandingsBoardResponse,
    DriverStandingsBoardResponse,
)


class IStandingsServiceV2(ABC):
    @abstractmethod
    def get_drivers_board(
        self, year: int, sort_by: Optional[str] = None, sort_dir: Optional[str] = None
    ) -> DriverStandingsBoardResponse: ...

    @abstractmethod
    def get_constructors_board(
        self, year: int, sort_by: Optional[str] = None, sort_dir: Optional[str] = None
    ) -> ConstructorStandingsBoardResponse: ...
