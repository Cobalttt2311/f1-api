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
                    c."location",
                    c."country",
                    c."circuitId" AS circuit_id,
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
                SELECT DISTINCT ON (t.driver_code)
                    t.driver_id,
                    t.driver_code,
                    COALESCE(d."forename" || ' ' || d."surname", p.driver_name, t.driver_code) AS driver_name,
                    COALESCE(p.team_name, c."name") AS team_name,
                    t.lap_number,
                    t.lap_time_ms,
                    t.lap_time_str
                FROM public.fastf1_car_telemetry t
                LEFT JOIN public.drivers d ON t.driver_id = d."driverId"
                LEFT JOIN LATERAL (
                    SELECT pr.driver_name, pr.team_name
                    FROM public.fastf1_practice_results pr
                    WHERE pr.year = t.year AND pr.round = t.round AND pr.driver_code = t.driver_code
                    LIMIT 1
                ) p ON TRUE
                LEFT JOIN LATERAL (
                    SELECT con."name"
                    FROM public.results res
                    JOIN public.races rc ON res."raceId" = rc."raceId"
                    JOIN public.constructors con ON res."constructorId" = con."constructorId"
                    WHERE rc."year" = t.year AND rc."round" = t.round AND res."driverId" = t.driver_id
                    LIMIT 1
                ) c ON TRUE
                WHERE t.year = %s AND t.round = %s AND t.session_type = %s
                ORDER BY t.driver_code, t.lap_time_ms ASC NULLS LAST;
            """, (year, round_no, sess))
            drivers = sorted(
                cur.fetchall(),
                key=lambda x: (x["lap_time_ms"] is None, x["lap_time_ms"] or 1e12, x["driver_code"]),
            )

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
                        COALESCE(d."forename" || ' ' || d."surname", p.driver_name, t.driver_code) AS driver_name,
                        COALESCE(p.team_name, c."name") AS team_name,
                        t.lap_number,
                        t.lap_time_ms,
                        t.lap_time_str,
                        t.points_json AS points
                    FROM public.fastf1_car_telemetry t
                    LEFT JOIN public.drivers d ON t.driver_id = d."driverId"
                    LEFT JOIN LATERAL (
                        SELECT pr.driver_name, pr.team_name
                        FROM public.fastf1_practice_results pr
                        WHERE pr.year = t.year AND pr.round = t.round AND pr.driver_code = t.driver_code
                        LIMIT 1
                    ) p ON TRUE
                    LEFT JOIN LATERAL (
                        SELECT con."name"
                        FROM public.results res
                        JOIN public.races rc ON res."raceId" = rc."raceId"
                        JOIN public.constructors con ON res."constructorId" = con."constructorId"
                        WHERE rc."year" = t.year AND rc."round" = t.round AND res."driverId" = t.driver_id
                        LIMIT 1
                    ) c ON TRUE
                    WHERE t.year = %s AND t.round = %s AND t.session_type = %s
                      AND t.driver_code = ANY(%s)
                    ORDER BY t.lap_time_ms ASC NULLS LAST;
                """, (year, round_no, sess, codes))
            else:
                cur.execute("""
                    SELECT
                        t.driver_id,
                        t.driver_code,
                        COALESCE(d."forename" || ' ' || d."surname", p.driver_name, t.driver_code) AS driver_name,
                        COALESCE(p.team_name, c."name") AS team_name,
                        t.lap_number,
                        t.lap_time_ms,
                        t.lap_time_str,
                        t.points_json AS points
                    FROM public.fastf1_car_telemetry t
                    LEFT JOIN public.drivers d ON t.driver_id = d."driverId"
                    LEFT JOIN LATERAL (
                        SELECT pr.driver_name, pr.team_name
                        FROM public.fastf1_practice_results pr
                        WHERE pr.year = t.year AND pr.round = t.round AND pr.driver_code = t.driver_code
                        LIMIT 1
                    ) p ON TRUE
                    LEFT JOIN LATERAL (
                        SELECT con."name"
                        FROM public.results res
                        JOIN public.races rc ON res."raceId" = rc."raceId"
                        JOIN public.constructors con ON res."constructorId" = con."constructorId"
                        WHERE rc."year" = t.year AND rc."round" = t.round AND res."driverId" = t.driver_id
                        LIMIT 1
                    ) c ON TRUE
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
                    COALESCE(d."forename" || ' ' || d."surname", p.driver_name, s.driver_code) AS driver_name,
                    COALESCE(p.team_name, r_info.team_name) AS team_name,
                    r_info.position_order,
                    r_info.grid_position,
                    s.stint_number,
                    s.compound,
                    s.lap_start,
                    s.lap_end,
                    s.tyre_life,
                    s.fresh_tyre
                FROM public.fastf1_tyre_stints s
                LEFT JOIN public.drivers d ON s.driver_id = d."driverId"
                LEFT JOIN LATERAL (
                    SELECT pr.driver_name, pr.team_name
                    FROM public.fastf1_practice_results pr
                    WHERE pr.year = s.year AND pr.round = s.round AND pr.driver_code = s.driver_code
                    LIMIT 1
                ) p ON TRUE
                LEFT JOIN LATERAL (
                    SELECT
                        con."name" AS team_name,
                        res."positionOrder" AS position_order,
                        res."grid" AS grid_position
                    FROM public.results res
                    JOIN public.races rc ON res."raceId" = rc."raceId"
                    JOIN public.constructors con ON res."constructorId" = con."constructorId"
                    WHERE rc."year" = s.year AND rc."round" = s.round
                      AND (res."driverId" = s.driver_id OR EXISTS (
                          SELECT 1 FROM public.drivers d2
                          WHERE d2."driverId" = res."driverId" AND UPPER(d2."code") = UPPER(s.driver_code)
                      ))
                    LIMIT 1
                ) r_info ON TRUE
                WHERE s.year = %s AND s.round = %s AND s.session_type = %s
                ORDER BY COALESCE(r_info.position_order, 999) ASC, s.driver_code ASC, s.stint_number ASC;
            """, (year, round_no, sess))
            return cur.fetchall()

    def get_sectors(self, year: int, round_no: int, session: str) -> List[Dict[str, Any]]:
        sess = session.upper()
        with get_db_cursor() as cur:
            cur.execute("""
                SELECT
                    l.driver_id,
                    l.driver_code,
                    COALESCE(d."forename" || ' ' || d."surname", p.driver_name, l.driver_code) AS driver_name,
                    COALESCE(p.team_name, c."name") AS team_name,
                    COALESCE(ct.lap_time_ms, (l.best_s1_ms + l.best_s2_ms + l.best_s3_ms)) AS best_lap_ms,
                    ct.lap_time_str AS best_lap_str,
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
                LEFT JOIN public.fastf1_car_telemetry ct
                    ON ct.year = l.year AND ct.round = l.round AND ct.session_type = l.session_type AND ct.driver_code = l.driver_code
                LEFT JOIN LATERAL (
                    SELECT pr.driver_name, pr.team_name
                    FROM public.fastf1_practice_results pr
                    WHERE pr.year = l.year AND pr.round = l.round AND pr.driver_code = l.driver_code
                    LIMIT 1
                ) p ON TRUE
                LEFT JOIN LATERAL (
                    SELECT con."name"
                    FROM public.results res
                    JOIN public.races rc ON res."raceId" = rc."raceId"
                    JOIN public.constructors con ON res."constructorId" = con."constructorId"
                    WHERE rc."year" = l.year AND rc."round" = l.round AND res."driverId" = l.driver_id
                    LIMIT 1
                ) c ON TRUE
                WHERE l.year = %s AND l.round = %s AND l.session_type = %s
                ORDER BY COALESCE(ct.lap_time_ms, l.best_s1_ms + l.best_s2_ms + l.best_s3_ms, 9e9) ASC;
            """, (year, round_no, sess))
            return cur.fetchall()

    def get_practices(
        self, year: int, round_no: int, session: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        with get_db_cursor() as cur:
            base_select = """
                SELECT
                    pr.session_type,
                    pr.position,
                    pr.driver_id,
                    COALESCE(d."number"::int, d2."number"::int) AS car_number,
                    pr.driver_code,
                    pr.driver_name,
                    COALESCE(d."url", d2."url") AS driver_wiki_url,
                    pr.constructor_id,
                    pr.team_name,
                    c."url" AS constructor_wiki_url,
                    pr.best_lap_ms,
                    pr.best_lap_str,
                    pr.gap_str,
                    pr.compound,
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
            """
            if session:
                cur.execute(
                    base_select + """
                    WHERE pr.year = %s AND pr.round = %s AND pr.session_type = %s
                    ORDER BY pr.position ASC NULLS LAST;
                """,
                    (year, round_no, session.upper()),
                )
            else:
                cur.execute(
                    base_select + """
                    WHERE pr.year = %s AND pr.round = %s
                    ORDER BY pr.session_type ASC, pr.position ASC NULLS LAST;
                """,
                    (year, round_no),
                )
            return cur.fetchall()

    def get_lap_sessions(self, year: int, round_no: int) -> List[str]:
        found = set()
        with get_db_cursor() as cur:
            cur.execute("SELECT to_regclass('public.fastf1_race_laps') AS tbl;")
            reg = cur.fetchone()
            if reg and reg.get("tbl"):
                cur.execute("""
                    SELECT DISTINCT session_type
                    FROM public.fastf1_race_laps
                    WHERE year = %s AND round = %s;
                """, (year, round_no))
                for r in cur.fetchall():
                    if r.get("session_type"):
                        found.add(str(r["session_type"]).upper())

            if "R" not in found:
                cur.execute("""
                    SELECT 1
                    FROM public.lap_times lt
                    JOIN public.races rc ON lt."raceId" = rc."raceId"
                    WHERE rc."year" = %s AND rc."round" = %s
                    LIMIT 1;
                """, (year, round_no))
                if cur.fetchone():
                    found.add("R")

        order = ["R", "Q", "S", "SQ", "FP1", "FP2", "FP3"]
        return [s for s in order if s in found]

    def get_sprint_qualifying(self, year: int, round_no: int) -> List[Dict[str, Any]]:
        with get_db_cursor() as cur:
            cur.execute("SELECT to_regclass('public.fastf1_sprint_qualifying') AS tbl;")
            reg = cur.fetchone()
            if not reg or not reg.get("tbl"):
                return []
            cur.execute("""
                SELECT
                    sq.position,
                    sq.driver_id,
                    COALESCE(sq.car_number, d."number"::int, d2."number"::int) AS car_number,
                    sq.driver_code,
                    sq.driver_name,
                    COALESCE(d."url", d2."url") AS driver_wiki_url,
                    sq.constructor_id,
                    sq.team_name,
                    c."url" AS constructor_wiki_url,
                    sq.sq1_ms,
                    sq.sq1_str,
                    sq.sq2_ms,
                    sq.sq2_str,
                    sq.sq3_ms,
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
                ORDER BY
                    sq.sq3_ms ASC NULLS LAST,
                    sq.sq2_ms ASC NULLS LAST,
                    sq.sq1_ms ASC NULLS LAST,
                    sq.position ASC NULLS LAST;
            """, (year, round_no))
            return cur.fetchall()

    def get_race_laps(
        self, year: int, round_no: int, session: str = "R"
    ) -> List[Dict[str, Any]]:
        sess = session.upper()
        with get_db_cursor() as cur:
            # 1. Check if fastf1_race_laps table exists and has rows for this (year, round, session)
            cur.execute("SELECT to_regclass('public.fastf1_race_laps') AS tbl;")
            reg = cur.fetchone()
            if reg and reg.get("tbl"):
                cur.execute("""
                    SELECT
                        rl.driver_id,
                        rl.driver_code,
                        COALESCE(d."forename" || ' ' || d."surname", p.driver_name, rl.driver_code) AS driver_name,
                        COALESCE(p.team_name, r_info.team_name) AS team_name,
                        COALESCE(p_sess.position, r_info.position_order) AS position_order,
                        rl.lap_number,
                        rl.lap_time_ms,
                        COALESCE(rl.lap_time_sec, ROUND((rl.lap_time_ms / 1000.0)::numeric, 3)::double precision) AS lap_time_sec,
                        COALESCE(rl.is_pit_out, FALSE) AS is_pit_out,
                        COALESCE(rl.is_pit_in, FALSE) AS is_pit_in,
                        rl.compound
                    FROM public.fastf1_race_laps rl
                    LEFT JOIN public.drivers d ON rl.driver_id = d."driverId"
                    LEFT JOIN LATERAL (
                        SELECT pr.driver_name, pr.team_name
                        FROM public.fastf1_practice_results pr
                        WHERE pr.year = rl.year AND pr.round = rl.round AND pr.driver_code = rl.driver_code
                        LIMIT 1
                    ) p ON TRUE
                    LEFT JOIN LATERAL (
                        SELECT pr.position
                        FROM public.fastf1_practice_results pr
                        WHERE pr.year = rl.year AND pr.round = rl.round
                          AND pr.session_type = rl.session_type
                          AND pr.driver_code = rl.driver_code
                        LIMIT 1
                    ) p_sess ON TRUE
                    LEFT JOIN LATERAL (
                        SELECT
                            con."name" AS team_name,
                            res."positionOrder" AS position_order
                        FROM public.results res
                        JOIN public.races rc ON res."raceId" = rc."raceId"
                        JOIN public.constructors con ON res."constructorId" = con."constructorId"
                        WHERE rc."year" = rl.year AND rc."round" = rl.round
                          AND (res."driverId" = rl.driver_id OR EXISTS (
                              SELECT 1 FROM public.drivers d2
                              WHERE d2."driverId" = res."driverId" AND UPPER(d2."code") = UPPER(rl.driver_code)
                          ))
                        LIMIT 1
                    ) r_info ON TRUE
                    WHERE rl.year = %s AND rl.round = %s AND rl.session_type = %s
                    ORDER BY COALESCE(p_sess.position, r_info.position_order, 999) ASC, rl.driver_code ASC, rl.lap_number ASC;
                """, (year, round_no, sess))
                rows = cur.fetchall()
                if rows:
                    return rows

            # 2. Fallback to public.lap_times + public.pit_stops + public.fastf1_tyre_stints (Race only)
            if sess != "R":
                return []
            cur.execute("""
                SELECT
                    d."driverId" AS driver_id,
                    COALESCE(d."code", UPPER(LEFT(d."surname", 3))) AS driver_code,
                    d."forename" || ' ' || d."surname" AS driver_name,
                    COALESCE(con."name", p.team_name) AS team_name,
                    res."positionOrder" AS position_order,
                    lt."lap" AS lap_number,
                    lt."milliseconds"::double precision AS lap_time_ms,
                    ROUND((lt."milliseconds" / 1000.0)::numeric, 3)::double precision AS lap_time_sec,
                    (
                        EXISTS (
                            SELECT 1 FROM public.pit_stops ps
                            WHERE ps."raceId" = rc."raceId"
                              AND ps."driverId" = lt."driverId"
                              AND (ps."lap" = lt."lap" OR ps."lap" + 1 = lt."lap")
                        )
                        OR EXISTS (
                            SELECT 1 FROM public.fastf1_tyre_stints st
                            WHERE st.year = rc."year"
                              AND st.round = rc."round"
                              AND st.session_type = %s
                              AND UPPER(st.driver_code) = UPPER(COALESCE(d."code", ''))
                              AND st.stint_number > 1
                              AND st.lap_start = lt."lap"
                        )
                    ) AS is_pit_out,
                    FALSE AS is_pit_in,
                    st_comp.compound AS compound
                FROM public.lap_times lt
                JOIN public.races rc ON lt."raceId" = rc."raceId"
                JOIN public.drivers d ON lt."driverId" = d."driverId"
                LEFT JOIN public.results res ON (res."raceId" = rc."raceId" AND res."driverId" = d."driverId")
                LEFT JOIN public.constructors con ON res."constructorId" = con."constructorId"
                LEFT JOIN LATERAL (
                    SELECT pr.team_name
                    FROM public.fastf1_practice_results pr
                    WHERE pr.year = rc."year" AND pr.round = rc."round"
                      AND UPPER(pr.driver_code) = UPPER(COALESCE(d."code", ''))
                    LIMIT 1
                ) p ON TRUE
                LEFT JOIN LATERAL (
                    SELECT st.compound
                    FROM public.fastf1_tyre_stints st
                    WHERE st.year = rc."year" AND st.round = rc."round"
                      AND st.session_type = %s
                      AND UPPER(st.driver_code) = UPPER(COALESCE(d."code", ''))
                      AND lt."lap" BETWEEN COALESCE(st.lap_start, 1) AND COALESCE(st.lap_end, 999)
                    LIMIT 1
                ) st_comp ON TRUE
                WHERE rc."year" = %s AND rc."round" = %s
                ORDER BY COALESCE(res."positionOrder", 999) ASC, driver_code ASC, lt."lap" ASC;
            """, (sess, sess, year, round_no))
            return cur.fetchall()
