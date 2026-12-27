from datetime import datetime
from typing import Dict, List, Optional
from core.cache import ttl_cached
from models.v2.directory import (
    CircuitDetailV2Response,
    CircuitDirectoryCardItem,
    CircuitWinnerItem,
    ConstructorDirectoryItem,
    ConstructorDriverChip,
    DriverDirectoryItem,
    DriverProfileV2Response,
    SeasonConstructorCardItem,
    SeasonDriverCardItem,
)
from repositories.v2.directory_repository import DirectoryRepositoryV2
from repositories.v2.interfaces.Idirectory_repository import IDirectoryRepositoryV2
from services.v2.interfaces.Idirectory_service import IDirectoryServiceV2
from utils.query_helpers import (
    PaginatedData,
    build_pagination,
    format_driver_number,
    format_ordinal,
    split_driver_name,
)


def _format_birth_date(date_str: Optional[str]) -> str:
    if not date_str or str(date_str).strip() in ("-", "", "\\N"):
        return "-"
    try:
        dt = datetime.strptime(str(date_str).strip()[:10], "%Y-%m-%d")
        return dt.strftime("%#d %b %Y") if hasattr(dt, "strftime") else str(date_str)
    except ValueError:
        try:
            dt = datetime.strptime(str(date_str).strip()[:10], "%Y-%m-%d")
            return f"{dt.day} {dt.strftime('%b %Y')}"
        except Exception:
            return str(date_str)


