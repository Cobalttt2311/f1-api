import re
from datetime import datetime, timezone
from typing import List, Optional, Tuple
from core.cache import ttl_cached
from models.v2.dashboard import (
    DashboardScheduleItem,
    DashboardSpotlight,
    DashboardTopConstructorItem,
    DashboardTopDriverItem,
)
from repositories.v2.dashboard_repository import DashboardRepositoryV2
from repositories.v2.interfaces.Idashboard_repository import IDashboardRepositoryV2
from services.v2.interfaces.Idashboard_service import IDashboardServiceV2
from utils.query_helpers import split_driver_name


def _resolve_target_race(rows: List[dict], today_str: str) -> Tuple[Optional[dict], bool, bool]:
    if not rows:
        return None, False, False
    for r in rows:
        start = r.get("fp1_date") or r.get("race_date")
        end = r.get("race_date")
        if start and end and start <= today_str <= end:
            return r, True, False
    for r in rows:
        if r.get("race_date") and r["race_date"] >= today_str:
            return r, False, False
    return rows[-1], False, True


class DashboardServiceV2(IDashboardServiceV2):
    def __init__(self, repo: Optional[IDashboardRepositoryV2] = None):
        self.repo = repo or DashboardRepositoryV2()

    @ttl_cached("v2_dash_spotlight", year_arg_index=0)
    def get_spotlight(self, year: int) -> Optional[DashboardSpotlight]:
        rows = self.repo.get_season_schedule_rows(year)
        if not rows:
            return None
        today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        target, is_live, is_past = _resolve_target_race(rows, today_str)
        if not target:
            return None

        target_ts = None
        if target.get("race_date"):
            try:
                dt = datetime.strptime(f"{target['race_date']}T12:00:00Z", "%Y-%m-%dT%H:%M:%SZ").replace(
                    tzinfo=timezone.utc
                )
                target_ts = int(dt.timestamp() * 1000)
            except Exception:
                target_ts = None

        return DashboardSpotlight(
            round=target["round"],
            grand_prix_name=target["grand_prix_name"],
            circuit_name=target["circuit_name"],
            location=target.get("location"),
            country=target.get("country"),
            has_sprint=bool(target.get("has_sprint")),
            race_date=target.get("race_date"),
            is_live_now=is_live,
            is_past_season=is_past,
            target_timestamp_utc_ms=target_ts,
        )

    @ttl_cached("v2_dash_schedule", year_arg_index=0)
    def get_schedule(self, year: int) -> List[DashboardScheduleItem]:
        rows = self.repo.get_season_schedule_rows(year)
        today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        target, is_live, _ = _resolve_target_race(rows, today_str)
        target_round = target["round"] if target else None

        items: List[DashboardScheduleItem] = []
        for r in rows:
            is_target = target_round is not None and r["round"] == target_round
            is_past = bool(r.get("race_date") and r["race_date"] < today_str)
            if is_live and is_target:
                status = "live"
            elif is_target:
                status = "next"
            elif is_past:
                status = "past"
            else:
                status = "upcoming"

            gp_name = r.get("grand_prix_name") or ""
            short_gp = re.sub(r"Grand Prix", "GP", gp_name, flags=re.IGNORECASE)

            items.append(
                DashboardScheduleItem(
                    round=r["round"],
                    grand_prix_name=gp_name,
                    short_gp_name=short_gp,
                    circuit_name=r.get("circuit_name") or "",
                    country=r.get("country"),
                    location=r.get("location"),
                    race_date=r.get("race_date"),
                    race_wiki_url=r.get("race_wiki_url"),
                    circuit_wiki_url=r.get("circuit_wiki_url"),
                    status=status,
                )
            )
        return items

    @ttl_cached("v2_dash_top_drivers", year_arg_index=0)
    def get_top_drivers(self, year: int, limit: int = 5) -> List[DashboardTopDriverItem]:
        safe_limit = max(1, min(limit, 25))
        rows = self.repo.get_top_drivers(year, safe_limit)
        items: List[DashboardTopDriverItem] = []
        for r in rows:
            first_name, last_name = split_driver_name(r.get("driver_name"), "-")
            items.append(
                DashboardTopDriverItem(
                    championship_rank=int(r["championship_rank"]),
                    driver_code=r.get("driver_code"),
                    driver_name=r.get("driver_name") or "-",
                    first_name=first_name,
                    last_name=last_name,
                    team_name=r.get("team_name") or "-",
                    total_points=float(r.get("total_points") or 0),
                    total_wins=int(r.get("total_wins") or 0),
                    driver_wiki_url=r.get("driver_wiki_url"),
                    constructor_wiki_url=r.get("constructor_wiki_url"),
                )
            )
        return items

    @ttl_cached("v2_dash_top_constructor", year_arg_index=0)
    def get_top_constructor(self, year: int) -> Optional[DashboardTopConstructorItem]:
        row = self.repo.get_top_constructor(year)
        if not row:
            return None
        return DashboardTopConstructorItem(
            championship_rank=int(row["championship_rank"]),
            constructor_name=row.get("constructor_name") or "-",
            total_points=float(row.get("total_points") or 0),
            total_wins=int(row.get("total_wins") or 0),
            constructor_wiki_url=row.get("constructor_wiki_url"),
        )
