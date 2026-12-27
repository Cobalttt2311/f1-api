from typing import List, Optional
from core.cache import ttl_cached
from models.v2.calendar import RoundOptionItem
from models.v2.weekend_hub import (
    WeekendActiveRace,
    WeekendHeaderResponse,
    WeekendPitStopItem,
    WeekendPracticeItem,
    WeekendQualifyingItem,
    WeekendRaceResultItem,
    WeekendSprintQualifyingItem,
    WeekendSprintResultItem,
    WeekendStartingGridItem,
    WeekendTabOption,
)
from repositories.v2.interfaces.Iweekend_hub_repository import IWeekendHubRepositoryV2
from repositories.v2.weekend_hub_repository import WeekendHubRepositoryV2
from services.v2.calendar_service import format_weekend_range
from services.v2.interfaces.Iweekend_hub_service import IWeekendHubServiceV2
from utils.query_helpers import format_ms_to_lap_str


class WeekendHubServiceV2(IWeekendHubServiceV2):
    def __init__(self, repo: Optional[IWeekendHubRepositoryV2] = None):
        self.repo = repo or WeekendHubRepositoryV2()

    @ttl_cached("v2_wh_header", year_arg_index=0)
    def get_header(self, year: int, round_no: int) -> WeekendHeaderResponse:
        rows = self.repo.get_season_rounds_banner(year)
        if not rows:
            return WeekendHeaderResponse()

        options = [RoundOptionItem(round=r["round"], grand_prix_name=r["grand_prix_name"]) for r in rows]
        selected = next((r for r in rows if int(r["round"]) == int(round_no)), rows[0])
        has_sprint = bool(selected.get("has_sprint"))

        tabs: List[WeekendTabOption] = [
            WeekendTabOption(id="race-results", label="Race Results"),
            WeekendTabOption(id="official-grid", label="Official Starting Grid"),
            WeekendTabOption(id="qualifying", label="Qualifying"),
        ]
        if has_sprint:
            tabs.extend([
                WeekendTabOption(id="sprint-qualifying", label="Sprint Qualifying"),
                WeekendTabOption(id="sprint-results", label="Sprint Results"),
            ])
        tabs.append(WeekendTabOption(id="pit-stops", label="Pit Stop Summary"))

        # Free Practice tabs only for 2026+ seasons (FP1 always, FP2 & FP3 on non-sprint weekends)
        if year >= 2026:
            tabs.append(WeekendTabOption(id="fp1", label="Free Practice 1"))
            if not has_sprint:
                tabs.append(WeekendTabOption(id="fp2", label="Free Practice 2"))
                tabs.append(WeekendTabOption(id="fp3", label="Free Practice 3"))

        return WeekendHeaderResponse(
            rounds_options=options,
            active_race=WeekendActiveRace(
                round=selected["round"],
                grand_prix_name=selected["grand_prix_name"],
                circuit_name=selected["circuit_name"],
                location=selected.get("location"),
                country=selected.get("country"),
                has_sprint=has_sprint,
                weekend_range=format_weekend_range(selected).upper(),
                race_wiki_url=selected.get("race_wiki_url"),
                circuit_wiki_url=selected.get("circuit_wiki_url"),
            ),
            available_tabs=tabs,
        )

    @ttl_cached("v2_wh_race_results", year_arg_index=0)
    def get_race_results(
        self, year: int, round_no: int, sort_by: Optional[str] = None, sort_dir: Optional[str] = None
    ) -> List[WeekendRaceResultItem]:
        rows = self.repo.get_race_results(year, round_no, sort_by, sort_dir)
        items: List[WeekendRaceResultItem] = []
        for idx, r in enumerate(rows):
            is_fl = str(r.get("fastest_lap_rank")) == "1"
            time_or_retired = r.get("race_time_or_gap") or r.get("status") or "Finished"
            items.append(
                WeekendRaceResultItem(
                    finish_position=str(r.get("finish_position") or (idx + 1)),
                    car_number=str(r["car_number"]) if r.get("car_number") not in (None, "", "\\N") else None,
                    starting_grid=int(r["starting_grid"]) if r.get("starting_grid") is not None else None,
                    driver_code=r.get("driver_code"),
                    driver_name=r.get("driver_name") or "-",
                    team_name=r.get("team_name") or "-",
                    laps_completed=int(r["laps_completed"]) if r.get("laps_completed") is not None else None,
                    time_or_retired=str(time_or_retired),
                    fastest_lap_time=str(r.get("fastest_lap_time") or "-"),
                    is_fastest_lap=is_fl,
                    points_awarded=float(r.get("points_awarded") or 0),
                    driver_wiki_url=r.get("driver_wiki_url"),
                    constructor_wiki_url=r.get("constructor_wiki_url"),
                )
            )
        return items

    @ttl_cached("v2_wh_starting_grid", year_arg_index=0)
    def get_starting_grid(
        self, year: int, round_no: int, sort_by: Optional[str] = None, sort_dir: Optional[str] = None
    ) -> List[WeekendStartingGridItem]:
        rows = self.repo.get_starting_grid(year, round_no, sort_by, sort_dir)
        items: List[WeekendStartingGridItem] = []
        for idx, g in enumerate(rows):
            grid_pos = str(g.get("starting_grid_position") or (idx + 1))
            note = str(g.get("grid_status") or "As Qualified")
            is_penalty = grid_pos == "PL" or ("Pit Lane" in note) or ("Penalty" in note)
            items.append(
                WeekendStartingGridItem(
                    starting_grid_position=grid_pos,
                    car_number=str(g["car_number"]) if g.get("car_number") not in (None, "", "\\N") else None,
                    driver_code=g.get("driver_code"),
                    driver_name=g.get("driver_name") or "-",
                    team_name=g.get("team_name") or "-",
                    qualifying_position=int(g["qualifying_position"]) if g.get("qualifying_position") is not None else None,
                    qualifying_best_lap=str(g.get("qualifying_best_lap") or "-"),
                    grid_status=note,
                    is_penalty=is_penalty,
                    driver_wiki_url=g.get("driver_wiki_url"),
                    constructor_wiki_url=g.get("constructor_wiki_url"),
                )
            )
        return items

    @ttl_cached("v2_wh_qualifying", year_arg_index=0)
    def get_qualifying(
        self, year: int, round_no: int, sort_by: Optional[str] = None, sort_dir: Optional[str] = None
    ) -> List[WeekendQualifyingItem]:
        rows = self.repo.get_qualifying(year, round_no, sort_by, sort_dir)
        return [
            WeekendQualifyingItem(
                quali_rank=int(q.get("quali_rank") or (idx + 1)),
                driver_code=q.get("driver_code"),
                driver_name=q.get("driver_name") or "-",
                team_name=q.get("team_name") or "-",
                q1_time=str(q.get("q1_time") or "-"),
                q2_time=str(q.get("q2_time") or "-"),
                q3_time=str(q.get("q3_time") or "-"),
                driver_wiki_url=q.get("driver_wiki_url"),
                constructor_wiki_url=q.get("constructor_wiki_url"),
            )
            for idx, q in enumerate(rows)
        ]

    @ttl_cached("v2_wh_sprint_quali", year_arg_index=0)
    def get_sprint_qualifying(
        self, year: int, round_no: int, sort_by: Optional[str] = None, sort_dir: Optional[str] = None
    ) -> List[WeekendSprintQualifyingItem]:
        rows = self.repo.get_sprint_qualifying(year, round_no, sort_by, sort_dir)
        return [
            WeekendSprintQualifyingItem(
                position=int(r.get("position") or (idx + 1)),
                car_number=int(r["car_number"]) if r.get("car_number") is not None else None,
                driver_code=r.get("driver_code"),
                driver_name=r.get("driver_name") or "-",
                team_name=r.get("team_name") or "-",
                sq1_str=str(r.get("sq1_str") or "-"),
                sq2_str=str(r.get("sq2_str") or "-"),
                sq3_str=str(r.get("sq3_str") or "-"),
                driver_wiki_url=r.get("driver_wiki_url"),
                constructor_wiki_url=r.get("constructor_wiki_url"),
            )
            for idx, r in enumerate(rows)
        ]

    @ttl_cached("v2_wh_sprint_results", year_arg_index=0)
    def get_sprint_results(
        self, year: int, round_no: int, sort_by: Optional[str] = None, sort_dir: Optional[str] = None
    ) -> List[WeekendSprintResultItem]:
        rows = self.repo.get_sprint_results(year, round_no, sort_by, sort_dir)
        return [
            WeekendSprintResultItem(
                finish_position=str(s.get("finish_position") or (idx + 1)),
                car_number=str(s["car_number"]) if s.get("car_number") not in (None, "", "\\N") else None,
                starting_grid=int(s["starting_grid"]) if s.get("starting_grid") is not None else None,
                driver_code=s.get("driver_code"),
                driver_name=s.get("driver_name") or "-",
                team_name=s.get("team_name") or "-",
                laps_completed=int(s["laps_completed"]) if s.get("laps_completed") is not None else None,
                time_or_retired=str(s.get("time_or_gap") or s.get("status") or "Finished"),
                points_awarded=float(s.get("points_awarded") or 0),
                driver_wiki_url=s.get("driver_wiki_url"),
                constructor_wiki_url=s.get("constructor_wiki_url"),
            )
            for idx, s in enumerate(rows)
        ]

    @ttl_cached("v2_wh_pit_stops", year_arg_index=0)
    def get_pit_stops(
        self, year: int, round_no: int, sort_by: Optional[str] = None, sort_dir: Optional[str] = None
    ) -> List[WeekendPitStopItem]:
        rows = self.repo.get_pit_stops(year, round_no, sort_by, sort_dir)
        items: List[WeekendPitStopItem] = []
        for idx, p in enumerate(rows):
            dur = p.get("stop_duration_seconds")
            dur_disp = f"{dur}s" if dur not in (None, "") else "-"
            items.append(
                WeekendPitStopItem(
                    stop_number=int(p.get("stop_number") or (idx + 1)),
                    driver_code=p.get("driver_code"),
                    driver_name=p.get("driver_name") or "-",
                    team_name=p.get("team_name") or "-",
                    lap=int(p.get("lap") or 0),
                    time_of_day_utc=str(p.get("time_of_day_utc") or "-"),
                    duration_display=dur_disp,
                    driver_wiki_url=p.get("driver_wiki_url"),
                    constructor_wiki_url=p.get("constructor_wiki_url"),
                )
            )
        return items

    @ttl_cached("v2_wh_practice", year_arg_index=0)
    def get_practice(
        self,
        year: int,
        round_no: int,
        session: str = "FP1",
        sort_by: Optional[str] = None,
        sort_dir: Optional[str] = None,
    ) -> List[WeekendPracticeItem]:
        rows = self.repo.get_practice(year, round_no, session, sort_by, sort_dir)
        if not rows:
            return []

        # Determine true P1 lap time independent of current table sort order
        valid_ms = [float(r["best_lap_ms"]) for r in rows if r.get("best_lap_ms") is not None and float(r["best_lap_ms"]) > 0]
        p1_ms = min(valid_ms) if valid_ms else None

        items: List[WeekendPracticeItem] = []
        for idx, r in enumerate(rows):
            pos = int(r["position"]) if r.get("position") is not None else (idx + 1)
            is_leader = pos == 1
            best_ms = float(r["best_lap_ms"]) if r.get("best_lap_ms") is not None else None

            if is_leader:
                time_or_gap = r.get("best_lap_str") or format_ms_to_lap_str(best_ms)
            elif p1_ms is not None and best_ms is not None and best_ms >= p1_ms:
                time_or_gap = f"+{(best_ms - p1_ms) / 1000.0:.3f}s"
            elif r.get("gap_str"):
                gs = str(r["gap_str"])
                time_or_gap = gs if gs.startswith("+") else f"+{gs}"
            else:
                time_or_gap = "-"

            items.append(
                WeekendPracticeItem(
                    position=pos,
                    car_number=int(r["car_number"]) if r.get("car_number") is not None else None,
                    driver_code=r.get("driver_code") or "",
                    driver_name=r.get("driver_name") or "-",
                    team_name=r.get("team_name") or "-",
                    time_or_gap=time_or_gap,
                    laps_completed=int(r["laps_completed"]) if r.get("laps_completed") is not None else None,
                    is_leader=is_leader,
                    driver_wiki_url=r.get("driver_wiki_url"),
                    constructor_wiki_url=r.get("constructor_wiki_url"),
                )
            )
        return items
