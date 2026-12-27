from abc import ABC, abstractmethod
from typing import List, Optional
from models.v2.dashboard import (
    DashboardScheduleItem,
    DashboardSpotlight,
    DashboardTopConstructorItem,
    DashboardTopDriverItem,
)


class IDashboardServiceV2(ABC):
    @abstractmethod
    def get_spotlight(self, year: int) -> Optional[DashboardSpotlight]: ...

    @abstractmethod
    def get_schedule(self, year: int) -> List[DashboardScheduleItem]: ...

    @abstractmethod
    def get_top_drivers(self, year: int, limit: int = 5) -> List[DashboardTopDriverItem]: ...

    @abstractmethod
    def get_top_constructor(self, year: int) -> Optional[DashboardTopConstructorItem]: ...
