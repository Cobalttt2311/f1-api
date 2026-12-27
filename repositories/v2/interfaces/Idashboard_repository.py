from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class IDashboardRepositoryV2(ABC):
    @abstractmethod
    def get_season_schedule_rows(self, year: int) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_top_drivers(self, year: int, limit: int = 5) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_top_constructor(self, year: int) -> Optional[Dict[str, Any]]: ...
