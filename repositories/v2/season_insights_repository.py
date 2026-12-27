from typing import Any, Dict, List, Optional
from core.cache import table_exists
from core.database import get_db_cursor
from repositories.analytics_repository import AnalyticsRepository
from repositories.v2.interfaces.Iseason_insights_repository import ISeasonInsightsRepositoryV2


class SeasonInsightsRepositoryV2(ISeasonInsightsRepositoryV2):
    def __init__(self):
        self._legacy = AnalyticsRepository()

    def get_hall_of_fame_cards(self) -> List[Dict[str, Any]]:
        if not table_exists("public.f1_hall_of_fame"):
            return []
        with get_db_cursor() as cur:
            cur.execute("""
                SELECT
                    h.slug,
                    h.driver_name,
                    h.image_path
                FROM public.f1_hall_of_fame h
                ORDER BY h.titles_count DESC, h.championship_years DESC, h.driver_name ASC;
            """)
            return cur.fetchall()

    def get_hall_of_fame_detail(self, slug: str) -> Optional[Dict[str, Any]]:
        if not table_exists("public.f1_hall_of_fame"):
            return None
        with get_db_cursor() as cur:
            cur.execute("""
                SELECT
                    h.slug,
                    h.driver_name,
                    COALESCE(h.nationality, d."nationality") AS nationality,
                    h.image_path,
                    h.bio
                FROM public.f1_hall_of_fame h
                LEFT JOIN public.drivers d ON h.driver_id = d."driverId"
                WHERE h.slug = %s
                LIMIT 1;
            """, (slug,))
            return cur.fetchone()

    def get_teammate_qualifying_raw(self, year: int) -> List[Dict[str, Any]]:
        return self._legacy.get_teammate_qualifying(year)

    def get_chart_standings_meta(self, year: int) -> List[Dict[str, Any]]:
        with get_db_cursor() as cur:
            cur.execute("""
                WITH latest_round AS (
                    SELECT r."raceId", r."year", r."round"
                    FROM public.races r
                    JOIN public.driver_standings ds ON r."raceId" = ds."raceId"
                    WHERE r."year" = %s
                    ORDER BY r."round" DESC
                    LIMIT 1
                )
                SELECT
                    d."forename" || ' ' || d."surname" AS driver_name,
                    d."code" AS driver_code,
                    COALESCE(c."name", '') AS team_name,
                    ds."position" AS championship_rank,
                    ds."points" AS total_points
                FROM public.driver_standings ds
                JOIN latest_round lr ON ds."raceId" = lr."raceId"
                JOIN public.drivers d ON ds."driverId" = d."driverId"
                LEFT JOIN LATERAL (
                    SELECT con."name"
                    FROM public.results res
                    JOIN public.constructors con ON res."constructorId" = con."constructorId"
                    JOIN public.races r2 ON res."raceId" = r2."raceId"
                    WHERE res."driverId" = ds."driverId"
                      AND r2."year" = lr."year"
                      AND r2."round" <= lr."round"
                    ORDER BY r2."round" DESC
                    LIMIT 1
                ) c ON TRUE
                ORDER BY ds."position" ASC;
            """, (year,))
            return cur.fetchall()

    def get_metric_rows(self, metric: str, year: int, limit: int = 50) -> List[Dict[str, Any]]:
        if metric == "biggest-movers":
            return self._legacy.get_biggest_movers(year, limit=min(limit, 50))
        if metric == "pit-stops-eff":
            return self._legacy.get_pit_stop_efficiency(year)
        if metric == "pole-to-win":
            return self._legacy.get_pole_to_win_rate(start_year=2015)
        if metric == "dnf-circuits":
            return self._legacy.get_high_dnf_circuits(limit=min(limit, 50))
        if metric == "deep-grid-wins":
            return self._legacy.get_deep_grid_wins(min_grid=10, limit=min(limit, 50))
        if metric == "most-laps-led":
            return self._legacy.get_most_laps_led(limit=min(limit, 50))
        if metric == "fastest-speeds":
            return self._legacy.get_fastest_speeds(limit=min(limit, 50))
        if metric == "all-time-winners":
            return self._legacy.get_all_time_winners(limit=min(limit, 50))
        if metric == "constructor-one-twos":
            return self._legacy.get_constructor_one_twos()
        if metric == "youngest-winners":
            return self._legacy.get_youngest_winners(limit=min(limit, 50))
        if metric == "circuit-masters":
            return self._legacy.get_circuit_masters(limit=min(limit, 50))
        return []

    def get_driver_form(self, year: int) -> List[Dict[str, Any]]:
        return self._legacy.get_driver_form(year)

    def get_points_progression(self, year: int) -> List[Dict[str, Any]]:
        return self._legacy.get_points_progression(year)

    def get_last_sync(self) -> Optional[Dict[str, Any]]:
        return self._legacy.get_last_sync_metadata()

    def get_all_seasons(self) -> List[int]:
        with get_db_cursor() as cur:
            cur.execute('SELECT "year" FROM public.seasons ORDER BY "year" DESC;')
            return [int(r["year"]) for r in cur.fetchall()]
