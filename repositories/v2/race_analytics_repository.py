from typing import Any, Dict, List, Optional, Tuple
from core.database import get_db_cursor
from repositories.telemetry_repository import TelemetryRepository
from repositories.v2.interfaces.Irace_analytics_repository import IRaceAnalyticsRepositoryV2


class RaceAnalyticsRepositoryV2(IRaceAnalyticsRepositoryV2):
    def __init__(self):
        self._fastf1_repo = TelemetryRepository()

    def get_available_fastf1_rounds(self, year: int) -> List[Dict[str, Any]]:
        return self._fastf1_repo.get_available_rounds(year)

    def get_calendar_fallback_rounds(self, year: int) -> List[Dict[str, Any]]:
        with get_db_cursor() as cur:
            cur.execute("""
                SELECT
                    r."round",
                    r."name" AS grand_prix_name,
                    c."name" AS circuit_name,
                    c."location",
                    c."country",
                    c."circuitId" AS circuit_id
                FROM public.races r
                JOIN public.circuits c ON r."circuitId" = c."circuitId"
                WHERE r."year" = %s
                ORDER BY r."round" ASC;
            """, (year,))
            return cur.fetchall()

    def get_overview(self, year: int, round_no: int, session_type: str = "Q") -> Dict[str, Any]:
        return self._fastf1_repo.get_overview(year, round_no, session_type)

    def get_lap_comparison(
        self, year: int, round_no: int, session_type: str = "Q", drivers: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        return self._fastf1_repo.get_lap_comparison(year, round_no, session_type, drivers)

    def get_stints(self, year: int, round_no: int, session_type: str = "R") -> List[Dict[str, Any]]:
        return self._fastf1_repo.get_stints(year, round_no, session_type)

    def get_sectors(self, year: int, round_no: int, session_type: str = "Q") -> List[Dict[str, Any]]:
        return self._fastf1_repo.get_sectors(year, round_no, session_type)

    def get_lap_sessions(self, year: int, round_no: int) -> List[str]:
        return self._fastf1_repo.get_lap_sessions(year, round_no)

    def get_race_laps(self, year: int, round_no: int, session_type: str = "R") -> List[Dict[str, Any]]:
        return self._fastf1_repo.get_race_laps(year, round_no, session_type)

    def get_lap_chart_raw(
        self, year: int, round_no: int
    ) -> Tuple[str, List[Dict[str, Any]], List[Dict[str, Any]]]:
        with get_db_cursor() as cur:
            cur.execute("""
                SELECT r."name" AS grand_prix_name
                FROM public.races r
                WHERE r."year" = %s AND r."round" = %s
                LIMIT 1;
            """, (year, round_no))
            race_row = cur.fetchone()
            gp_name = race_row["grand_prix_name"] if race_row else f"Round {round_no}"

            cur.execute("""
                SELECT
                    lt."lap",
                    lt."position" AS track_position,
                    d."code" AS driver_code,
                    d."forename" || ' ' || d."surname" AS driver_name
                FROM public.lap_times lt
                JOIN public.races rc ON lt."raceId" = rc."raceId"
                JOIN public.drivers d ON lt."driverId" = d."driverId"
                WHERE rc."year" = %s AND rc."round" = %s
                ORDER BY lt."lap" ASC, lt."position" ASC;
            """, (year, round_no))
            raw_laps = cur.fetchall()

            cur.execute("""
                SELECT
                    r."positionOrder" AS position_order,
                    d."code" AS driver_code,
                    d."forename" || ' ' || d."surname" AS driver_name,
                    c."name" AS team_name
                FROM public.results r
                JOIN public.races rc ON r."raceId" = rc."raceId"
                JOIN public.drivers d ON r."driverId" = d."driverId"
                JOIN public.constructors c ON r."constructorId" = c."constructorId"
                WHERE rc."year" = %s AND rc."round" = %s
                ORDER BY r."positionOrder" ASC;
            """, (year, round_no))
            race_results = cur.fetchall()

        return gp_name, raw_laps, race_results
