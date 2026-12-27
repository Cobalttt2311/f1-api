from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional
from core.cache import ttl_cached
from models.v2.season_insights import (
    ChartStandingMeta,
    HallOfFameCardItem,
    HallOfFameDetailItem,
    SeasonInsightsChartBundleResponse,
    SeasonInsightsTableResponse,
    TeammateH2HItem,
)
from repositories.v2.interfaces.Iseason_insights_repository import ISeasonInsightsRepositoryV2
from repositories.v2.season_insights_repository import SeasonInsightsRepositoryV2
from services.v2.interfaces.Iseason_insights_service import ISeasonInsightsServiceV2
from services.v2.race_analytics_compute import get_team_color
from utils.query_helpers import split_driver_name


def _normalize_row(row: Dict[str, Any]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for k, v in row.items():
        if isinstance(v, Decimal):
            out[k] = float(v)
        else:
            out[k] = v
    return out


class SeasonInsightsServiceV2(ISeasonInsightsServiceV2):
    def __init__(self, repo: Optional[ISeasonInsightsRepositoryV2] = None):
        self.repo = repo or SeasonInsightsRepositoryV2()

    @ttl_cached("v2_hof_cards")
    def get_hall_of_fame_cards(self) -> List[HallOfFameCardItem]:
        rows = self.repo.get_hall_of_fame_cards()
        return [
            HallOfFameCardItem(
                slug=r["slug"],
                driver_name=r["driver_name"],
                image_path=r.get("image_path"),
            )
            for r in rows
        ]

    @ttl_cached("v2_hof_detail")
    def get_hall_of_fame_detail(self, slug: str) -> Optional[HallOfFameDetailItem]:
        r = self.repo.get_hall_of_fame_detail(slug)
        if not r:
            return None
        return HallOfFameDetailItem(
            slug=r["slug"],
            driver_name=r["driver_name"],
            nationality=r.get("nationality"),
            image_path=r.get("image_path"),
            bio=r.get("bio"),
        )

    @ttl_cached("v2_teammate_h2h", year_arg_index=0)
    def get_teammate_h2h(self, year: int) -> List[TeammateH2HItem]:
        rows = self.repo.get_teammate_qualifying_raw(year)
        if not rows:
            return []

        by_team: Dict[str, List[Dict[str, Any]]] = {}
        for row in rows:
            t_name = row.get("team_name")
            if not t_name:
                continue
            by_team.setdefault(t_name, []).append(row)

        items: List[TeammateH2HItem] = []
        for team_name, drv_list in by_team.items():
            d1 = drv_list[0] if len(drv_list) > 0 else {}
            d2 = drv_list[1] if len(drv_list) > 1 else {}
            d1_name = d1.get("driver_name") or "-"
            d2_name = d2.get("driver_name") or "Teammate"
            d1_wins = int(d1.get("outqualified_teammate_count") or 0)
            d2_wins = int(d2.get("outqualified_teammate_count") or 0)
            total = d1_wins + d2_wins
            d1_pct = int(round((d1_wins / (total or 1)) * 100))
            d1_first, d1_last = split_driver_name(d1_name, "-")
            d2_first, d2_last = split_driver_name(d2_name, "-")
            items.append(
                TeammateH2HItem(
                    team_name=team_name,
                    team_color=get_team_color(team_name),
                    driver_1=d1_name,
                    d1_first=d1_first,
                    d1_last=d1_last,
                    driver_2=d2_name,
                    d2_first=d2_first,
                    d2_last=d2_last,
                    d1_wins=d1_wins,
                    d2_wins=d2_wins,
                    d1_pct=d1_pct,
                    meta=f"{total} H2H SESSIONS" if total > 0 else "QUALI H2H",
                )
            )
        return items

    @ttl_cached("v2_insights_table", year_kwarg="year")
    def get_insights_table(
        self,
        metric: str,
        year: int = 2026,
        sort_by: Optional[str] = None,
        sort_dir: Optional[str] = None,
    ) -> SeasonInsightsTableResponse:
        raw_rows = [_normalize_row(r) for r in self.repo.get_metric_rows(metric, year)]
        if not raw_rows:
            return SeasonInsightsTableResponse(columns=[], rows=[])

        visible_cols = [k for k in raw_rows[0].keys() if "wiki_url" not in k.lower()]

        if sort_by and sort_by in raw_rows[0]:
            reverse = str(sort_dir or "asc").lower() == "desc"

            def sort_key(row: Dict[str, Any]):
                val = row.get(sort_by)
                if val is None:
                    return (1, 0, "")
                if isinstance(val, (int, float)):
                    return (0, float(val), "")
                try:
                    return (0, float(val), "")
                except (TypeError, ValueError):
                    return (0, 0.0, str(val).lower())

            raw_rows.sort(key=sort_key, reverse=reverse)
        elif metric == "pole-to-win":
            raw_rows.sort(key=lambda r: float(r.get("pole_to_win_percentage") or 0), reverse=True)

        return SeasonInsightsTableResponse(columns=visible_cols, rows=raw_rows[:50])

    @ttl_cached("v2_driver_form_bundle", year_arg_index=0)
    def get_driver_form_bundle(self, year: int) -> SeasonInsightsChartBundleResponse:
        rows = [_normalize_row(r) for r in self.repo.get_driver_form(year)]
        standings = [
            ChartStandingMeta(
                driver_name=s["driver_name"],
                driver_code=s.get("driver_code"),
                team_name=s.get("team_name") or "",
                championship_rank=int(s.get("championship_rank") or 99),
                total_points=float(s.get("total_points") or 0),
            )
            for s in self.repo.get_chart_standings_meta(year)
        ]
        return SeasonInsightsChartBundleResponse(rows=rows, standings=standings)

    @ttl_cached("v2_points_prog_bundle", year_arg_index=0)
    def get_points_progression_bundle(self, year: int) -> SeasonInsightsChartBundleResponse:
        rows = [_normalize_row(r) for r in self.repo.get_points_progression(year)]
        standings = [
            ChartStandingMeta(
                driver_name=s["driver_name"],
                driver_code=s.get("driver_code"),
                team_name=s.get("team_name") or "",
                championship_rank=int(s.get("championship_rank") or 99),
                total_points=float(s.get("total_points") or 0),
            )
            for s in self.repo.get_chart_standings_meta(year)
        ]
        return SeasonInsightsChartBundleResponse(rows=rows, standings=standings)

    def get_last_sync(self) -> Optional[Dict[str, Any]]:
        row = self.repo.get_last_sync()
        if not row:
            return None
        last_dt = row.get("last_synced_at")
        utc_str = None
        wib_str = None
        if last_dt:
            if isinstance(last_dt, datetime):
                if last_dt.tzinfo is None:
                    last_dt = last_dt.replace(tzinfo=timezone.utc)
                utc_str = last_dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
                wib_dt = last_dt.astimezone(timezone(timedelta(hours=7)))
                wib_str = wib_dt.strftime("%Y-%m-%d %H:%M:%S WIB")
            else:
                utc_str = str(last_dt)
                wib_str = str(last_dt)
        return {
            "id": row.get("id"),
            "last_synced_at_utc": utc_str,
            "last_synced_at_wib": wib_str,
            "status": row.get("status"),
            "total_tables_synced": row.get("total_tables_synced"),
        }

    @ttl_cached("v2_seasons")
    def get_seasons(self) -> List[int]:
        return self.repo.get_all_seasons()
