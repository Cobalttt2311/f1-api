from typing import Any, Dict, List, Optional
from core.database import get_db_cursor
from repositories.v2.interfaces.Idashboard_repository import IDashboardRepositoryV2


class DashboardRepositoryV2(IDashboardRepositoryV2):
    def get_season_schedule_rows(self, year: int) -> List[Dict[str, Any]]:
        """Lean projection: only columns needed for Dashboard spotlight & schedule table."""
        with get_db_cursor() as cur:
            cur.execute("""
                SELECT
                    r."round",
                    r."name" AS grand_prix_name,
                    c."name" AS circuit_name,
                    c."location",
                    c."country",
                    (r."sprint_date" IS NOT NULL AND r."sprint_date" != '' AND r."sprint_date" NOT LIKE '%%N%%') AS has_sprint,
                    r."date" AS race_date,
                    r."fp1_date",
                    r."url" AS race_wiki_url,
                    c."url" AS circuit_wiki_url
                FROM public.races r
                JOIN public.circuits c ON r."circuitId" = c."circuitId"
                WHERE r."year" = %s
                ORDER BY r."round" ASC;
            """, (year,))
            return cur.fetchall()

    def get_top_drivers(self, year: int, limit: int = 5) -> List[Dict[str, Any]]:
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
                    ds."position" AS championship_rank,
                    d."code" AS driver_code,
                    d."forename" || ' ' || d."surname" AS driver_name,
                    COALESCE(c."name", 'Unknown') AS team_name,
                    ds."points" AS total_points,
                    ds."wins" AS total_wins,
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
                ORDER BY ds."position" ASC
                LIMIT %s;
            """, (year, limit))
            return cur.fetchall()

    def get_top_constructor(self, year: int) -> Optional[Dict[str, Any]]:
        with get_db_cursor() as cur:
            cur.execute("""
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
                    cs."points" AS total_points,
                    cs."wins" AS total_wins,
                    c."url" AS constructor_wiki_url
                FROM public.constructor_standings cs
                JOIN latest_round lr ON cs."raceId" = lr."raceId"
                JOIN public.constructors c ON cs."constructorId" = c."constructorId"
                ORDER BY cs."position" ASC
                LIMIT 1;
            """, (year,))
            return cur.fetchone()
