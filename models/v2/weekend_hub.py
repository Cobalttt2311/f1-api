from typing import List, Optional
from pydantic import BaseModel
from models.v2.calendar import RoundOptionItem


class WeekendTabOption(BaseModel):
    id: str
    label: str


class WeekendActiveRace(BaseModel):
    round: int
    grand_prix_name: str
    circuit_name: str
    location: Optional[str] = None
    country: Optional[str] = None
    has_sprint: bool = False
    weekend_range: str = ""
    race_wiki_url: Optional[str] = None
    circuit_wiki_url: Optional[str] = None


class WeekendHeaderResponse(BaseModel):
    rounds_options: List[RoundOptionItem] = []
    active_race: Optional[WeekendActiveRace] = None
    available_tabs: List[WeekendTabOption] = []


class WeekendRaceResultItem(BaseModel):
    finish_position: str
    car_number: Optional[str] = None
    starting_grid: Optional[int] = None
    driver_code: Optional[str] = None
    driver_name: str
    team_name: str
    laps_completed: Optional[int] = None
    time_or_retired: str = "-"
    fastest_lap_time: str = "-"
    is_fastest_lap: bool = False
    points_awarded: float = 0.0
    driver_wiki_url: Optional[str] = None
    constructor_wiki_url: Optional[str] = None


class WeekendStartingGridItem(BaseModel):
    starting_grid_position: str
    car_number: Optional[str] = None
    driver_code: Optional[str] = None
    driver_name: str
    team_name: str
    qualifying_position: Optional[int] = None
    qualifying_best_lap: str = "-"
    grid_status: str = "As Qualified"
    is_penalty: bool = False
    driver_wiki_url: Optional[str] = None
    constructor_wiki_url: Optional[str] = None


class WeekendQualifyingItem(BaseModel):
    quali_rank: int
    driver_code: Optional[str] = None
    driver_name: str
    team_name: str
    q1_time: str = "-"
    q2_time: str = "-"
    q3_time: str = "-"
    driver_wiki_url: Optional[str] = None
    constructor_wiki_url: Optional[str] = None


class WeekendSprintQualifyingItem(BaseModel):
    position: int
    car_number: Optional[int] = None
    driver_code: Optional[str] = None
    driver_name: str
    team_name: str
    sq1_str: str = "-"
    sq2_str: str = "-"
    sq3_str: str = "-"
    driver_wiki_url: Optional[str] = None
    constructor_wiki_url: Optional[str] = None


class WeekendSprintResultItem(BaseModel):
    finish_position: str
    car_number: Optional[str] = None
    starting_grid: Optional[int] = None
    driver_code: Optional[str] = None
    driver_name: str
    team_name: str
    laps_completed: Optional[int] = None
    time_or_retired: str = "-"
    points_awarded: float = 0.0
    driver_wiki_url: Optional[str] = None
    constructor_wiki_url: Optional[str] = None


class WeekendPitStopItem(BaseModel):
    stop_number: int
    driver_code: Optional[str] = None
    driver_name: str
    team_name: str
    lap: int
    time_of_day_utc: str = "-"
    duration_display: str = "-"
    driver_wiki_url: Optional[str] = None
    constructor_wiki_url: Optional[str] = None


class WeekendPracticeItem(BaseModel):
    position: int
    car_number: Optional[int] = None
    driver_code: str
    driver_name: str
    team_name: str
    time_or_gap: str = "-"
    laps_completed: Optional[int] = None
    is_leader: bool = False
    driver_wiki_url: Optional[str] = None
    constructor_wiki_url: Optional[str] = None
