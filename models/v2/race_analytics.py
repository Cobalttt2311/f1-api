from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class RaceAnalyticsRoundItem(BaseModel):
    round: int
    grand_prix_name: Optional[str] = None
    circuit_name: Optional[str] = None
    location: Optional[str] = None
    country: Optional[str] = None
    circuit_id: Optional[int] = None


class RaceAnalyticsRoundsResponse(BaseModel):
    has_fastf1: bool = False
    rounds: List[RaceAnalyticsRoundItem] = []


class QualifyingWeather(BaseModel):
    air_temp_avg: Optional[float] = None
    track_temp_avg: Optional[float] = None
    humidity_avg: Optional[float] = None
    rainfall: bool = False


class QualifyingDriverOption(BaseModel):
    driver_code: str
    driver_name: str
    team_name: str = ""
    lap_time_ms: Optional[float] = None
    lap_time_str: Optional[str] = None


class TimingTowerSectorBar(BaseModel):
    status: str
    time_str: str


class QualifyingTimingTowerRow(BaseModel):
    driver_code: str
    driver_name: str
    last_name: str
    team_name: str
    team_color: str
    best_ms: Optional[float] = None
    best_lap_str: str = "-"
    is_global_best: bool = False
    gap_str: str = ""
    s1: Optional[TimingTowerSectorBar] = None
    s2: Optional[TimingTowerSectorBar] = None
    s3: Optional[TimingTowerSectorBar] = None
    compound: Optional[str] = None
    compound_short: Optional[str] = None
    compound_label: Optional[str] = None
    compound_color: Optional[str] = None
    tyre_age: Optional[int] = None
    total_laps: int = 0


class QualifyingMetaResponse(BaseModel):
    year: int
    round: int
    weather: Optional[QualifyingWeather] = None
    driver_options: List[QualifyingDriverOption] = []
    timing_tower: List[QualifyingTimingTowerRow] = []
    show_tyre_col: bool = False
    show_laps_col: bool = False


class LapBreakdown(BaseModel):
    full_throttle: int = 0
    heavy_braking: int = 0
    cornering: int = 0


class SectorStripCell(BaseModel):
    label: str
    ms: Optional[float] = None
    formatted: str = "--.---"
    start_ms: float = 0.0
    end_ms: float = 0.0
    tone: str = "is-yellow"


class ComparisonTracePoint(BaseModel):
    d: float
    t: float
    s: float
    th: float
    b: bool = False
    delta: float = 0.0


class ComparisonDriverItem(BaseModel):
    driver_code: str
    driver_name: str
    first_name: str = ""
    last_name: str = ""
    team_name: str = ""
    pos_idx: int = 1
    lap_time_ms: Optional[float] = None
    lap_time_str: str = "-"
    gap_ms: Optional[float] = None
    gap_str: str = "-"
    color: str = "#e10600"
    breakdown: LapBreakdown
    sectors: Optional[List[SectorStripCell]] = None
    points: List[ComparisonTracePoint] = []


class CornerZoneItem(BaseModel):
    d_start: float
    d_end: float
    d_center: float
    speed_class: str


class TrackMapSegment(BaseModel):
    x1: float
    y1: float
    x2: float
    y2: float
    color: str


class TrackMapTurnLabel(BaseModel):
    key: str
    text: str
    px: float
    py: float
    lx: float
    ly: float


class TrackMapGeometry(BaseModel):
    w: int
    h: int
    full_path_d: str
    segments: List[TrackMapSegment] = []
    turn_labels: List[TrackMapTurnLabel] = []


class QualifyingComparisonV2Response(BaseModel):
    year: int
    round: int
    max_time_ms: float = 0.0
    max_dist: float = 0.0
    min_speed: int = 50
    max_speed: int = 340
    min_delta: float = -0.1
    max_delta: float = 0.2
    corners: List[Dict[str, Any]] = []
    corner_zones: List[CornerZoneItem] = []
    track_map: Optional[TrackMapGeometry] = None
    drivers: List[ComparisonDriverItem] = []


class SessionOption(BaseModel):
    value: str
    label: str


class StintBarItem(BaseModel):
    stint_number: int
    compound: Optional[str] = None
    compound_label: str
    compound_short: str
    compound_color: str
    compound_icon: Optional[str] = None
    lap_start: int
    lap_end: int
    laps: int
    fresh_tyre: Optional[bool] = None
    left_pct: float
    width_pct: float
    show_stop_badge: bool = False


class DriverStintsRow(BaseModel):
    driver_code: str
    driver_name: str
    team_name: str = ""
    finish_pos: int
    stints: List[StintBarItem] = []


class AxisTickItem(BaseModel):
    lap: int
    left_pct: float


class CompoundLegendItem(BaseModel):
    label: str
    short: str
    color: str
    icon: Optional[str] = None


class TyreStrategyV2Response(BaseModel):
    active_session: str = "R"
    available_sessions: List[SessionOption] = []
    max_lap: int = 1
    total_pit_stops: int = 0
    axis_ticks: List[AxisTickItem] = []
    grid_lines: List[AxisTickItem] = []
    compounds_legend: List[CompoundLegendItem] = []
    drivers: List[DriverStintsRow] = []


class LapMatrixCell(BaseModel):
    sec: Optional[float] = None
    time_str: str = "-"
    is_po: bool = False
    status: str = "empty"
    compound: Optional[str] = None


class LapMatrixDriverRow(BaseModel):
    driver_code: str
    driver_name: str
    last_name: str
    team_name: str = ""
    team_color: str = "#64748b"
    position_order: int = 99
    best_sec: Optional[float] = None
    laps: Dict[str, LapMatrixCell] = {}


class LaptimeRecordsV2Response(BaseModel):
    active_session: str = "R"
    session_label: str = "Race"
    available_sessions: List[SessionOption] = []
    max_lap: int = 0
    global_best_sec: Optional[float] = None
    drivers: List[LapMatrixDriverRow] = []


class LapChartDriverItem(BaseModel):
    name: str
    code: str
    last_name: str
    team: str = ""
    color: str
    lap_nums: List[int] = []
    positions: Dict[str, int] = {}
    first_lap: int = 1
    last_lap: int = 1
    start_pos: int = 99
    end_pos: int = 99
    final_rank: int = 99
    is_dnf: bool = False
    finish_ordinal: str = ""


class LapChartV2Response(BaseModel):
    grand_prix_name: str
    round: int
    max_lap: int = 0
    row_count: int = 20
    driver_count: int = 0
    drivers: List[LapChartDriverItem] = []
    left_order: List[str] = []
    right_order: List[str] = []
