from typing import Any, Dict, List, Optional
from core.cache import table_exists
from core.database import get_db_cursor
from repositories.v2.interfaces.Iweekend_hub_repository import IWeekendHubRepositoryV2
from utils.query_helpers import resolve_order_by


class WeekendHubRepositoryV2(IWeekendHubRepositoryV2):
    def get_season_rounds_banner(self, year: int) -> List[Dict[str, Any]]:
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
                    r."fp2_date",
                    r."fp3_date",
                    r."quali_date",
                    r."sprint_date",
                    r."url" AS race_wiki_url,
                    c."url" AS circuit_wiki_url
                FROM public.races r
                JOIN public.circuits c ON r."circuitId" = c."circuitId"
                WHERE r."year" = %s
                ORDER BY r."round" ASC;
            """, (year,))
            return cur.fetchall()

    def get_race_results(
        self, year: int, round_no: int, sort_by: Optional[str], sort_dir: Optional[str]
    ) -> List[Dict[str, Any]]:
        allowed = {
            "finish_position": 'r."positionOrder"',
            "car_number": "CASE WHEN d.\"number\"::text ~ '^[0-9]+(\\.[0-9]+)?$' THEN d.\"number\"::numeric::int ELSE 9999 END",
            "starting_grid": 'COALESCE(r."grid", 999)',
            "driver_name": '(d."forename" || \' \' || d."surname")',
            "team_name": 'c."name"',
            "laps_completed": 'COALESCE(r."laps", 0)',
            "points_awarded": 'COALESCE(r."points", 0)',
        }
        col, direction = resolve_order_by(sort_by, sort_dir, allowed, "finish_position", "ASC")
        with get_db_cursor() as cur:
            cur.execute(f"""
                SELECT
                    r."positionText" AS finish_position,
                    d."number" AS car_number,
                    r."grid" AS starting_grid,
                    d."code" AS driver_code,
                    d."forename" || ' ' || d."surname" AS driver_name,
                    c."name" AS team_name,
                    r."laps" AS laps_completed,
                    r."time" AS race_time_or_gap,
                    s."status",
                    r."fastestLapTime" AS fastest_lap_time,
                    r."rank" AS fastest_lap_rank,
                    r."points" AS points_awarded,
                    d."url" AS driver_wiki_url,
                    c."url" AS constructor_wiki_url
                FROM public.results r
                JOIN public.races rc ON r."raceId" = rc."raceId"
                JOIN public.drivers d ON r."driverId" = d."driverId"
                JOIN public.constructors c ON r."constructorId" = c."constructorId"
                JOIN public.status s ON r."statusId" = s."statusId"
                WHERE rc."year" = %s AND rc."round" = %s
                ORDER BY {col} {direction}, r."positionOrder" ASC;
            """, (year, round_no))
            return cur.fetchall()

    def get_starting_grid(
        self, year: int, round_no: int, sort_by: Optional[str], sort_dir: Optional[str]
    ) -> List[Dict[str, Any]]:
        allowed = {
            "starting_grid_position": '(CASE WHEN r."grid" = 0 THEN 999 ELSE COALESCE(r."grid", 998) END)',
            "car_number": "CASE WHEN d.\"number\"::text ~ '^[0-9]+(\\.[0-9]+)?$' THEN d.\"number\"::numeric::int ELSE 9999 END",
            "driver_name": '(d."forename" || \' \' || d."surname")',
            "team_name": 'c."name"',
            "qualifying_position": 'COALESCE(q."position", 999)',
            "grid_status": """(
                CASE
                    WHEN r."grid" = 0 THEN 'Started from Pit Lane'
                    WHEN q."position" IS NULL THEN 'Unclassified in Qualifying'
                    WHEN r."grid" > q."position" THEN '+' || CAST(r."grid" - q."position" AS TEXT) || ' Places Grid Penalty'
                    WHEN r."grid" < q."position" THEN '-' || CAST(q."position" - r."grid" AS TEXT) || ' Grid Promotion'
                    ELSE 'As Qualified'
                END
            )""",
        }
        col, direction = resolve_order_by(sort_by, sort_dir, allowed, "starting_grid_position", "ASC")
        with get_db_cursor() as cur:
            cur.execute(f"""
                SELECT
                    CASE
                        WHEN r."grid" = 0 THEN 'PL'
                        WHEN r."grid" IS NULL THEN '-'
                        ELSE CAST(r."grid" AS TEXT)
                    END AS starting_grid_position,
                    d."number" AS car_number,
                    d."code" AS driver_code,
                    d."forename" || ' ' || d."surname" AS driver_name,
                    c."name" AS team_name,
                    q."position" AS qualifying_position,
                    COALESCE(q."q3", q."q2", q."q1") AS qualifying_best_lap,
                    CASE
                        WHEN r."grid" = 0 THEN 'Started from Pit Lane'
                        WHEN q."position" IS NULL THEN 'Unclassified in Qualifying'
                        WHEN r."grid" > q."position" THEN '+' || CAST(r."grid" - q."position" AS TEXT) || ' Places Grid Penalty'
                        WHEN r."grid" < q."position" THEN '-' || CAST(q."position" - r."grid" AS TEXT) || ' Grid Promotion'
                        ELSE 'As Qualified'
                    END AS grid_status,
                    d."url" AS driver_wiki_url,
                    c."url" AS constructor_wiki_url
                FROM public.results r
                JOIN public.races rc ON r."raceId" = rc."raceId"
                JOIN public.drivers d ON r."driverId" = d."driverId"
                JOIN public.constructors c ON r."constructorId" = c."constructorId"
                LEFT JOIN public.qualifying q ON (r."raceId" = q."raceId" AND r."driverId" = q."driverId")
                WHERE rc."year" = %s AND rc."round" = %s
                ORDER BY {col} {direction}, (CASE WHEN r."grid" = 0 THEN 999 ELSE COALESCE(r."grid", 998) END) ASC;
            """, (year, round_no))
            return cur.fetchall()

    def get_qualifying(
        self, year: int, round_no: int, sort_by: Optional[str], sort_dir: Optional[str]
    ) -> List[Dict[str, Any]]:
        allowed = {
            "quali_rank": 'q."position"',
            "driver_name": '(d."forename" || \' \' || d."surname")',
            "team_name": 'c."name"',
        }
        col, direction = resolve_order_by(sort_by, sort_dir, allowed, "quali_rank", "ASC")
        with get_db_cursor() as cur:
            cur.execute(f"""
                SELECT
                    q."position" AS quali_rank,
                    d."code" AS driver_code,
                    d."forename" || ' ' || d."surname" AS driver_name,
                    c."name" AS team_name,
                    q."q1" AS q1_time,
                    q."q2" AS q2_time,
                    q."q3" AS q3_time,
                    d."url" AS driver_wiki_url,
                    c."url" AS constructor_wiki_url
                FROM public.qualifying q
                JOIN public.races rc ON q."raceId" = rc."raceId"
                JOIN public.drivers d ON q."driverId" = d."driverId"
                JOIN public.constructors c ON q."constructorId" = c."constructorId"
                WHERE rc."year" = %s AND rc."round" = %s
                ORDER BY {col} {direction}, q."position" ASC;
            """, (year, round_no))
            return cur.fetchall()

    def get_sprint_qualifying(
        self, year: int, round_no: int, sort_by: Optional[str], sort_dir: Optional[str]
    ) -> List[Dict[str, Any]]:
        if not table_exists("public.fastf1_sprint_qualifying"):
            return []
        allowed = {
            "position": "ranked.computed_position",
            "car_number": "COALESCE(ranked.car_number, 9999)",
            "driver_name": "ranked.driver_name",
            "team_name": "ranked.team_name",
        }
        col, direction = resolve_order_by(sort_by, sort_dir, allowed, "position", "ASC")
        with get_db_cursor() as cur:
            cur.execute(f"""
                WITH ranked AS (
                    SELECT
                        ROW_NUMBER() OVER (
                            ORDER BY
                                sq.sq3_ms ASC NULLS LAST,
                                sq.sq2_ms ASC NULLS LAST,
                                sq.sq1_ms ASC NULLS LAST,
                                sq.position ASC NULLS LAST
                        )::int AS computed_position,
                        COALESCE(sq.car_number, d."number"::int, d2."number"::int) AS car_number,
                        sq.driver_code,
                        sq.driver_name,
                        COALESCE(d."url", d2."url") AS driver_wiki_url,
                        sq.team_name,
                        c."url" AS constructor_wiki_url,
                        sq.sq1_str,
                        sq.sq2_str,
                        sq.sq3_str
                    FROM public.fastf1_sprint_qualifying sq
                    LEFT JOIN public.drivers d ON sq.driver_id = d."driverId"
                    LEFT JOIN LATERAL (
                        SELECT dr."number", dr."url"
                        FROM public.drivers dr
                        WHERE UPPER(dr."code") = UPPER(sq.driver_code)
                        LIMIT 1
                    ) d2 ON sq.driver_id IS NULL
                    LEFT JOIN public.constructors c ON sq.constructor_id = c."constructorId"
                    WHERE sq.year = %s AND sq.round = %s
                )
                SELECT
                    computed_position AS position,
                    car_number,
                    driver_code,
                    driver_name,
                    driver_wiki_url,
                    team_name,
                    constructor_wiki_url,
                    sq1_str,
                    sq2_str,
                    sq3_str
                FROM ranked
                ORDER BY {col} {direction}, computed_position ASC;
            """, (year, round_no))
            return cur.fetchall()

    def get_sprint_results(
        self, year: int, round_no: int, sort_by: Optional[str], sort_dir: Optional[str]
    ) -> List[Dict[str, Any]]:
        allowed = {
            "finish_position": 'sr."positionOrder"',
            "car_number": "CASE WHEN d.\"number\"::text ~ '^[0-9]+(\\.[0-9]+)?$' THEN d.\"number\"::numeric::int ELSE 9999 END",
            "starting_grid": 'COALESCE(sr."grid", 999)',
            "driver_name": '(d."forename" || \' \' || d."surname")',
            "team_name": 'c."name"',
            "laps_completed": 'COALESCE(sr."laps", 0)',
            "points_awarded": 'COALESCE(sr."points", 0)',
        }
        col, direction = resolve_order_by(sort_by, sort_dir, allowed, "finish_position", "ASC")
        with get_db_cursor() as cur:
            cur.execute(f"""
                SELECT
                    sr."positionText" AS finish_position,
                    d."number" AS car_number,
                    sr."grid" AS starting_grid,
                    d."code" AS driver_code,
                    d."forename" || ' ' || d."surname" AS driver_name,
                    c."name" AS team_name,
                    sr."laps" AS laps_completed,
                    sr."time" AS time_or_gap,
                    s."status",
                    sr."points" AS points_awarded,
                    d."url" AS driver_wiki_url,
                    c."url" AS constructor_wiki_url
                FROM public.sprint_results sr
                JOIN public.races rc ON sr."raceId" = rc."raceId"
                JOIN public.drivers d ON sr."driverId" = d."driverId"
                JOIN public.constructors c ON sr."constructorId" = c."constructorId"
                JOIN public.status s ON sr."statusId" = s."statusId"
                WHERE rc."year" = %s AND rc."round" = %s
                ORDER BY {col} {direction}, sr."positionOrder" ASC;
            """, (year, round_no))
            return cur.fetchall()

    def get_pit_stops(
        self, year: int, round_no: int, sort_by: Optional[str], sort_dir: Optional[str]
    ) -> List[Dict[str, Any]]:
        allowed = {
            "stop_number": 'ps."stop"',
            "driver_name": '(d."forename" || \' \' || d."surname")',
            "team_name": 'c."name"',
            "lap": 'ps."lap"',
            "stop_duration_seconds": 'COALESCE(ps."milliseconds", 999999999)',
        }
        col, direction = resolve_order_by(sort_by, sort_dir, allowed, "stop_number", "ASC")
        with get_db_cursor() as cur:
            cur.execute(f"""
                SELECT
                    ps."stop" AS stop_number,
                    ps."lap",
                    ps."time" AS time_of_day_utc,
                    d."code" AS driver_code,
                    d."forename" || ' ' || d."surname" AS driver_name,
                    c."name" AS team_name,
                    ps."duration" AS stop_duration_seconds,
                    d."url" AS driver_wiki_url,
                    c."url" AS constructor_wiki_url
                FROM public.pit_stops ps
                JOIN public.races rc ON ps."raceId" = rc."raceId"
                JOIN public.drivers d ON ps."driverId" = d."driverId"
                JOIN public.results r ON (r."raceId" = ps."raceId" AND r."driverId" = ps."driverId")
                JOIN public.constructors c ON r."constructorId" = c."constructorId"
                WHERE rc."year" = %s AND rc."round" = %s
                ORDER BY {col} {direction}, ps."lap" ASC, ps."stop" ASC;
            """, (year, round_no))
            return cur.fetchall()

    def get_practice(
        self, year: int, round_no: int, session: str, sort_by: Optional[str], sort_dir: Optional[str]
    ) -> List[Dict[str, Any]]:
        if not table_exists("public.fastf1_practice_results"):
            return []
        allowed = {
            "position": "COALESCE(pr.position, 999)",
            "car_number": "COALESCE(d.\"number\"::int, d2.\"number\"::int, 9999)",
            "driver_name": "pr.driver_name",
            "team_name": "pr.team_name",
            "best_lap_ms": "COALESCE(pr.best_lap_ms, 9e9)",
            "laps_completed": "COALESCE(pr.laps_completed, 0)",
        }
        col, direction = resolve_order_by(sort_by, sort_dir, allowed, "position", "ASC")
        with get_db_cursor() as cur:
            cur.execute(f"""
                SELECT
                    pr.position,
                    COALESCE(d."number"::int, d2."number"::int) AS car_number,
                    pr.driver_code,
                    pr.driver_name,
                    COALESCE(d."url", d2."url") AS driver_wiki_url,
                    pr.team_name,
                    c."url" AS constructor_wiki_url,
                    pr.best_lap_ms,
                    pr.best_lap_str,
                    pr.gap_str,
                    pr.laps_completed
                FROM public.fastf1_practice_results pr
                LEFT JOIN public.drivers d ON pr.driver_id = d."driverId"
                LEFT JOIN LATERAL (
                    SELECT dr."number", dr."url"
                    FROM public.drivers dr
                    WHERE UPPER(dr."code") = UPPER(pr.driver_code)
                    LIMIT 1
                ) d2 ON pr.driver_id IS NULL
                LEFT JOIN public.constructors c ON pr.constructor_id = c."constructorId"
                WHERE pr.year = %s AND pr.round = %s AND UPPER(pr.session_type) = %s
                ORDER BY {col} {direction}, COALESCE(pr.position, 999) ASC;
            """, (year, round_no, session.upper()))
            return cur.fetchall()
