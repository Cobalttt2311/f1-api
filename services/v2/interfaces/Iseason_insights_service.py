from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from models.v2.season_insights import (
    HallOfFameCardItem,
    HallOfFameDetailItem,
    SeasonInsightsChartBundleResponse,
    SeasonInsightsTableResponse,
    TeammateH2HItem,
)


class ISeasonInsightsServiceV2(ABC):
    @abstractmethod
    def get_hall_of_fame_cards(self) -> List[HallOfFameCardItem]: ...

    @abstractmethod
    def get_hall_of_fame_detail(self, slug: str) -> Optional[HallOfFameDetailItem]: ...

    @abstractmethod
    def get_teammate_h2h(self, year: int) -> List[TeammateH2HItem]: ...

    @abstractmethod
    def get_insights_table(
        self,
        metric: str,
        year: int = 2026,
        sort_by: Optional[str] = None,
        sort_dir: Optional[str] = None,
    ) -> SeasonInsightsTableResponse: ...

    @abstractmethod
    def get_driver_form_bundle(self, year: int) -> SeasonInsightsChartBundleResponse: ...

    @abstractmethod
    def get_points_progression_bundle(self, year: int) -> SeasonInsightsChartBundleResponse: ...

    @abstractmethod
    def get_last_sync(self) -> Optional[Dict[str, Any]]: ...

    @abstractmethod
    def get_seasons(self) -> List[int]: ...
