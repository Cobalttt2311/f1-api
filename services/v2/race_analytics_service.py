from typing import Optional
from core.cache import ttl_cached
from models.v2.race_analytics import (
    LapChartV2Response,
    LaptimeRecordsV2Response,
    QualifyingComparisonV2Response,
    QualifyingDriverOption,
    QualifyingMetaResponse,
    QualifyingWeather,
    RaceAnalyticsRoundItem,
    RaceAnalyticsRoundsResponse,
    TyreStrategyV2Response,
)
from repositories.v2.interfaces.Irace_analytics_repository import IRaceAnalyticsRepositoryV2
from repositories.v2.race_analytics_repository import RaceAnalyticsRepositoryV2
from services.v2.interfaces.Irace_analytics_service import IRaceAnalyticsServiceV2
from services.v2.race_analytics_compute import (
    compute_comparison_payload,
    compute_lap_chart_board,
    compute_laptime_records,
    compute_qualifying_timing_tower,
    compute_tyre_strategy,
    enrich_driver_meta,
)


class RaceAnalyticsServiceV2(IRaceAnalyticsServiceV2):
    def __init__(self, repo: Optional[IRaceAnalyticsRepositoryV2] = None):
        self.repo = repo or RaceAnalyticsRepositoryV2()

    @ttl_cached("v2_ra_rounds", year_arg_index=0)
    def get_rounds(self, year: int) -> RaceAnalyticsRoundsResponse:
        ff1_rounds = self.repo.get_available_fastf1_rounds(year)
        if ff1_rounds:
            return RaceAnalyticsRoundsResponse(
                has_fastf1=True,
                rounds=[
                    RaceAnalyticsRoundItem(
                        round=int(r["round"]),
                        grand_prix_name=r.get("grand_prix_name"),
                        circuit_name=r.get("circuit_name"),
                        location=r.get("location"),
                        country=r.get("country"),
                        circuit_id=r.get("circuit_id"),
                    )
                    for r in ff1_rounds
                ],
            )
        cal = self.repo.get_calendar_fallback_rounds(year)
        return RaceAnalyticsRoundsResponse(
            has_fastf1=False,
            rounds=[
                RaceAnalyticsRoundItem(
                    round=int(r["round"]),
                    grand_prix_name=r.get("grand_prix_name"),
                    circuit_name=r.get("circuit_name"),
                    location=r.get("location"),
                    country=r.get("country"),
                    circuit_id=r.get("circuit_id"),
                )
                for r in cal
            ],
        )

    @ttl_cached("v2_ra_quali_meta", year_arg_index=0)
    def get_qualifying_meta(
        self, year: int, round_no: int, sort_dir: str = "asc"
    ) -> QualifyingMetaResponse:
        overview = self.repo.get_overview(year, round_no, "Q")
        sectors_raw = self.repo.get_sectors(year, round_no, "Q")
        quali_laps_raw = self.repo.get_race_laps(year, round_no, "Q")

        weather_raw = overview.get("weather")
        weather = (
            QualifyingWeather(
                air_temp_avg=weather_raw.get("air_temp_avg"),
                track_temp_avg=weather_raw.get("track_temp_avg"),
                humidity_avg=weather_raw.get("humidity_avg"),
                rainfall=bool(weather_raw.get("rainfall")),
            )
            if weather_raw
            else None
        )

        driver_options = []
        for raw in (overview.get("drivers") or []):
            d = enrich_driver_meta(raw)
            driver_options.append(
                QualifyingDriverOption(
                    driver_code=d["driver_code"],
                    driver_name=d["driver_name"],
                    team_name=d["team_name"],
                    lap_time_ms=float(d["lap_time_ms"]) if d.get("lap_time_ms") is not None else None,
                    lap_time_str=d.get("lap_time_str"),
                )
            )

        tower = compute_qualifying_timing_tower(sectors_raw, quali_laps_raw, sort_dir=sort_dir)

        return QualifyingMetaResponse(
            year=year,
            round=round_no,
            weather=weather,
            driver_options=driver_options,
            timing_tower=tower["rows"],
            show_tyre_col=tower["show_tyre_col"],
            show_laps_col=tower["show_laps_col"],
        )

    @ttl_cached("v2_ra_quali_comp", year_arg_index=0)
    def get_qualifying_comparison(
        self, year: int, round_no: int, drivers: Optional[str] = None
    ) -> QualifyingComparisonV2Response:
        driver_list = [d.strip().upper() for d in drivers.split(",") if d.strip()] if drivers else None
        overview = self.repo.get_overview(year, round_no, "Q")
        driver_options = [enrich_driver_meta(d) for d in (overview.get("drivers") or [])]

        if not driver_list and driver_options:
            driver_list = [d["driver_code"] for d in driver_options[:2]]

        comp_raw = self.repo.get_lap_comparison(year, round_no, "Q", driver_list)
        sectors_raw = self.repo.get_sectors(year, round_no, "Q")
        tower = compute_qualifying_timing_tower(sectors_raw, [], sort_dir="asc")

        payload = compute_comparison_payload(
            raw_drivers=comp_raw.get("drivers") or [],
            requested_codes=driver_list,
            corners=comp_raw.get("corners") or [],
            driver_options=driver_options,
            sector_map=tower["sector_map"],
            sector_mins=tower["sector_mins"],
        )

        return QualifyingComparisonV2Response(year=year, round=round_no, **payload)

    @ttl_cached("v2_ra_tyre_strategy", year_arg_index=0)
    def get_tyre_strategy(
        self, year: int, round_no: int, session: str = "R"
    ) -> TyreStrategyV2Response:
        race_stints = self.repo.get_stints(year, round_no, "R")
        sprint_stints = self.repo.get_stints(year, round_no, "S")
        overview = self.repo.get_overview(year, round_no, "Q")
        driver_options = [enrich_driver_meta(d) for d in (overview.get("drivers") or [])]
        payload = compute_tyre_strategy(race_stints, sprint_stints, session, driver_options)
        return TyreStrategyV2Response(**payload)

    @ttl_cached("v2_ra_laptime_records", year_arg_index=0)
    def get_laptime_records(
        self, year: int, round_no: int, session: str = "R"
    ) -> LaptimeRecordsV2Response:
        api_sessions = self.repo.get_lap_sessions(year, round_no)
        req_sess = str(session or "R").upper()
        active_sess = req_sess if (not api_sessions or req_sess in api_sessions) else api_sessions[0]

        race_laps_raw = self.repo.get_race_laps(year, round_no, active_sess)
        race_stints_raw = self.repo.get_stints(year, round_no, "R") if active_sess == "R" else []
        payload = compute_laptime_records(race_laps_raw, race_stints_raw, api_sessions, active_sess)
        return LaptimeRecordsV2Response(**payload)

    @ttl_cached("v2_ra_lap_chart", year_arg_index=0)
    def get_lap_chart(self, year: int, round_no: int) -> LapChartV2Response:
        gp_name, raw_laps, race_results = self.repo.get_lap_chart_raw(year, round_no)
        payload = compute_lap_chart_board(raw_laps, race_results, year, gp_name, round_no)
        return LapChartV2Response(**payload)
