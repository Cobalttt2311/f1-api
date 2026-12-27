from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class HallOfFameCardItem(BaseModel):
    slug: str
    driver_name: str
    image_path: Optional[str] = None


class HallOfFameDetailItem(BaseModel):
    slug: str
    driver_name: str
    nationality: Optional[str] = None
    image_path: Optional[str] = None
    bio: Optional[str] = None


class TeammateH2HItem(BaseModel):
    team_name: str
    team_color: str
    driver_1: str
    d1_first: str = ""
    d1_last: str = ""
    driver_2: str
    d2_first: str = ""
    d2_last: str = ""
    d1_wins: int = 0
    d2_wins: int = 0
    d1_pct: int = 50
    meta: str = "QUALI H2H"


class SeasonInsightsTableResponse(BaseModel):
    columns: List[str] = []
    rows: List[Dict[str, Any]] = []


class ChartStandingMeta(BaseModel):
    driver_name: str
    driver_code: Optional[str] = None
    team_name: str = ""
    championship_rank: int = 99
    total_points: float = 0.0


class SeasonInsightsChartBundleResponse(BaseModel):
    rows: List[Dict[str, Any]] = []
    standings: List[ChartStandingMeta] = []
