from pydantic import BaseModel
from typing import List, Optional


class TelemetryAvailableRound(BaseModel):
    round: int
    grand_prix_name: Optional[str] = None
    circuit_name: Optional[str] = None
    location: Optional[str] = None
    country: Optional[str] = None
    circuit_id: Optional[int] = None
    race_date: Optional[str] = None


class TelemetryWeather(BaseModel):
    session_type: str
    air_temp_avg: Optional[float] = None
    track_temp_avg: Optional[float] = None
    humidity_avg: Optional[float] = None
    wind_speed_avg: Optional[float] = None
    rainfall: bool = False


class TelemetryDriverOption(BaseModel):
    driver_id: Optional[int] = None
    driver_code: str
    driver_name: Optional[str] = None
    team_name: Optional[str] = None
    lap_number: Optional[int] = None
    lap_time_ms: Optional[float] = None
    lap_time_str: Optional[str] = None


class TelemetryOverview(BaseModel):
    year: int
    round: int
    session: str
    weather: Optional[TelemetryWeather] = None
    drivers: List[TelemetryDriverOption] = []


class TelemetryPoint(BaseModel):
    d: float
    t: Optional[float] = None
    s: Optional[float] = None
    th: Optional[float] = None
    b: bool = False
    g: Optional[int] = None
    x: Optional[float] = None
    y: Optional[float] = None


class CircuitCorner(BaseModel):
    number: Optional[int] = None
    letter: Optional[str] = ""
    distance: Optional[float] = None
    x: Optional[float] = None
    y: Optional[float] = None


class DriverLapTelemetry(BaseModel):
    driver_id: Optional[int] = None
    driver_code: str
    driver_name: Optional[str] = None
    team_name: Optional[str] = None
    lap_number: Optional[int] = None
    lap_time_ms: Optional[float] = None
    lap_time_str: Optional[str] = None
    points: List[TelemetryPoint] = []


class LapComparisonResponse(BaseModel):
    year: int
    round: int
    session: str
    corners: List[CircuitCorner] = []
    drivers: List[DriverLapTelemetry] = []


class TyreStintItem(BaseModel):
    driver_id: Optional[int] = None
    driver_code: str
    driver_name: Optional[str] = None
    stint_number: int
    compound: Optional[str] = None
    lap_start: Optional[int] = None
    lap_end: Optional[int] = None
    tyre_life: Optional[int] = None
    fresh_tyre: Optional[bool] = None


class SectorSpeedItem(BaseModel):
    driver_id: Optional[int] = None
    driver_code: str
    driver_name: Optional[str] = None
    team_name: Optional[str] = None
    best_lap_ms: Optional[float] = None
    best_lap_str: Optional[str] = None
    best_s1_ms: Optional[float] = None
    best_s2_ms: Optional[float] = None
    best_s3_ms: Optional[float] = None
    speed_i1: Optional[float] = None
    speed_i2: Optional[float] = None
    speed_fl: Optional[float] = None
    speed_st: Optional[float] = None
    is_purple_s1: bool = False
    is_purple_s2: bool = False
    is_purple_s3: bool = False


class PracticeResultItem(BaseModel):
    session_type: str
    position: Optional[int] = None
    driver_id: Optional[int] = None
    car_number: Optional[int] = None
    driver_code: str
    driver_name: Optional[str] = None
    driver_wiki_url: Optional[str] = None
    constructor_id: Optional[int] = None
    team_name: Optional[str] = None
    constructor_wiki_url: Optional[str] = None
    best_lap_ms: Optional[float] = None
    best_lap_str: Optional[str] = None
    gap_str: Optional[str] = None
    compound: Optional[str] = None
    laps_completed: Optional[int] = None


class RaceLapCellItem(BaseModel):
    driver_id: Optional[int] = None
    driver_code: str
    driver_name: Optional[str] = None
    team_name: Optional[str] = None
    position_order: Optional[int] = None
    lap_number: int
    lap_time_ms: Optional[float] = None
    lap_time_sec: Optional[float] = None
    lap_time_str: Optional[str] = None
    is_pit_out: bool = False
    is_pit_in: bool = False
    compound: Optional[str] = None


class SprintQualifyingItem(BaseModel):
    position: Optional[int] = None
    driver_id: Optional[int] = None
    car_number: Optional[int] = None
    driver_code: str
    driver_name: Optional[str] = None
    driver_wiki_url: Optional[str] = None
    constructor_id: Optional[int] = None
    team_name: Optional[str] = None
    constructor_wiki_url: Optional[str] = None
    sq1_ms: Optional[float] = None
    sq1_str: Optional[str] = None
    sq2_ms: Optional[float] = None
    sq2_str: Optional[str] = None
    sq3_ms: Optional[float] = None
    sq3_str: Optional[str] = None