class DirectoryServiceV2(IDirectoryServiceV2):
    def __init__(self, repo: Optional[IDirectoryRepositoryV2] = None):
        self.repo = repo or DirectoryRepositoryV2()

    @ttl_cached("v2_drivers_season", year_arg_index=0)
    def get_season_drivers(self, year: int, search: Optional[str] = None) -> List[SeasonDriverCardItem]:
        rows = self.repo.get_season_drivers(year, search)
        items: List[SeasonDriverCardItem] = []
        for r in rows:
            first_name, last_name = split_driver_name(r.get("driver_name"), "-")
            items.append(
                SeasonDriverCardItem(
                    driver_id=int(r["driver_id"]),
                    permanent_number=format_driver_number(r.get("permanent_number")),
                    driver_code=r.get("driver_code"),
                    driver_name=r.get("driver_name") or "-",
                    first_name=first_name,
                    last_name=last_name,
                    team_name=r.get("team_name") or "Formula 1",
                    nationality=r.get("nationality"),
                    total_points=float(r.get("total_points") or 0),
                    driver_wiki_url=r.get("driver_wiki_url"),
                )
            )
        return items

    def get_drivers_directory(
        self,
        search: Optional[str] = None,
        sort_by: Optional[str] = "full_name",
        sort_dir: Optional[str] = "asc",
        page: int = 1,
        limit: int = 15,
    ) -> PaginatedData[DriverDirectoryItem]:
        safe_limit = max(1, min(limit, 100))
        safe_page = max(1, page)
        total, rows = self.repo.get_drivers_directory(
            search, sort_by, sort_dir, (safe_page - 1) * safe_limit, safe_limit
        )
        pg = build_pagination(safe_page, safe_limit, total)
        if pg["page"] != safe_page and total > 0:
            _, rows = self.repo.get_drivers_directory(search, sort_by, sort_dir, pg["offset"], pg["limit"])

        items = [
            DriverDirectoryItem(
                driver_id=int(r["driver_id"]),
                permanent_number=format_driver_number(r.get("permanent_number")),
                driver_code=r.get("driver_code"),
                full_name=r.get("full_name") or "-",
                nationality=r.get("nationality"),
                driver_wiki_url=r.get("driver_wiki_url"),
            )
            for r in rows
        ]
        return PaginatedData(
            items=items,
            page=pg["page"],
            limit=pg["limit"],
            total_items=pg["total_items"],
            total_pages=pg["total_pages"],
        )

    @ttl_cached("v2_driver_profile", year_kwarg="year")
    def get_driver_profile(self, driver_id: int, year: Optional[int] = None) -> Optional[DriverProfileV2Response]:
        p = self.repo.get_driver_profile(driver_id, year=year)
        if not p:
            return None
        teams_raw = str(p.get("teams_driven_for") or "")
        teams_list = [t.strip() for t in teams_raw.split(",") if t.strip()]
        s_pos = p.get("season_position")
        s_badge = f"P{int(s_pos):02d}" if s_pos is not None else "—"
        s_ord = format_ordinal(s_pos) if s_pos is not None else "-"
        try:
            b_dt = datetime.strptime(str(p.get("birth_date") or "").strip()[:10], "%Y-%m-%d")
            birth_fmt = f"{b_dt.day} {b_dt.strftime('%b %Y')}"
        except Exception:
            birth_fmt = str(p.get("birth_date") or "-")

        return DriverProfileV2Response(
            driver_id=int(p["driverId"]),
            full_name=p.get("full_name") or "-",
            driver_code=p.get("driver_code"),
            permanent_number=format_driver_number(p.get("permanent_number")),
            birth_date_formatted=birth_fmt,
            nationality=p.get("nationality"),
            driver_wiki_url=p.get("driver_wiki_url"),
            total_races_entered=int(p.get("total_races_entered") or 0),
            total_career_wins=int(p.get("total_career_wins") or 0),
            total_career_podiums=int(p.get("total_career_podiums") or 0),
            total_career_points=float(p.get("total_career_points") or 0),
            total_career_poles=int(p.get("total_career_poles") or 0),
            total_fastest_laps=int(p.get("total_fastest_laps") or 0),
            total_dnfs=int(p.get("total_dnfs") or 0),
            world_championships=int(p.get("world_championships") or 0),
            highest_grid=int(p["highest_grid"]) if p.get("highest_grid") is not None else None,
            seasons_active=p.get("seasons_active"),
            teams_list=teams_list,
            season_year=p.get("season_year"),
            season_position=int(s_pos) if s_pos is not None else None,
            season_position_badge=s_badge,
            season_position_ordinal=s_ord,
            season_points=float(p["season_points"]) if p.get("season_points") is not None else None,
            season_team=p.get("season_team"),
        )

    @ttl_cached("v2_constructors_season", year_arg_index=0)
    def get_season_constructors(self, year: int, search: Optional[str] = None) -> List[SeasonConstructorCardItem]:
        teams, drivers = self.repo.get_season_constructors(year, search)
        by_team: Dict[str, List[ConstructorDriverChip]] = {}
        for d in drivers:
            t_key = str(d.get("team_name") or "").strip().lower()
            if not t_key:
                continue
            by_team.setdefault(t_key, [])
            if len(by_team[t_key]) < 3:
                by_team[t_key].append(
                    ConstructorDriverChip(
                        driver_name=d.get("driver_name") or "-",
                        driver_code=d.get("driver_code"),
                        driver_wiki_url=d.get("driver_wiki_url"),
                    )
                )

        return [
            SeasonConstructorCardItem(
                constructor_name=t.get("constructor_name") or "-",
                nationality=t.get("nationality"),
                total_points=float(t.get("total_points") or 0),
                constructor_wiki_url=t.get("constructor_wiki_url"),
                drivers=by_team.get(str(t.get("constructor_name") or "").strip().lower(), []),
            )
            for t in teams
        ]

    def get_constructors_directory(
        self,
        search: Optional[str] = None,
        sort_by: Optional[str] = "constructor_name",
        sort_dir: Optional[str] = "asc",
        page: int = 1,
        limit: int = 15,
    ) -> PaginatedData[ConstructorDirectoryItem]:
        safe_limit = max(1, min(limit, 100))
        safe_page = max(1, page)
        total, rows = self.repo.get_constructors_directory(
            search, sort_by, sort_dir, (safe_page - 1) * safe_limit, safe_limit
        )
        pg = build_pagination(safe_page, safe_limit, total)
        if pg["page"] != safe_page and total > 0:
            _, rows = self.repo.get_constructors_directory(search, sort_by, sort_dir, pg["offset"], pg["limit"])

        items = [
            ConstructorDirectoryItem(
                constructor_id=int(r["constructor_id"]),
                constructor_name=r.get("constructor_name") or "-",
                constructor_nationality=r.get("constructor_nationality"),
                constructor_wiki_url=r.get("constructor_wiki_url"),
            )
            for r in rows
        ]
        return PaginatedData(
            items=items,
            page=pg["page"],
            limit=pg["limit"],
            total_items=pg["total_items"],
            total_pages=pg["total_pages"],
        )

    def get_circuits_directory(
        self, search: Optional[str] = None, page: int = 1, limit: int = 12
    ) -> PaginatedData[CircuitDirectoryCardItem]:
        safe_limit = max(1, min(limit, 100))
        safe_page = max(1, page)
        total, rows = self.repo.get_circuits_directory(search, (safe_page - 1) * safe_limit, safe_limit)
        pg = build_pagination(safe_page, safe_limit, total)
        if pg["page"] != safe_page and total > 0:
            _, rows = self.repo.get_circuits_directory(search, pg["offset"], pg["limit"])

        items = [
            CircuitDirectoryCardItem(
                circuit_id=int(r["circuit_id"]),
                circuit_name=r.get("circuit_name") or "-",
                location=r.get("location"),
                country=r.get("country"),
                altitude_meters=int(r["altitude_meters"]) if r.get("altitude_meters") not in (None, "", "\\N") else None,
            )
            for r in rows
        ]
        return PaginatedData(
            items=items,
            page=pg["page"],
            limit=pg["limit"],
            total_items=pg["total_items"],
            total_pages=pg["total_pages"],
        )

    @ttl_cached("v2_circuit_detail")
    def get_circuit_detail(self, circuit_id: int) -> Optional[CircuitDetailV2Response]:
        row = self.repo.get_circuit_detail(circuit_id)
        if not row:
            return None
        l_km = row.get("length_km")
        length_display = f"{float(l_km):.3f}" if l_km is not None else "—"
        winners = [
            CircuitWinnerItem(
                year=int(h["year"]),
                grand_prix_name=h.get("grand_prix_name") or "-",
                winner_name=h.get("winner_name") or "—",
                winning_team=h.get("winning_team") or "—",
                winning_time=str(h.get("winning_time") or "—"),
                race_wiki_url=h.get("race_wiki_url"),
                driver_wiki_url=h.get("driver_wiki_url"),
                constructor_wiki_url=h.get("constructor_wiki_url"),
            )
            for h in (row.get("winners_history") or [])
        ]
        return CircuitDetailV2Response(
            circuit_id=int(row["circuit_id"]),
            circuit_name=row.get("circuit_name") or "-",
            location=row.get("location"),
            country=row.get("country"),
            circuit_wiki_url=row.get("circuit_wiki_url"),
            first_grand_prix=int(row["first_grand_prix"]) if row.get("first_grand_prix") is not None else None,
            number_of_gps=int(row.get("number_of_gps") or 0),
            length_km=float(l_km) if l_km is not None else None,
            length_display=length_display,
            lap_record_time=row.get("lap_record_time"),
            lap_record_driver=row.get("lap_record_driver"),
            lap_record_year=int(row["lap_record_year"]) if row.get("lap_record_year") is not None else None,
            winners_history=winners,
        )
