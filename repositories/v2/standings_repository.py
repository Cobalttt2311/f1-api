from typing import Any, Dict, List, Optional
from core.database import get_db_cursor
from repositories.v2.interfaces.Istandings_repository import IStandingsRepositoryV2
from utils.query_helpers import resolve_order_by


class StandingsRepositoryV2(IStandingsRepositoryV2):
    def get_drivers_standings(
        self, year: int, sort_by: Optional[str], sort_dir: Optional[str]
    ) -> List[Dict[str, Any]]:
        allowed = {
            "championship_rank": 'ds."position"',
            "driver_name": '(d."forename" || \' \' || d."surname")',
            "nationality": 'd."nationality"',
            "team_name": "COALESCE(c.\"name\", 'Unknown')",
            "total_wins": 'ds."wins"',
            "total_points": 'ds."points"',
        }
        col, direction = resolve_order_by(sort_by, sort_dir, allowed, "championship_rank", "ASC")
        with get_db_cursor() as cur:
            cur.execute(f"""
                WITH latest_round AS (
                    SELECT r."raceId", r."year", r."round"
                    FROM public.races r
                    JOIN public.driver_standings ds ON r."raceId" = ds."raceId"
                    WHERE r."year" = %s
                    ORDER BY r."round" DESC
                    LIMIT 1
                )
                SELECT
                    ds."position" AS championship_rank,
                    d."code" AS driver_code,
                    d."forename" || ' ' || d."surname" AS driver_name,
                    d."nationality",
                    COALESCE(c."name", 'Unknown') AS team_name,
                    ds."wins" AS total_wins,
                    ds."points" AS total_points,
                    d."url" AS driver_wiki_url,
                    c."url" AS constructor_wiki_url
                FROM public.driver_standings ds
                JOIN latest_round lr ON ds."raceId" = lr."raceId"
                JOIN public.drivers d ON ds."driverId" = d."driverId"
                LEFT JOIN LATERAL (
                    SELECT con."name", con."url"
                    FROM public.results res
                    JOIN public.constructors con ON res."constructorId" = con."constructorId"
                    JOIN public.races r2 ON res."raceId" = r2."raceId"
                    WHERE res."driverId" = ds."driverId"
                      AND r2."year" = lr."year"
                      AND r2."round" <= lr."round"
                    ORDER BY r2."round" DESC
                    LIMIT 1
                ) c ON TRUE
                ORDER BY {col} {direction}, ds."position" ASC;
            """, (year,))
            return cur.fetchall()

    def get_constructors_standings(
        self, year: int, sort_by: Optional[str], sort_dir: Optional[str]
    ) -> List[Dict[str, Any]]:
        allowed = {
            "championship_rank": 'cs."position"',
            "constructor_name": 'c."name"',
            "nationality": 'c."nationality"',
            "total_wins": 'cs."wins"',
            "total_points": 'cs."points"',
        }
        col, direction = resolve_order_by(sort_by, sort_dir, allowed, "championship_rank", "ASC")
        with get_db_cursor() as cur:
            cur.execute(f"""
                WITH latest_round AS (
                    SELECT r."raceId"
                    FROM public.races r
                    JOIN public.constructor_standings cs ON r."raceId" = cs."raceId"
                    WHERE r."year" = %s
                    ORDER BY r."round" DESC
                    LIMIT 1
                )
                SELECT
                    cs."position" AS championship_rank,
                    c."name" AS constructor_name,
                    c."nationality",
                    cs."wins" AS total_wins,
                    cs."points" AS total_points,
                    c."url" AS constructor_wiki_url
                FROM public.constructor_standings cs
                JOIN latest_round lr ON cs."raceId" = lr."raceId"
                JOIN public.constructors c ON cs."constructorId" = c."constructorId"
                ORDER BY {col} {direction}, cs."position" ASC;
            """, (year,))
            return cur.fetchall()
