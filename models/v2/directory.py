from typing import List, Optional
from pydantic import BaseModel


class SeasonDriverCardItem(BaseModel):
    driver_id: int
    permanent_number: Optional[str] = None
    driver_code: Optional[str] = None
    driver_name: str
    first_name: str = ""
    last_name: str = ""
    team_name: str
    nationality: Optional[str] = None
    total_points: float = 0.0
    driver_wiki_url: Optional[str] = None


class DriverDirectoryItem(BaseModel):
    driver_id: int
    permanent_number: Optional[str] = None
    driver_code: Optional[str] = None
    full_name: str
    nationality: Optional[str] = None
    driver_wiki_url: Optional[str] = None


class DriverProfileV2Response(BaseModel):
    driver_id: int
    full_name: str
    driver_code: Optional[str] = None
    permanent_number: Optional[str] = None
    birth_date_formatted: str = "-"
    nationality: Optional[str] = None
    driver_wiki_url: Optional[str] = None
    total_races_entered: int = 0
    total_career_wins: int = 0
    total_career_podiums: int = 0
    total_career_points: float = 0.0
    total_career_poles: int = 0
    total_fastest_laps: int = 0
    total_dnfs: int = 0
    world_championships: int = 0
    highest_grid: Optional[int] = None
    seasons_active: Optional[str] = None
    teams_list: List[str] = []
    season_year: Optional[int] = None
    season_position: Optional[int] = None
    season_position_badge: str = "—"
    season_position_ordinal: str = "-"
    season_points: Optional[float] = None
    season_team: Optional[str] = None


class ConstructorDriverChip(BaseModel):
    driver_name: str
    driver_code: Optional[str] = None
    driver_wiki_url: Optional[str] = None


class SeasonConstructorCardItem(BaseModel):
    constructor_name: str
    nationality: Optional[str] = None
    total_points: float = 0.0
    constructor_wiki_url: Optional[str] = None
    drivers: List[ConstructorDriverChip] = []


class ConstructorDirectoryItem(BaseModel):
    constructor_id: int
    constructor_name: str
    constructor_nationality: Optional[str] = None
    constructor_wiki_url: Optional[str] = None


class CircuitDirectoryCardItem(BaseModel):
    circuit_id: int
    circuit_name: str
    location: Optional[str] = None
    country: Optional[str] = None
    altitude_meters: Optional[int] = None


class CircuitWinnerItem(BaseModel):
    year: int
    grand_prix_name: str
    winner_name: str
    winning_team: str
    winning_time: str = "—"
    race_wiki_url: Optional[str] = None
    driver_wiki_url: Optional[str] = None
    constructor_wiki_url: Optional[str] = None


class CircuitDetailV2Response(BaseModel):
    circuit_id: int
    circuit_name: str
    location: Optional[str] = None
    country: Optional[str] = None
    circuit_wiki_url: Optional[str] = None
    first_grand_prix: Optional[int] = None
    number_of_gps: int = 0
    length_km: Optional[float] = None
    length_display: str = "—"
    lap_record_time: Optional[str] = None
    lap_record_driver: Optional[str] = None
    lap_record_year: Optional[int] = None
    winners_history: List[CircuitWinnerItem] = []
