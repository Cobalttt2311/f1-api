from typing import List, Optional
from pydantic import BaseModel


class DashboardSpotlight(BaseModel):
    round: int
    grand_prix_name: str
    circuit_name: str
    location: Optional[str] = None
    country: Optional[str] = None
    has_sprint: bool = False
    race_date: Optional[str] = None
    is_live_now: bool = False
    is_past_season: bool = False
    target_timestamp_utc_ms: Optional[int] = None


class DashboardScheduleItem(BaseModel):
    round: int
    grand_prix_name: str
    short_gp_name: str
    circuit_name: str
    country: Optional[str] = None
    location: Optional[str] = None
    race_date: Optional[str] = None
    race_wiki_url: Optional[str] = None
    circuit_wiki_url: Optional[str] = None
    status: str = "upcoming"  # live | next | past | upcoming


class DashboardTopDriverItem(BaseModel):
    championship_rank: int
    driver_code: Optional[str] = None
    driver_name: str
    first_name: str = ""
    last_name: str = ""
    team_name: str
    total_points: float
    total_wins: int
    driver_wiki_url: Optional[str] = None
    constructor_wiki_url: Optional[str] = None


class DashboardTopConstructorItem(BaseModel):
    championship_rank: int
    constructor_name: str
    total_points: float
    total_wins: int
    constructor_wiki_url: Optional[str] = None
