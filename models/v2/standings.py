from typing import List, Optional
from pydantic import BaseModel


class DriverStandingV2Item(BaseModel):
    championship_rank: int
    driver_code: Optional[str] = None
    driver_name: str
    first_name: str = ""
    last_name: str = ""
    nationality: Optional[str] = None
    nationality_code: str = "---"
    team_name: str
    total_wins: int = 0
    total_points: float = 0.0
    driver_wiki_url: Optional[str] = None
    constructor_wiki_url: Optional[str] = None


class DriverStandingsBoardResponse(BaseModel):
    podium: List[DriverStandingV2Item] = []
    items: List[DriverStandingV2Item] = []


class ConstructorStandingV2Item(BaseModel):
    championship_rank: int
    constructor_name: str
    nationality: Optional[str] = None
    nationality_code: str = "---"
    total_wins: int = 0
    total_points: float = 0.0
    constructor_wiki_url: Optional[str] = None


class ConstructorStandingsBoardResponse(BaseModel):
    podium: List[ConstructorStandingV2Item] = []
    items: List[ConstructorStandingV2Item] = []
