from typing import Any, Dict, List, Optional
from core.database import get_db_cursor
from repositories.v2.interfaces.Icalendar_repository import ICalendarRepositoryV2


class CalendarRepositoryV2(ICalendarRepositoryV2):
    def get_season_races_full_dates(self, year: int) -> List[Dict[str, Any]]:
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
                    r."time" AS race_time_utc,
                    r."fp1_date",
                    r."fp1_time" AS fp1_time_utc,
                    r."fp2_date",
                    r."fp2_time" AS fp2_time_utc,
                    r."fp3_date",
                    r."fp3_time" AS fp3_time_utc,
                    r."quali_date",
                    r."quali_time" AS quali_time_utc,
                    r."sprint_date",
                    r."sprint_time" AS sprint_time_utc
                FROM public.races r
                JOIN public.circuits c ON r."circuitId" = c."circuitId"
                WHERE r."year" = %s
                ORDER BY r."round" ASC;
            """, (year,))
            return cur.fetchall()

    def get_round_detail(self, year: int, round_no: int) -> Optional[Dict[str, Any]]:
        with get_db_cursor() as cur:
            cur.execute("""
                SELECT
                    r."round",
                    (SELECT COUNT(*) FROM public.races r2 WHERE r2."year" = r."year")::int AS total_rounds,
                    r."name" AS grand_prix_name,
                    c."name" AS circuit_name,
                    c."location",
                    c."country",
                    (r."sprint_date" IS NOT NULL AND r."sprint_date" != '' AND r."sprint_date" NOT LIKE '%%N%%') AS has_sprint,
                    r."date" AS race_date,
                    r."time" AS race_time_utc,
                    r."fp1_date",
                    r."fp1_time" AS fp1_time_utc,
                    r."fp2_date",
                    r."fp2_time" AS fp2_time_utc,
                    r."fp3_date",
                    r."fp3_time" AS fp3_time_utc,
                    r."quali_date",
                    r."quali_time" AS quali_time_utc,
                    r."sprint_date",
                    r."sprint_time" AS sprint_time_utc,
                    c."url" AS circuit_wiki_url
                FROM public.races r
                JOIN public.circuits c ON r."circuitId" = c."circuitId"
                WHERE r."year" = %s AND r."round" = %s
                LIMIT 1;
            """, (year, round_no))
            return cur.fetchone()

    def get_round_options(self, year: int) -> List[Dict[str, Any]]:
        with get_db_cursor() as cur:
            cur.execute("""
                SELECT r."round", r."name" AS grand_prix_name
                FROM public.races r
                WHERE r."year" = %s
                ORDER BY r."round" ASC;
            """, (year,))
            return cur.fetchall()

    def get_practice_round(self, year: int, round_no: int) -> Optional[Dict[str, Any]]:
        with get_db_cursor() as cur:
            cur.execute("""
                SELECT
                    r."round",
                    r."name" AS grand_prix_name,
                    c."name" AS circuit_name,
                    c."country",
                    r."fp1_date",
                    r."fp1_time" AS fp1_time_utc,
                    r."fp2_date",
                    r."fp2_time" AS fp2_time_utc,
                    r."fp3_date",
                    r."fp3_time" AS fp3_time_utc,
                    r."url" AS race_wiki_url
                FROM public.races r
                JOIN public.circuits c ON r."circuitId" = c."circuitId"
                WHERE r."year" = %s AND r."round" = %s
                LIMIT 1;
            """, (year, round_no))
            return cur.fetchone()

    def get_sprint_weekends(self, year: int) -> List[Dict[str, Any]]:
        with get_db_cursor() as cur:
            cur.execute("""
                SELECT
                    r."round",
                    r."name" AS grand_prix_name,
                    c."name" AS circuit_name,
                    c."country",
                    r."sprint_date",
                    r."sprint_time" AS sprint_time_utc,
                    r."date" AS main_race_date,
                    r."time" AS main_race_time_utc,
                    r."url" AS race_wiki_url
                FROM public.races r
                JOIN public.circuits c ON r."circuitId" = c."circuitId"
                WHERE r."year" = %s
                  AND r."sprint_date" IS NOT NULL
                  AND r."sprint_date" != ''
                  AND r."sprint_date" NOT LIKE '%%N%%'
                ORDER BY r."round" ASC;
            """, (year,))
            return cur.fetchall()
