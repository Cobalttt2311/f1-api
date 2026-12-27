from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class ICalendarRepositoryV2(ABC):
    @abstractmethod
    def get_season_races_full_dates(self, year: int) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_round_detail(self, year: int, round_no: int) -> Optional[Dict[str, Any]]: ...

    @abstractmethod
    def get_round_options(self, year: int) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_practice_round(self, year: int, round_no: int) -> Optional[Dict[str, Any]]: ...

    @abstractmethod
    def get_sprint_weekends(self, year: int) -> List[Dict[str, Any]]: ...
