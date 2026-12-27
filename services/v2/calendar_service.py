from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple
from core.cache import ttl_cached
from helpers.date_helper import DateHelper
from models.v2.calendar import (
    CalendarNextSession,
    CalendarRoundDetailResponse,
    CalendarRoundListItem,
    CalendarRoundsResponse,
    CalendarSessionItem,
    PracticeTimetableSession,
    PracticeViewDetail,
    PracticeViewResponse,
    RoundOptionItem,
    SprintViewItem,
)
from repositories.v2.calendar_repository import CalendarRepositoryV2
from repositories.v2.interfaces.Icalendar_repository import ICalendarRepositoryV2
from services.v2.interfaces.Icalendar_service import ICalendarServiceV2

SHORT_MONTHS = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]


def _clean_val(val) -> Optional[str]:
    if not val:
        return None
    s = str(val).strip()
    if not s or s == "-" or "\\N" in s or s.lower() == "null":
        return None
    return s


def _parse_short_date(date_str: Optional[str]) -> Optional[Tuple[int, str]]:
    d = _clean_val(date_str)
    if not d:
        return None
    parts = d.split("-")
    if len(parts) != 3:
        return None
    try:
        m_idx = int(parts[1]) - 1
        day = int(parts[2])
        if 0 <= m_idx <= 11:
            return day, SHORT_MONTHS[m_idx]
    except ValueError:
        return None
    return None


def format_weekend_range(race: Dict) -> str:
    if not race:
        return "-"
    end_str = _clean_val(race.get("race_date"))
    start_str = (
        _clean_val(race.get("fp1_date"))
        or _clean_val(race.get("fp2_date"))
        or _clean_val(race.get("fp3_date"))
        or _clean_val(race.get("sprint_date"))
        or _clean_val(race.get("quali_date"))
    )
    s = _parse_short_date(start_str)
    e = _parse_short_date(end_str)
    if s and e:
        if s[1] == e[1]:
            return f"{e[0]} {e[1]}" if s[0] == e[0] else f"{s[0]} - {e[0]} {e[1]}"
        return f"{s[0]} {s[1]} - {e[0]} {e[1]}"
    if e:
        return f"{e[0]} {e[1]}"
    if s:
        return f"{s[0]} {s[1]}"
    return end_str or start_str or "-"


