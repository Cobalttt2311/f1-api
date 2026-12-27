from typing import List, Optional
from pydantic import BaseModel


class CalendarNextSession(BaseModel):
    label: str
    grand_prix_name: str
    circuit_name: str
    country: Optional[str] = None
    location: Optional[str] = None
    timestamp_utc_ms: int


class CalendarRoundListItem(BaseModel):
    round: int
    grand_prix_name: str
    circuit_name: str
    country: Optional[str] = None
    location: Optional[str] = None
    weekend_range: str
    status: str  # live | next | completed | scheduled


class CalendarRoundsResponse(BaseModel):
    default_round: Optional[int] = None
    next_session: Optional[CalendarNextSession] = None
    rounds: List[CalendarRoundListItem] = []


class CalendarSessionItem(BaseModel):
    key: str
    label: str
    day: str
    month: str
    time_display: str
    is_main: bool = False
    is_sprint: bool = False


class CalendarRoundDetailResponse(BaseModel):
    round: int
    total_rounds: int
    grand_prix_name: str
    circuit_name: str
    location: Optional[str] = None
    country: Optional[str] = None
    has_sprint: bool = False
    weekend_range: str
    circuit_wiki_url: Optional[str] = None
    sessions: List[CalendarSessionItem] = []


class RoundOptionItem(BaseModel):
    round: int
    grand_prix_name: str


class PracticeTimetableSession(BaseModel):
    code: str
    title: str
    date: str
    time_display: str
    desc: str


class PracticeViewDetail(BaseModel):
    round: int
    grand_prix_name: str
    circuit_name: str
    country: Optional[str] = None
    race_wiki_url: Optional[str] = None
    sessions: List[PracticeTimetableSession] = []


class PracticeViewResponse(BaseModel):
    rounds_options: List[RoundOptionItem] = []
    practice: Optional[PracticeViewDetail] = None


class SprintViewItem(BaseModel):
    round: int
    grand_prix_name: str
    circuit_name: str
    country: Optional[str] = None
    race_wiki_url: Optional[str] = None
    sprint_date: Optional[str] = None
    sprint_time_display: str = "-"
    main_race_date: Optional[str] = None
    main_race_time_display: str = "-"
