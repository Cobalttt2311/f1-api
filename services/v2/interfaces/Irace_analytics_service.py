from abc import ABC, abstractmethod
from typing import Optional
from models.v2.race_analytics import (
    LapChartV2Response,
    LaptimeRecordsV2Response,
    QualifyingComparisonV2Response,
    QualifyingMetaResponse,
    RaceAnalyticsRoundsResponse,
    TyreStrategyV2Response,
)


class IRaceAnalyticsServiceV2(ABC):
    @abstractmethod
    def get_rounds(self, year: int) -> RaceAnalyticsRoundsResponse: ...

    @abstractmethod
    def get_qualifying_meta(
        self, year: int, round_no: int, sort_dir: str = "asc"
    ) -> QualifyingMetaResponse: ...

    @abstractmethod
    def get_qualifying_comparison(
        self, year: int, round_no: int, drivers: Optional[str] = None
    ) -> QualifyingComparisonV2Response: ...

    @abstractmethod
    def get_tyre_strategy(
        self, year: int, round_no: int, session: str = "R"
    ) -> TyreStrategyV2Response: ...

    @abstractmethod
    def get_laptime_records(
        self, year: int, round_no: int, session: str = "R"
    ) -> LaptimeRecordsV2Response: ...

    @abstractmethod
    def get_lap_chart(self, year: int, round_no: int) -> LapChartV2Response: ...
