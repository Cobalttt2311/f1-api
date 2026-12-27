from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class ISeasonInsightsRepositoryV2(ABC):
    @abstractmethod
    def get_hall_of_fame_cards(self) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_hall_of_fame_detail(self, slug: str) -> Optional[Dict[str, Any]]: ...

    @abstractmethod
    def get_teammate_qualifying_raw(self, year: int) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_chart_standings_meta(self, year: int) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_metric_rows(self, metric: str, year: int, limit: int = 50) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_driver_form(self, year: int) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_points_progression(self, year: int) -> List[Dict[str, Any]]: ...

    @abstractmethod
    def get_last_sync(self) -> Optional[Dict[str, Any]]: ...

    @abstractmethod
    def get_all_seasons(self) -> List[int]: ...
