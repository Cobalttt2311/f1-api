from typing import Any, Dict, List, Optional, Tuple
from core.database import get_db_cursor
from repositories.circuits_repository import CIRCUIT_LENGTH_KM
from repositories.drivers_repository import DriversRepository
from repositories.v2.interfaces.Idirectory_repository import IDirectoryRepositoryV2
from utils.query_helpers import resolve_order_by


class DirectoryRepositoryV2(IDirectoryRepositoryV2):
    def __init__(self):
        self._legacy_drivers = DriversRepository()

    # --- DRIVERS ---
    def get_season_drivers(self, year: int, search: Optional[str] = None) -> List[Dict[str, Any]]:
        q = (search or "").strip()
        like = f"%{q}%"
        with get_db_cursor() as cur:
            cur.execute("""
                WITH latest_round AS (
                    SELECT r."raceId", r."year", r."round"
                    FROM public.races r
                    JOIN public.driver_standings ds ON r."raceId" = ds."raceId"
                    WHERE r."year" = %s
                    ORDER BY r."round" DESC
                    LIMIT 1
                ),
                season_rows AS (
                    SELECT
                        d."driverId" AS driver_id,
                        d."number" AS permanent_number,
                        d."code" AS driver_code,
                        d."forename" || ' ' || d."surname" AS driver_name,
                        COALESCE(c."name", 'Formula 1') AS team_name,
                        d."nationality",
                        ds."points" AS total_points,
                        ds."position" AS championship_rank,
                        d."url" AS driver_wiki_url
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
                )
                SELECT *
                FROM season_rows
                WHERE (%s = ''
                       OR driver_name ILIKE %s
                       OR team_name ILIKE %s
                       OR COALESCE(nationality, '') ILIKE %s
                       OR COALESCE(driver_code, '') ILIKE %s)
                ORDER BY championship_rank ASC;
            """, (year, q, like, like, like, like))
            return cur.fetchall()

    def get_drivers_directory(
        self,
        search: Optional[str],
        sort_by: Optional[str],
        sort_dir: Optional[str],
        offset: int,
        limit: int,
    ) -> Tuple[int, List[Dict[str, Any]]]:
        q = (search or "").strip()
        like = f"%{q}%"
        allowed = {
            "permanent_number": "CASE WHEN \"number\"::text ~ '^[0-9]+(\\.[0-9]+)?$' THEN \"number\"::numeric::int ELSE 9999 END",
            "full_name": '("forename" || \' \' || "surname")',
            "nationality": '"nationality"',
        }
        col, direction = resolve_order_by(sort_by, sort_dir, allowed, "full_name", "ASC")
        where_sql = """
            WHERE (%s = ''
                   OR ("forename" || ' ' || "surname") ILIKE %s
                   OR COALESCE("nationality", '') ILIKE %s
                   OR COALESCE("code", '') ILIKE %s)
        """
        with get_db_cursor() as cur:
            cur.execute(f"SELECT COUNT(*)::int AS total FROM public.drivers {where_sql};", (q, like, like, like))
            total = cur.fetchone()["total"]

            cur.execute(f"""
                SELECT
                    "driverId" AS driver_id,
                    "number" AS permanent_number,
                    "code" AS driver_code,
                    "forename" || ' ' || "surname" AS full_name,
                    "nationality",
                    "url" AS driver_wiki_url
                FROM public.drivers
                {where_sql}
                ORDER BY {col} {direction}, ("forename" || ' ' || "surname") ASC
                LIMIT %s OFFSET %s;
            """, (q, like, like, like, limit, offset))
            return total, cur.fetchall()

    def get_driver_profile(self, driver_id: int, year: Optional[int] = None) -> Optional[Dict[str, Any]]:
        return self._legacy_drivers.get_driver_profile(driver_id, year=year)

    # --- CONSTRUCTORS ---
    def get_season_constructors(self, year: int, search: Optional[str] = None) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        q = (search or "").strip()
        like = f"%{q}%"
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
                    c."name" AS constructor_name,
                    c."nationality",
                    cs."points" AS total_points,
                    c."url" AS constructor_wiki_url,
                    cs."position" AS championship_rank
                FROM public.constructor_standings cs
                JOIN latest_round lr ON cs."raceId" = lr."raceId"
                JOIN public.constructors c ON cs."constructorId" = c."constructorId"
                WHERE (%s = ''
                       OR c."name" ILIKE %s
                       OR COALESCE(c."nationality", '') ILIKE %s)
                ORDER BY cs."position" ASC;
            """, (year, q, like, like))
            teams = cur.fetchall()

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
                    d."url" AS driver_wiki_url,
                    COALESCE(c."name", '') AS team_name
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
            drivers = cur.fetchall()
            return teams, drivers

    def get_constructors_directory(
        self,
        search: Optional[str],
        sort_by: Optional[str],
        sort_dir: Optional[str],
        offset: int,
        limit: int,
    ) -> Tuple[int, List[Dict[str, Any]]]:
        q = (search or "").strip()
        like = f"%{q}%"
        allowed = {
            "constructor_name": '"name"',
            "constructor_nationality": '"nationality"',
        }
        col, direction = resolve_order_by(sort_by, sort_dir, allowed, "constructor_name", "ASC")
        where_sql = """
            WHERE (%s = ''
                   OR "name" ILIKE %s
                   OR COALESCE("nationality", '') ILIKE %s
                   OR COALESCE("constructorRef", '') ILIKE %s)
        """
        with get_db_cursor() as cur:
            cur.execute(f"SELECT COUNT(*)::int AS total FROM public.constructors {where_sql};", (q, like, like, like))
            total = cur.fetchone()["total"]

            cur.execute(f"""
                SELECT
                    "constructorId" AS constructor_id,
                    "name" AS constructor_name,
                    "nationality" AS constructor_nationality,
                    "url" AS constructor_wiki_url
                FROM public.constructors
                {where_sql}
                ORDER BY {col} {direction}, "name" ASC
                LIMIT %s OFFSET %s;
            """, (q, like, like, like, limit, offset))
            return total, cur.fetchall()

    # --- CIRCUITS ---
    def get_circuits_directory(
        self, search: Optional[str], offset: int, limit: int
    ) -> Tuple[int, List[Dict[str, Any]]]:
        """Ultra-fast lean query without scanning historical results table."""
        q = (search or "").strip()
        like = f"%{q}%"
        where_sql = """
            WHERE (%s = ''
                   OR "name" ILIKE %s
                   OR COALESCE("country", '') ILIKE %s
                   OR COALESCE("location", '') ILIKE %s)
        """
        with get_db_cursor() as cur:
            cur.execute(f"SELECT COUNT(*)::int AS total FROM public.circuits {where_sql};", (q, like, like, like))
            total = cur.fetchone()["total"]

            cur.execute(f"""
                SELECT
                    "circuitId" AS circuit_id,
                    "name" AS circuit_name,
                    "location",
                    "country",
                    "alt" AS altitude_meters
                FROM public.circuits
                {where_sql}
                ORDER BY "name" ASC
                LIMIT %s OFFSET %s;
            """, (q, like, like, like, limit, offset))
            return total, cur.fetchall()

    def get_circuit_detail(self, circuit_id: int) -> Optional[Dict[str, Any]]:
        with get_db_cursor() as cur:
            cur.execute("""
                WITH race_stats AS (
                    SELECT
                        rc."circuitId",
                        MIN(rc."year") AS first_grand_prix,
                        COUNT(DISTINCT rc."raceId")::int AS number_of_gps
                    FROM public.races rc
                    WHERE rc."circuitId" = %s
                      AND EXISTS (SELECT 1 FROM public.results res WHERE res."raceId" = rc."raceId")
                    GROUP BY rc."circuitId"
                ),
                lap_rec AS (
                    SELECT
                        rc."circuitId",
                        res."fastestLapTime" AS lap_record_time,
                        d."forename" || ' ' || d."surname" AS lap_record_driver,
                        rc."year" AS lap_record_year
                    FROM public.results res
                    JOIN public.races rc ON res."raceId" = rc."raceId"
                    JOIN public.drivers d ON res."driverId" = d."driverId"
                    WHERE rc."circuitId" = %s
                      AND res."fastestLapTime" IS NOT NULL
                      AND res."fastestLapTime" <> ''
                      AND res."fastestLapTime" <> '\\N'
                      AND res."fastestLapTime" ~ '^[0-9]+:[0-9]{2}(\\.[0-9]+)?$'
                    ORDER BY
                        (split_part(res."fastestLapTime", ':', 1)::int * 60 + split_part(res."fastestLapTime", ':', 2)::numeric) ASC,
                        rc."year" DESC
                    LIMIT 1
                )
                SELECT
                    c."circuitId" AS circuit_id,
                    c."circuitRef",
                    c."name" AS circuit_name,
                    c."location",
                    c."country",
                    c."url" AS circuit_wiki_url,
                    rs.first_grand_prix,
                    COALESCE(rs.number_of_gps, 0) AS number_of_gps,
                    lr.lap_record_time,
                    lr.lap_record_driver,
                    lr.lap_record_year
                FROM public.circuits c
                LEFT JOIN race_stats rs ON c."circuitId" = rs."circuitId"
                LEFT JOIN lap_rec lr ON c."circuitId" = lr."circuitId"
                WHERE c."circuitId" = %s
                LIMIT 1;
            """, (circuit_id, circuit_id, circuit_id))
            row = cur.fetchone()
            if not row:
                return None

            ref = str(row.get("circuitRef") or "").strip().lower()
            row["length_km"] = CIRCUIT_LENGTH_KM.get(ref)

            cur.execute("""
                SELECT
                    rc."year",
                    rc."name" AS grand_prix_name,
                    d."forename" || ' ' || d."surname" AS winner_name,
                    c."name" AS winning_team,
                    res."time" AS winning_time,
                    rc."url" AS race_wiki_url,
                    d."url" AS driver_wiki_url,
                    c."url" AS constructor_wiki_url
                FROM public.results res
                JOIN public.races rc ON res."raceId" = rc."raceId"
                JOIN public.drivers d ON res."driverId" = d."driverId"
                JOIN public.constructors c ON res."constructorId" = c."constructorId"
                WHERE rc."circuitId" = %s AND res."positionOrder" = 1
                ORDER BY rc."year" DESC;
            """, (circuit_id,))
            row["winners_history"] = cur.fetchall()
            return row
