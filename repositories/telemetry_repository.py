from typing import Any, Dict, List, Optional
from core.database import get_db_cursor
from repositories.interfaces.Itelemetry_repository import ITelemetryRepository


class TelemetryRepository(ITelemetryRepository):
    def get_available_rounds(self, year: int) -> List[Dict[str, Any]]:
        with get_db_cursor() as cur:
            cur.execute("""
                SELECT DISTINCT
                    t.round,
                    rc."name" AS grand_prix_name,
                    c."name" AS circuit_name,
                    rc."date"::text AS race_date
                FROM public.fastf1_car_telemetry t
                LEFT JOIN public.races rc
                    ON rc."year" = t.year AND rc."round" = t.round
                LEFT JOIN public.circuits c
                    ON rc."circuitId" = c."circuitId"
                WHERE t.year = %s
                ORDER BY t.round ASC;
            """, (year,))
            return cur.fetchall()

    def get_overview(self, year: int, round_no: int, session: str) -> Dict[str, Any]:
        sess = session.upper()
        with get_db_cursor() as cur:
            cur.execute("""
                SELECT
                    session_type,
                    air_temp_avg,
                    track_temp_avg,
                    humidity_avg,
                    wind_speed_avg,
                    rainfall
                FROM public.fastf1_weather
                WHERE year = %s AND round = %s AND session_type = %s
                LIMIT 1;
            """, (year, round_no, sess))
            weather = cur.fetchone()

            cur.execute("""
                SELECT
                    t.driver_id,
                    t.driver_code,
                    COALESCE(d."forename" || ' ' || d."surname", t.driver_code) AS driver_name,
                    t.lap_number,
                    t.lap_time_ms,
                    t.lap_time_str
                FROM public.fastf1_car_telemetry t
                LEFT JOIN public.drivers d ON t.driver_id = d."driverId"
                WHERE t.year = %s AND t.round = %s AND t.session_type = %s
                ORDER BY t.lap_time_ms ASC NULLS LAST, t.driver_code ASC;
            """, (year, round_no, sess))
            drivers = cur.fetchall()

            return {
                "year": year,
                "round": round_no,
                "session": sess,
                "weather": weather,
                "drivers": drivers,
            }

    def get_lap_comparison(
        self, year: int, round_no: int, session: str, drivers: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        sess = session.upper()
        with get_db_cursor() as cur:
            cur.execute("""
                SELECT corners_json
                FROM public.fastf1_circuit_corners
                WHERE year = %s AND round = %s
                LIMIT 1;
            """, (year, round_no))
            corner_row = cur.fetchone()
            corners = corner_row["corners_json"] if corner_row and corner_row.get("corners_json") else []

            if drivers:
                codes = [c.strip().upper() for c in drivers if c.strip()]
                cur.execute("""
                    SELECT
                        t.driver_id,
                        t.driver_code,
                        COALESCE(d."forename" || ' ' || d."surname", t.driver_code) AS driver_name,
                        t.lap_number,
                        t.lap_time_ms,
                        t.lap_time_str,
                        t.points_json AS points
                    FROM public.fastf1_car_telemetry t
                    LEFT JOIN public.drivers d ON t.driver_id = d."driverId"
                    WHERE t.year = %s AND t.round = %s AND t.session_type = %s
                      AND t.driver_code = ANY(%s)
                    ORDER BY t.lap_time_ms ASC NULLS LAST;
                """, (year, round_no, sess, codes))
            else:
                cur.execute("""
                    SELECT
                        t.driver_id,
                        t.driver_code,
                        COALESCE(d."forename" || ' ' || d."surname", t.driver_code) AS driver_name,
                        t.lap_number,
                        t.lap_time_ms,
                        t.lap_time_str,
                        t.points_json AS points
                    FROM public.fastf1_car_telemetry t
                    LEFT JOIN public.drivers d ON t.driver_id = d."driverId"
                    WHERE t.year = %s AND t.round = %s AND t.session_type = %s
                    ORDER BY t.lap_time_ms ASC NULLS LAST
                    LIMIT 2;
                """, (year, round_no, sess))

            driver_rows = cur.fetchall()
            return {
                "year": year,
                "round": round_no,
                "session": sess,
                "corners": corners,
                "drivers": driver_rows,
            }

    def get_stints(self, year: int, round_no: int, session: str) -> List[Dict[str, Any]]:
        sess = session.upper()
        with get_db_cursor() as cur:
            cur.execute("""
                SELECT
                    s.driver_id,
                    s.driver_code,
                    COALESCE(d."forename" || ' ' || d."surname", s.driver_code) AS driver_name,
                    s.stint_number,
                    s.compound,
                    s.lap_start,
                    s.lap_end,
                    s.tyre_life,
                    s.fresh_tyre
                FROM public.fastf1_tyre_stints s
                LEFT JOIN public.drivers d ON s.driver_id = d."driverId"
                WHERE s.year = %s AND s.round = %s AND s.session_type = %s
                ORDER BY s.driver_code ASC, s.stint_number ASC;
            """, (year, round_no, sess))
            return cur.fetchall()

    def get_sectors(self, year: int, round_no: int, session: str) -> List[Dict[str, Any]]:
        sess = session.upper()
        with get_db_cursor() as cur:
            cur.execute("""
                SELECT
                    l.driver_id,
                    l.driver_code,
                    COALESCE(d."forename" || ' ' || d."surname", l.driver_code) AS driver_name,
                    l.best_s1_ms,
                    l.best_s2_ms,
                    l.best_s3_ms,
                    l.speed_i1,
                    l.speed_i2,
                    l.speed_fl,
                    l.speed_st,
                    l.is_purple_s1,
                    l.is_purple_s2,
                    l.is_purple_s3
                FROM public.fastf1_lap_details l
                LEFT JOIN public.drivers d ON l.driver_id = d."driverId"
                WHERE l.year = %s AND l.round = %s AND l.session_type = %s
                ORDER BY (COALESCE(l.best_s1_ms, 9e9) + COALESCE(l.best_s2_ms, 9e9) + COALESCE(l.best_s3_ms, 9e9)) ASC;
            """, (year, round_no, sess))
            return cur.fetchall()

    def get_practices(
        self, year: int, round_no: int, session: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        with get_db_cursor() as cur:
            if session:
                cur.execute("""
                    SELECT
                        session_type,
                        position,
                        driver_id,
                        driver_code,
                        driver_name,
                        constructor_id,
                        team_name,
                        best_lap_ms,
                        best_lap_str,
                        gap_str,
                        compound,
                        laps_completed
                    FROM public.fastf1_practice_results
                    WHERE year = %s AND round = %s AND session_type = %s
                    ORDER BY position ASC NULLS LAST;
                """, (year, round_no, session.upper()))
            else:
                cur.execute("""
                    SELECT
                        session_type,
                        position,
                        driver_id,
                        driver_code,
                        driver_name,
                        constructor_id,
                        team_name,
                        best_lap_ms,
                        best_lap_str,
                        gap_str,
                        compound,
                        laps_completed
                    FROM public.fastf1_practice_results
                    WHERE year = %s AND round = %s
                    ORDER BY session_type ASC, position ASC NULLS LAST;
                """, (year, round_no))
            return cur.fetchall()