def _parse_session_ts_ms(date_str: Optional[str], time_utc: Optional[str]) -> Optional[int]:
    d = _clean_val(date_str)
    if not d:
        return None
    t = _clean_val(time_utc)
    if not t:
        t = "12:00:00"
    else:
        t = t.rstrip("Zz").split(".")[0]
        if len(t) == 5:
            t = f"{t}:00"
    try:
        dt = datetime.strptime(f"{d}T{t}", "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
        return int(dt.timestamp() * 1000)
    except ValueError:
        return None


def _get_weekend_bounds(race: Dict) -> Tuple[Optional[str], Optional[str]]:
    dates = [
        d for d in [
            _clean_val(race.get("fp1_date")),
            _clean_val(race.get("fp2_date")),
            _clean_val(race.get("fp3_date")),
            _clean_val(race.get("sprint_date")),
            _clean_val(race.get("quali_date")),
            _clean_val(race.get("race_date")),
        ] if d
    ]
    if not dates:
        return None, None
    dates.sort()
    return dates[0], (_clean_val(race.get("race_date")) or dates[-1])


def _format_tz_time(utc_time: Optional[str], date_str: Optional[str], tz: str) -> str:
    clean_utc = _clean_val(utc_time)
    if not clean_utc:
        return "-"
    if str(tz or "WIB").upper() == "UTC":
        return clean_utc
    wib = DateHelper.utc_to_wib_time(clean_utc, date_str)
    return wib or "-"


class CalendarServiceV2(ICalendarServiceV2):
    def __init__(self, repo: Optional[ICalendarRepositoryV2] = None):
        self.repo = repo or CalendarRepositoryV2()

    @ttl_cached("v2_calendar_rounds", year_arg_index=0)
    def get_rounds(self, year: int) -> CalendarRoundsResponse:
        rows = self.repo.get_season_races_full_dates(year)
        if not rows:
            return CalendarRoundsResponse()

        today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)

        # Next race & default selection
        next_race = None
        for r in rows:
            _, end_d = _get_weekend_bounds(r)
            if end_d and end_d >= today_str:
                next_race = r
                break
        if next_race is None:
            next_race = rows[-1]

        # Next upcoming session across the whole season
        upcoming_sessions: List[Tuple[int, CalendarNextSession]] = []
        for r in rows:
            has_sprint = bool(r.get("has_sprint"))
            cand = [
                ("FP1", r.get("fp1_date"), r.get("fp1_time_utc")),
            ]
            if not has_sprint:
                cand.append(("FP2", r.get("fp2_date"), r.get("fp2_time_utc")))
                cand.append(("FP3", r.get("fp3_date"), r.get("fp3_time_utc")))
            if has_sprint or _clean_val(r.get("sprint_date")) or _clean_val(r.get("sprint_time_utc")):
                cand.append(("Sprint", _clean_val(r.get("sprint_date")) or _clean_val(r.get("quali_date")), r.get("sprint_time_utc")))
            cand.append(("Qualifying", r.get("quali_date"), r.get("quali_time_utc")))
            cand.append(("Race", r.get("race_date"), r.get("race_time_utc")))

            for label, d_val, t_val in cand:
                ts = _parse_session_ts_ms(d_val, t_val)
                if ts is not None and ts > now_ms:
                    upcoming_sessions.append(
                        (
                            ts,
                            CalendarNextSession(
                                label=label,
                                grand_prix_name=r["grand_prix_name"],
                                circuit_name=r["circuit_name"],
                                country=r.get("country"),
                                location=r.get("location"),
                                timestamp_utc_ms=ts,
                            ),
                        )
                    )
        upcoming_sessions.sort(key=lambda x: x[0])
        next_session = upcoming_sessions[0][1] if upcoming_sessions else None

        round_items: List[CalendarRoundListItem] = []
        for r in rows:
            start_d, end_d = _get_weekend_bounds(r)
            is_live = bool(start_d and end_d and start_d <= today_str <= end_d)
            is_completed = (not is_live) and bool(r.get("race_date") and r["race_date"] < today_str)
            is_next = (not is_live) and (not is_completed) and (next_race["round"] == r["round"])
            status = "live" if is_live else ("next" if is_next else ("completed" if is_completed else "scheduled"))

            round_items.append(
                CalendarRoundListItem(
                    round=r["round"],
                    grand_prix_name=r["grand_prix_name"],
                    circuit_name=r["circuit_name"],
                    country=r.get("country"),
                    location=r.get("location"),
                    weekend_range=format_weekend_range(r),
                    status=status,
                )
            )

        return CalendarRoundsResponse(
            default_round=next_race["round"],
            next_session=next_session,
            rounds=round_items,
        )

    @ttl_cached("v2_calendar_detail", year_arg_index=0)
    def get_round_detail(self, year: int, round_no: int, tz: str = "WIB") -> Optional[CalendarRoundDetailResponse]:
        r = self.repo.get_round_detail(year, round_no)
        if not r:
            return None

        has_sprint = bool(r.get("has_sprint"))
        sessions: List[CalendarSessionItem] = []

        def add_sess(key: str, label: str, d_raw, t_raw, is_main: bool = False, is_sprint: bool = False):
            d_val = _clean_val(d_raw)
            parsed = _parse_short_date(d_val)
            time_str = _format_tz_time(t_raw, d_val, tz)
            sessions.append(
                CalendarSessionItem(
                    key=key,
                    label=label,
                    day=f"{parsed[0]:02d}" if parsed else "--",
                    month=parsed[1].upper() if parsed else "TBD",
                    time_display=time_str if time_str and time_str != "-" else "TBA",
                    is_main=is_main,
                    is_sprint=is_sprint,
                )
            )

        if _clean_val(r.get("fp1_date")) or _clean_val(r.get("fp1_time_utc")):
            add_sess("fp1", "Practice 1", r.get("fp1_date"), r.get("fp1_time_utc"))
        if not has_sprint and (_clean_val(r.get("fp2_date")) or _clean_val(r.get("fp2_time_utc"))):
            add_sess("fp2", "Practice 2", r.get("fp2_date"), r.get("fp2_time_utc"))
        if not has_sprint and (_clean_val(r.get("fp3_date")) or _clean_val(r.get("fp3_time_utc"))):
            add_sess("fp3", "Practice 3", r.get("fp3_date"), r.get("fp3_time_utc"))
        if has_sprint or _clean_val(r.get("sprint_date")) or _clean_val(r.get("sprint_time_utc")):
            add_sess(
                "sprint",
                "Sprint",
                _clean_val(r.get("sprint_date")) or _clean_val(r.get("quali_date")),
                r.get("sprint_time_utc"),
                is_sprint=True,
            )
        if _clean_val(r.get("quali_date")) or _clean_val(r.get("quali_time_utc")):
            add_sess("quali", "Qualifying", r.get("quali_date"), r.get("quali_time_utc"))
        add_sess("race", "Race", r.get("race_date"), r.get("race_time_utc"), is_main=True)

        return CalendarRoundDetailResponse(
            round=r["round"],
            total_rounds=int(r.get("total_rounds") or 0),
            grand_prix_name=r["grand_prix_name"],
            circuit_name=r["circuit_name"],
            location=r.get("location"),
            country=r.get("country"),
            has_sprint=has_sprint,
            weekend_range=format_weekend_range(r),
            circuit_wiki_url=r.get("circuit_wiki_url"),
            sessions=sessions,
        )

    @ttl_cached("v2_practices_view", year_arg_index=0)
    def get_practices_view(self, year: int, round_no: int, tz: str = "WIB") -> PracticeViewResponse:
        opts = [RoundOptionItem(**x) for x in self.repo.get_round_options(year)]
        row = self.repo.get_practice_round(year, round_no)
        if not row:
            return PracticeViewResponse(rounds_options=opts, practice=None)

        sessions = [
            PracticeTimetableSession(
                code="Practice 1",
                title="Free Practice 1 (FP1)",
                date=_clean_val(row.get("fp1_date")) or "TBA",
                time_display=_format_tz_time(row.get("fp1_time_utc"), row.get("fp1_date"), tz),
                desc="Opening 60-minute baseline setup & aero correlation session",
            ),
            PracticeTimetableSession(
                code="Practice 2",
                title="Free Practice 2 (FP2)",
                date=_clean_val(row.get("fp2_date")) or "TBA",
                time_display=_format_tz_time(row.get("fp2_time_utc"), row.get("fp2_date"), tz),
                desc="Qualifying low-fuel simulation & long-run race pace program",
            ),
            PracticeTimetableSession(
                code="Practice 3",
                title="Free Practice 3 (FP3)",
                date=_clean_val(row.get("fp3_date")) or "TBA",
                time_display=_format_tz_time(row.get("fp3_time_utc"), row.get("fp3_date"), tz),
                desc="Final 60-minute fine-tuning prior to Parc Fermé & Qualifying",
            ),
        ]

        return PracticeViewResponse(
            rounds_options=opts,
            practice=PracticeViewDetail(
                round=row["round"],
                grand_prix_name=row["grand_prix_name"],
                circuit_name=row["circuit_name"],
                country=row.get("country"),
                race_wiki_url=row.get("race_wiki_url"),
                sessions=sessions,
            ),
        )

    @ttl_cached("v2_sprints_view", year_arg_index=0)
    def get_sprints_view(self, year: int, tz: str = "WIB") -> List[SprintViewItem]:
        rows = self.repo.get_sprint_weekends(year)
        return [
            SprintViewItem(
                round=r["round"],
                grand_prix_name=r["grand_prix_name"],
                circuit_name=r["circuit_name"],
                country=r.get("country"),
                race_wiki_url=r.get("race_wiki_url"),
                sprint_date=_clean_val(r.get("sprint_date")),
                sprint_time_display=_format_tz_time(r.get("sprint_time_utc"), r.get("sprint_date"), tz),
                main_race_date=_clean_val(r.get("main_race_date")),
                main_race_time_display=_format_tz_time(r.get("main_race_time_utc"), r.get("main_race_date"), tz),
            )
            for r in rows
        ]
