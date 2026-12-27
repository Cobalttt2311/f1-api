"""
Pure Python Telemetry & Lap-Chart Computation Engine
Moves heavy per-point interpolation, breakdown %, corner speed zones,
track map SVG projection/label placement, sector classification, stint timelines,
laptime matrix aggregation, and lap-chart ranking out of the browser into f1-api.
"""

import math
from typing import Any, Dict, List, Optional, Tuple
from utils.query_helpers import format_ms_to_lap_str, format_ordinal, split_driver_name

COMPOUND_META: Dict[str, Dict[str, Any]] = {
    "SOFT": {"label": "SOFT", "short": "S", "color": "#ef4444", "icon": "/assets/tyres/0.0.png"},
    "MEDIUM": {"label": "MEDIUM", "short": "M", "color": "#facc15", "icon": "/assets/tyres/1.0.png"},
    "HARD": {"label": "HARD", "short": "H", "color": "#f3f4f6", "icon": "/assets/tyres/2.0.png"},
    "INTERMEDIATE": {"label": "INTERMEDIATE", "short": "I", "color": "#22c55e", "icon": "/assets/tyres/3.0.png"},
    "WET": {"label": "WET", "short": "W", "color": "#3b82f6", "icon": "/assets/tyres/4.0.png"},
}

DRIVER_FALLBACK_MAP: Dict[str, Dict[str, str]] = {
    "RUS": {"name": "George Russell", "team": "Mercedes"},
    "ANT": {"name": "Kimi Antonelli", "team": "Mercedes"},
    "LEC": {"name": "Charles Leclerc", "team": "Ferrari"},
    "HAM": {"name": "Lewis Hamilton", "team": "Ferrari"},
    "VER": {"name": "Max Verstappen", "team": "Red Bull"},
    "HAD": {"name": "Isack Hadjar", "team": "Red Bull"},
    "LAW": {"name": "Liam Lawson", "team": "RB F1 Team"},
    "TSU": {"name": "Yuki Tsunoda", "team": "RB F1 Team"},
    "LIN": {"name": "Arvid Lindblad", "team": "RB F1 Team"},
    "NOR": {"name": "Lando Norris", "team": "McLaren"},
    "PIA": {"name": "Oscar Piastri", "team": "McLaren"},
    "ALO": {"name": "Fernando Alonso", "team": "Aston Martin"},
    "STR": {"name": "Lance Stroll", "team": "Aston Martin"},
    "GAS": {"name": "Pierre Gasly", "team": "Alpine"},
    "DOO": {"name": "Jack Doohan", "team": "Alpine"},
    "COL": {"name": "Franco Colapinto", "team": "Alpine"},
    "ALB": {"name": "Alexander Albon", "team": "Williams"},
    "SAI": {"name": "Carlos Sainz", "team": "Williams"},
    "OCO": {"name": "Esteban Ocon", "team": "Haas F1 Team"},
    "BEA": {"name": "Oliver Bearman", "team": "Haas F1 Team"},
    "HUL": {"name": "Nico Hulkenberg", "team": "Audi"},
    "BOR": {"name": "Gabriel Bortoleto", "team": "Audi"},
    "PER": {"name": "Sergio Perez", "team": "Cadillac"},
    "BOT": {"name": "Valtteri Bottas", "team": "Cadillac"},
    "RIC": {"name": "Daniel Ricciardo", "team": "RB F1 Team"},
    "MAG": {"name": "Kevin Magnussen", "team": "Haas F1 Team"},
    "ZHO": {"name": "Guanyu Zhou", "team": "Kick Sauber"},
}

TEAM_COLORS: Dict[str, str] = {
    "ferrari": "#E80020",
    "mclaren": "#FF8000",
    "williams": "#005AFF",
    "mercedes": "#00D2BE",
    "red_bull": "#3671C6",
    "redbull": "#3671C6",
    "aston_martin": "#00665E",
    "alpine": "#0093CC",
    "alpine_f1_team": "#0093CC",
    "haas": "#B6BABD",
    "haas_f1_team": "#B6BABD",
    "audi": "#E0002B",
    "cadillac": "#262B36",
    "racing_bulls": "#6692FF",
    "rb": "#6692FF",
    "rb_f1_team": "#6692FF",
    "visa_cash_app_rb": "#6692FF",
    "sauber": "#52E252",
    "kick_sauber": "#52E252",
    "alfa_romeo": "#900000",
    "alpha_tauri": "#2B4562",
    "alphatauri": "#2B4562",
    "toro_rosso": "#003F6B",
    "force_india": "#FF8000",
    "racing_point": "#F596C8",
    "renault": "#FFF500",
    "lotus": "#006A4E",
    "bmw_sauber": "#0066B3",
    "brawn": "#B5E61D",
    "toyota": "#E50000",
    "honda": "#FFFFFF",
    "default": "#E10600",
}

ACTIVE_DRIVER_TEAMS: Dict[str, str] = {
    "VER": "red_bull", "HAD": "red_bull", "LEC": "ferrari", "HAM": "ferrari",
    "NOR": "mclaren", "PIA": "mclaren", "RUS": "mercedes", "ANT": "mercedes",
    "ALO": "aston_martin", "STR": "aston_martin", "GAS": "alpine", "COL": "alpine",
    "DOO": "alpine", "BEA": "haas", "OCO": "haas", "ALB": "williams",
    "SAI": "williams", "LIN": "racing_bulls", "LAW": "racing_bulls", "TSU": "racing_bulls",
    "HUL": "audi", "BOR": "audi", "BOT": "cadillac", "PER": "cadillac",
}

ALT_TRACE_PALETTE: List[str] = [
    "#fde047", "#38bdf8", "#a855f7", "#fb923c", "#f43f5e",
    "#4ade80", "#22d3ee", "#e879f9", "#facc15",
]

HISTORICAL_DRIVER_COLOR = "#C5A059"

LAP_SESSION_LABELS: Dict[str, str] = {
    "R": "Race",
    "Q": "Qualifying",
    "S": "Sprint",
    "SQ": "Sprint Qualifying",
    "FP1": "Free Practice 1",
    "FP2": "Free Practice 2",
    "FP3": "Free Practice 3",
}


def get_team_color(team_name: Optional[str]) -> str:
    if not team_name:
        return TEAM_COLORS["default"]
    clean = str(team_name).lower().replace(" ", "_").replace("-", "_")
    for key, color in TEAM_COLORS.items():
        if key != "default" and key in clean:
            return color
    return TEAM_COLORS["default"]


def get_driver_color(driver_code: Optional[str], team_name: Optional[str], season: int = 2026) -> str:
    code = str(driver_code or "").upper()
    if team_name:
        clean = str(team_name).lower().replace(" ", "_").replace("-", "_")
        for key, color in TEAM_COLORS.items():
            if key != "default" and key in clean:
                return color
    if code in ACTIVE_DRIVER_TEAMS:
        return TEAM_COLORS.get(ACTIVE_DRIVER_TEAMS[code], TEAM_COLORS["default"])
    return HISTORICAL_DRIVER_COLOR


def get_driver_code(driver_name: Optional[str], code: Optional[str]) -> str:
    c = str(code or "").strip()
    if c and c != "\\N" and len(c) >= 2:
        return c.upper()
    parts = str(driver_name or "DRV").strip().split()
    return (parts[-1][:3] if parts else "DRV").upper()


def enrich_driver_meta(d: Dict[str, Any]) -> Dict[str, Any]:
    out = dict(d)
    code = str(out.get("driver_code") or "").strip().upper()
    fb = DRIVER_FALLBACK_MAP.get(code, {})
    raw_name = out.get("driver_name")
    out["driver_code"] = code
    out["driver_name"] = raw_name if (raw_name and raw_name != code) else (fb.get("name") or code)
    out["team_name"] = out.get("team_name") or fb.get("team") or ""
    return out


def get_compound_meta(compound: Optional[str]) -> Dict[str, Any]:
    key = str(compound or "").strip().upper()
    if key in COMPOUND_META:
        return COMPOUND_META[key]
    return {
        "label": key or "UNKNOWN",
        "short": key[0] if key else "?",
        "color": "#64748b",
        "icon": None,
    }


def resolve_comparison_colors(drivers: List[Dict[str, Any]]) -> List[str]:
    used = set()
    alt_idx = 0
    colors: List[str] = []
    for idx, drv in enumerate(drivers):
        base = (
            get_team_color(drv.get("team_name"))
            if drv.get("team_name")
            else ALT_TRACE_PALETTE[idx % len(ALT_TRACE_PALETTE)]
        )
        norm = base.lower()
        if norm not in used:
            used.add(norm)
            colors.append(base)
            continue
        while alt_idx < len(ALT_TRACE_PALETTE) and ALT_TRACE_PALETTE[alt_idx].lower() in used:
            alt_idx += 1
        chosen = ALT_TRACE_PALETTE[alt_idx % len(ALT_TRACE_PALETTE)] if ALT_TRACE_PALETTE else "#fde047"
        alt_idx += 1
        used.add(chosen.lower())
        colors.append(chosen)
    return colors


def compute_lap_breakdown(points: List[Dict[str, Any]]) -> Dict[str, int]:
    """Calculates % Full Throttle, % Heavy Braking, and % Cornering on the server."""
    if not points:
        return {"full_throttle": 0, "heavy_braking": 0, "cornering": 0}
    full_t = 0
    braking = 0
    for p in points:
        if p.get("b"):
            braking += 1
        elif (p.get("th") or 0) >= 95:
            full_t += 1
    total = max(1, len(points))
    ft_pct = int(round((full_t / total) * 100))
    br_pct = int(round((braking / total) * 100))
    co_pct = max(0, 100 - ft_pct - br_pct)
    return {"full_throttle": ft_pct, "heavy_braking": br_pct, "cornering": co_pct}


def interpolate_at_distance(points: List[Dict[str, Any]], target_dist: float) -> Optional[Dict[str, Any]]:
    if not points:
        return None
    if target_dist <= (points[0].get("d") or 0):
        return points[0]
    last = points[-1]
    if target_dist >= (last.get("d") or 0):
        return last
    # Binary search
    lo, hi = 0, len(points) - 1
    while lo < hi:
        mid = (lo + hi) >> 1
        if (points[mid].get("d") or 0) < target_dist:
            lo = mid + 1
        else:
            hi = mid
    if lo == 0:
        return points[0]
    p0 = points[lo - 1]
    p1 = points[lo]
    d0 = float(p0.get("d") or 0)
    d1 = float(p1.get("d") or 0)
    span = max(0.001, d1 - d0)
    ratio = (target_dist - d0) / span
    return {
        "d": target_dist,
        "t": float(p0.get("t") or 0) + (float(p1.get("t") or 0) - float(p0.get("t") or 0)) * ratio,
        "s": float(p0.get("s") or 0) + (float(p1.get("s") or 0) - float(p0.get("s") or 0)) * ratio,
        "th": float(p0.get("th") or 0) + (float(p1.get("th") or 0) - float(p0.get("th") or 0)) * ratio,
        "b": bool(p0.get("b")) if ratio < 0.5 else bool(p1.get("b")),
    }


def build_corner_zones(corners: List[Dict[str, Any]], points: List[Dict[str, Any]], max_dist: float) -> List[Dict[str, Any]]:
    if not corners:
        return []
    zones: List[Dict[str, Any]] = []
    i = 0
    n = len(corners)
    while i < n:
        start_c = corners[i]
        end_c = start_c
        group_corners = [start_c]
        while i + 1 < n and (float(corners[i + 1].get("distance") or 0) - float(end_c.get("distance") or 0)) < 260:
            i += 1
            end_c = corners[i]
            group_corners.append(end_c)
        d_start = max(0.0, float(start_c.get("distance") or 0) - 90.0)
        d_end = min(max_dist, float(end_c.get("distance") or 0) + 90.0)
        min_zone_spd = float("inf")
        for gc in group_corners:
            pt = interpolate_at_distance(points, float(gc.get("distance") or 0))
            if pt and pt.get("s") is not None and pt["s"] < min_zone_spd:
                min_zone_spd = pt["s"]
        spd = min_zone_spd if math.isfinite(min_zone_spd) else 180.0
        speed_class = "LOW SPEED" if spd < 145 else ("MEDIUM SPEED" if spd < 225 else "HIGH SPEED")
        zones.append({
            "d_start": round(d_start, 2),
            "d_end": round(d_end, 2),
            "d_center": round((d_start + d_end) / 2.0, 2),
            "speed_class": speed_class,
        })
        i += 1
    return zones


def build_track_map_geometry(
    drivers: List[Dict[str, Any]],
    driver_colors: List[str],
    corners: List[Dict[str, Any]],
) -> Optional[Dict[str, Any]]:
    if not drivers:
        return None
    pts = drivers[0].get("points") or []
    valid = [p for p in pts if p.get("x") is not None and p.get("y") is not None]
    if len(valid) < 2:
        return None

    min_x = min(float(p["x"]) for p in valid)
    max_x = max(float(p["x"]) for p in valid)
    min_y = min(float(p["y"]) for p in valid)
    max_y = max(float(p["y"]) for p in valid)

    w, h = 640.0, 360.0
    pad_x, pad_y = 28.0, 26.0
    span_x = max(1.0, max_x - min_x)
    span_y = max(1.0, max_y - min_y)
    scale = min((w - pad_x * 2) / span_x, (h - pad_y * 2) / span_y)
    offset_x = (w - span_x * scale) / 2.0
    offset_y = (h - span_y * scale) / 2.0

    def project(x: float, y: float) -> Tuple[float, float]:
        return (offset_x + (x - min_x) * scale, h - (offset_y + (y - min_y) * scale))

    projected = []
    for p in valid:
        px, py = project(float(p["x"]), float(p["y"]))
        projected.append({
            "d": float(p.get("d") or 0),
            "s": float(p.get("s") or 0),
            "px": px,
            "py": py,
        })

    c1 = driver_colors[0] if driver_colors else "#e10600"
    segments = []
    for i in range(1, len(projected)):
        a = projected[i - 1]
        b = projected[i]
        best_spd = b["s"]
        seg_color = c1
        for d_idx in range(1, len(drivers)):
            d_pts = drivers[d_idx].get("points") or []
            if len(d_pts) > 1:
                p_other = interpolate_at_distance(d_pts, b["d"])
                if p_other and float(p_other.get("s") or 0) > best_spd:
                    best_spd = float(p_other.get("s") or 0)
                    seg_color = driver_colors[d_idx] if d_idx < len(driver_colors) else c1
        segments.append({
            "x1": round(a["px"], 2),
            "y1": round(a["py"], 2),
            "x2": round(b["px"], 2),
            "y2": round(b["py"], 2),
            "color": seg_color,
        })

    full_path_d = " ".join(
        f"{'M' if idx == 0 else 'L'} {p['px']:.1f} {p['py']:.1f}"
        for idx, p in enumerate(projected)
    )

    def min_dist_to_track(x: float, y: float) -> float:
        min_d = float("inf")
        for i in range(1, len(projected)):
            ax, ay = projected[i - 1]["px"], projected[i - 1]["py"]
            bx, by = projected[i]["px"], projected[i]["py"]
            dx, dy = bx - ax, by - ay
            len2 = dx * dx + dy * dy
            t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / len2)) if len2 > 0 else 0.0
            cx, cy = ax + t * dx, ay + t * dy
            d = math.hypot(x - cx, y - cy)
            if d < min_d:
                min_d = d
        return min_d

    def get_corner_anchor(c: Dict[str, Any]):
        best_idx = 0
        best_diff = float("inf")
        if c.get("distance") is not None:
            cd = float(c["distance"])
            for i, pp in enumerate(projected):
                diff = abs(pp["d"] - cd)
                if diff < best_diff:
                    best_diff = diff
                    best_idx = i
        elif c.get("x") is not None and c.get("y") is not None:
            prx, pry = project(float(c["x"]), float(c["y"]))
            for i, pp in enumerate(projected):
                diff = math.hypot(pp["px"] - prx, pp["py"] - pry)
                if diff < best_diff:
                    best_diff = diff
                    best_idx = i

        n_pts = len(projected)
        p0 = projected[best_idx]
        p_prev = projected[(best_idx - 4 + n_pts) % n_pts]
        p_next = projected[(best_idx + 4) % n_pts]

        tx, ty = p_next["px"] - p_prev["px"], p_next["py"] - p_prev["py"]
        t_len = math.hypot(tx, ty) or 1.0
        ux, uy = tx / t_len, ty / t_len
        n1x, n1y = -uy, ux
        n2x, n2y = uy, -ux

        v1x, v1y = p_prev["px"] - p0["px"], p_prev["py"] - p0["py"]
        v2x, v2y = p_next["px"] - p0["px"], p_next["py"] - p0["py"]
        bx, by = -(v1x + v2x), -(v1y + v2y)
        b_len = math.hypot(bx, by)
        if b_len > 0.5:
            bx, by = bx / b_len, by / b_len
        else:
            bx, by = n1x, n1y
        return p0["px"], p0["py"], ux, uy, n1x, n1y, n2x, n2y, bx, by

    turn_labels: List[Dict[str, Any]] = []
    offset_dist = 17.5
    for idx, c in enumerate(corners):
        if c.get("distance") is None and (c.get("x") is None or c.get("y") is None):
            continue
        px, py, ux, uy, n1x, n1y, n2x, n2y, bx, by = get_corner_anchor(c)
        a1 = math.hypot(n1x + 0.45 * ux, n1y + 0.45 * uy) or 1.0
        a2 = math.hypot(n1x - 0.45 * ux, n1y - 0.45 * uy) or 1.0
        a3 = math.hypot(n2x + 0.45 * ux, n2y + 0.45 * uy) or 1.0
        a4 = math.hypot(n2x - 0.45 * ux, n2y - 0.45 * uy) or 1.0
        dirs = [
            (n1x, n1y, 1.0),
            (n2x, n2y, 1.0),
            (bx, by, 1.2),
            (-bx, -by, 0.9),
            ((n1x + 0.45 * ux) / a1, (n1y + 0.45 * uy) / a1, 0.7),
            ((n1x - 0.45 * ux) / a2, (n1y - 0.45 * uy) / a2, 0.7),
            ((n2x + 0.45 * ux) / a3, (n2y + 0.45 * uy) / a3, 0.7),
            ((n2x - 0.45 * ux) / a4, (n2y - 0.45 * uy) / a4, 0.7),
        ]
        best_lx, best_ly = px + n1x * offset_dist, py + n1y * offset_dist
        best_score = -float("inf")
        for dx, dy, bias in dirs:
            cx, cy = px + dx * offset_dist, py + dy * offset_dist
            clearance = min_dist_to_track(cx, cy)
            min_lbl = 999.0
            for prev in turn_labels:
                ld = math.hypot(cx - prev["lx"], cy - prev["ly"])
                if ld < min_lbl:
                    min_lbl = ld
            edge_margin = min(cx - 12.0, w - 12.0 - cx, cy - 12.0, h - 12.0 - cy)
            edge_pen = edge_margin * 4.0 if edge_margin < 0 else 0.0
            ov_pen = (17.0 - min_lbl) * 3.5 if min_lbl < 17.0 else 0.0
            score = clearance * 2.2 + min(min_lbl, 24.0) * 1.4 + bias - ov_pen + edge_pen
            if score > best_score:
                best_score = score
                best_lx, best_ly = cx, cy

        turn_labels.append({
            "key": f"map-turn-{idx}",
            "text": f"{c.get('number') or ''}{c.get('letter') or ''}",
            "px": px,
            "py": py,
            "lx": best_lx,
            "ly": best_ly,
        })

    # Relaxation pass
    for _ in range(6):
        for i in range(len(turn_labels)):
            for j in range(i + 1, len(turn_labels)):
                a, b = turn_labels[i], turn_labels[j]
                dx, dy = b["lx"] - a["lx"], b["ly"] - a["ly"]
                dist = math.hypot(dx, dy) or 0.1
                min_sep = 16.5
                if dist < min_sep:
                    push = ((min_sep - dist) / 2.0) * 0.85
                    ux, uy = dx / dist, dy / dist
                    a["lx"] -= ux * push
                    a["ly"] -= uy * push
                    b["lx"] += ux * push
                    b["ly"] += uy * push
        for lbl in turn_labels:
            if min_dist_to_track(lbl["lx"], lbl["ly"]) < 12.5:
                vx, vy = lbl["lx"] - lbl["px"], lbl["ly"] - lbl["py"]
                v_len = math.hypot(vx, vy) or 1.0
                lbl["lx"] = lbl["px"] + (vx / v_len) * 16.5
                lbl["ly"] = lbl["py"] + (vy / v_len) * 16.5
            lbl["lx"] = max(12.0, min(w - 12.0, lbl["lx"]))
            lbl["ly"] = max(12.0, min(h - 12.0, lbl["ly"]))

    for lbl in turn_labels:
        lbl["px"] = round(lbl["px"], 2)
        lbl["py"] = round(lbl["py"], 2)
        lbl["lx"] = round(lbl["lx"], 2)
        lbl["ly"] = round(lbl["ly"], 2)

    return {
        "w": int(w),
        "h": int(h),
        "full_path_d": full_path_d,
        "segments": segments,
        "turn_labels": turn_labels,
    }


def compute_qualifying_timing_tower(
    sectors_raw: List[Dict[str, Any]],
    quali_laps_raw: List[Dict[str, Any]],
    sort_dir: str = "asc",
) -> Dict[str, Any]:
    sectors_enriched = [enrich_driver_meta(r) for r in sectors_raw]
    sector_map: Dict[str, Dict[str, Any]] = {}
    s1_min = s2_min = s3_min = float("inf")
    for s in sectors_enriched:
        code = s["driver_code"]
        sector_map[code] = s
        if s.get("best_s1_ms") and float(s["best_s1_ms"]) > 0:
            s1_min = min(s1_min, float(s["best_s1_ms"]))
        if s.get("best_s2_ms") and float(s["best_s2_ms"]) > 0:
            s2_min = min(s2_min, float(s["best_s2_ms"]))
        if s.get("best_s3_ms") and float(s["best_s3_ms"]) > 0:
            s3_min = min(s3_min, float(s["best_s3_ms"]))

    sector_mins = {
        "s1": s1_min if math.isfinite(s1_min) else None,
        "s2": s2_min if math.isfinite(s2_min) else None,
        "s3": s3_min if math.isfinite(s3_min) else None,
    }

    # Aggregate qualifying laps per driver
    laps_by_code: Dict[str, Dict[str, Any]] = {}
    for raw in quali_laps_raw:
        r = enrich_driver_meta(raw)
        code = r["driver_code"]
        if not code:
            continue
        if code not in laps_by_code:
            laps_by_code[code] = {
                "driver_name": r["driver_name"],
                "team_name": r["team_name"],
                "best_ms": float("inf"),
                "total_laps": 0,
                "last_lap_no": 0,
                "last_compound": None,
                "laps": {},
            }
        entry = laps_by_code[code]
        lap_no = int(r.get("lap_number") or 0)
        if lap_no > entry["total_laps"]:
            entry["total_laps"] = lap_no
        if r.get("compound"):
            entry["laps"][lap_no] = r["compound"]
            if lap_no >= entry["last_lap_no"]:
                entry["last_lap_no"] = lap_no
                entry["last_compound"] = r["compound"]
        ms = r.get("lap_time_ms")
        if ms is None and r.get("lap_time_sec") is not None:
            ms = float(r["lap_time_sec"]) * 1000.0
        if ms is not None and float(ms) > 0 and not r.get("is_pit_out"):
            entry["best_ms"] = min(entry["best_ms"], float(ms))

    all_codes = list(dict.fromkeys(list(sector_map.keys()) + list(laps_by_code.keys())))
    global_best_ms = float("inf")
    raw_rows = []

    for code in all_codes:
        sec_row = sector_map.get(code) or {}
        lap_row = laps_by_code.get(code) or {}
        full_name = sec_row.get("driver_name") or lap_row.get("driver_name") or code
        team_name = sec_row.get("team_name") or lap_row.get("team_name") or ""
        _, last_name = split_driver_name(full_name, code)

        best_ms = None
        if sec_row.get("best_lap_ms") is not None and float(sec_row["best_lap_ms"]) > 0:
            best_ms = float(sec_row["best_lap_ms"])
        elif lap_row.get("best_ms") is not None and math.isfinite(lap_row["best_ms"]):
            best_ms = float(lap_row["best_ms"])

        if best_ms is not None and best_ms < global_best_ms:
            global_best_ms = best_ms

        tyre_age = None
        if lap_row.get("last_compound") and lap_row.get("total_laps", 0) > 0:
            count = 0
            for l_no in range(lap_row["total_laps"], 0, -1):
                c_val = lap_row["laps"].get(l_no)
                if not c_val or c_val == lap_row["last_compound"]:
                    count += 1
                else:
                    break
            tyre_age = count if count > 0 else None

        raw_rows.append({
            "driver_code": code,
            "driver_name": full_name,
            "last_name": last_name.upper(),
            "team_name": team_name,
            "team_color": get_team_color(team_name) if team_name else "#64748b",
            "best_ms": best_ms,
            "best_lap_str": sec_row.get("best_lap_str") or (format_ms_to_lap_str(best_ms) if best_ms is not None else "-"),
            "sec_row": sec_row,
            "compound": lap_row.get("last_compound"),
            "tyre_age": tyre_age,
            "total_laps": int(lap_row.get("total_laps") or 0),
        })

    valid_global_best = global_best_ms if math.isfinite(global_best_ms) else None

    def make_sec_bar(ms_val, min_ms, is_purple_flag):
        if ms_val is None:
            return None
        val = float(ms_val)
        is_p = bool(is_purple_flag) or (min_ms is not None and abs(val - min_ms) < 1.0)
        status = "is-purple" if is_p else ("is-green" if (min_ms is not None and (val - min_ms) <= 500.0) else "is-yellow")
        return {"status": status, "time_str": f"{val / 1000.0:.3f}s"}

    rows = []
    for r in raw_rows:
        sr = r["sec_row"]
        gap_sec = (
            (r["best_ms"] - valid_global_best) / 1000.0
            if (r["best_ms"] is not None and valid_global_best is not None)
            else None
        )
        comp_meta = get_compound_meta(r["compound"]) if r["compound"] else None
        rows.append({
            "driver_code": r["driver_code"],
            "driver_name": r["driver_name"],
            "last_name": r["last_name"],
            "team_name": r["team_name"],
            "team_color": r["team_color"],
            "best_ms": r["best_ms"],
            "best_lap_str": r["best_lap_str"],
            "is_global_best": bool(r["best_ms"] is not None and valid_global_best is not None and abs(r["best_ms"] - valid_global_best) < 1.0),
            "gap_str": f"+{gap_sec:.3f}" if (gap_sec is not None and gap_sec > 0.0005) else "",
            "s1": make_sec_bar(sr.get("best_s1_ms"), sector_mins["s1"], sr.get("is_purple_s1")),
            "s2": make_sec_bar(sr.get("best_s2_ms"), sector_mins["s2"], sr.get("is_purple_s2")),
            "s3": make_sec_bar(sr.get("best_s3_ms"), sector_mins["s3"], sr.get("is_purple_s3")),
            "compound": r["compound"],
            "compound_short": comp_meta["short"] if comp_meta else None,
            "compound_label": comp_meta["label"] if comp_meta else None,
            "compound_color": comp_meta["color"] if comp_meta else None,
            "tyre_age": r["tyre_age"],
            "total_laps": r["total_laps"],
        })

    is_asc = str(sort_dir or "asc").lower() != "desc"
    rows.sort(
        key=lambda x: (
            x["best_ms"] is None,
            x["best_ms"] if (x["best_ms"] is not None and is_asc) else (-(x["best_ms"] or 0) if x["best_ms"] is not None else 0),
        )
    )

    return {
        "rows": rows,
        "sector_map": sector_map,
        "sector_mins": sector_mins,
        "show_tyre_col": any(bool(r["compound"]) for r in rows),
        "show_laps_col": any(r["total_laps"] > 0 for r in rows),
    }


def compute_comparison_payload(
    raw_drivers: List[Dict[str, Any]],
    requested_codes: Optional[List[str]],
    corners: List[Dict[str, Any]],
    driver_options: List[Dict[str, Any]],
    sector_map: Dict[str, Dict[str, Any]],
    sector_mins: Dict[str, Optional[float]],
) -> Dict[str, Any]:
    enriched = [enrich_driver_meta(d) for d in raw_drivers]

    # Preserve requested order
    ordered: List[Dict[str, Any]] = []
    seen = set()
    if requested_codes:
        for code in requested_codes:
            c_up = code.strip().upper()
            match = next((d for d in enriched if d["driver_code"] == c_up), None)
            if match and match["driver_code"] not in seen:
                ordered.append(match)
                seen.add(match["driver_code"])
    for d in enriched:
        if d["driver_code"] not in seen:
            ordered.append(d)
            seen.add(d["driver_code"])

    if not ordered:
        return {
            "max_time_ms": 0.0,
            "max_dist": 0.0,
            "min_speed": 50,
            "max_speed": 340,
            "min_delta": -0.1,
            "max_delta": 0.2,
            "corners": corners,
            "corner_zones": [],
            "track_map": None,
            "drivers": [],
        }

    max_time_ms = 0.0
    max_dist = 0.0
    min_s = float("inf")
    max_s = 0.0

    for d in ordered:
        for p in (d.get("points") or []):
            t_val = float(p.get("t") or 0)
            d_val = float(p.get("d") or 0)
            if t_val > max_time_ms:
                max_time_ms = t_val
            if d_val > max_dist:
                max_dist = d_val
            if p.get("s") is not None:
                sv = float(p["s"])
                if sv < min_s:
                    min_s = sv
                if sv > max_s:
                    max_s = sv

    if not math.isfinite(min_s):
        min_s = 50.0
    if max_s <= 0:
        max_s = 340.0

    # Fastest driver = 0.000s delta reference
    ref_idx = 0
    best_lap = float("inf")
    for idx, d in enumerate(ordered):
        lt = d.get("lap_time_ms")
        if lt is not None and float(lt) < best_lap:
            best_lap = float(lt)
            ref_idx = idx

    ref_raw_pts = ordered[ref_idx].get("points") or []
    ref_start_t = float(ref_raw_pts[0].get("t") or 0) if ref_raw_pts else 0.0
    ref_pts = [(float(p.get("d") or 0), float(p.get("t") or 0) - ref_start_t) for p in ref_raw_pts]

    def interp_ref_time(target_d: float) -> float:
        if not ref_pts:
            return 0.0
        if target_d <= ref_pts[0][0]:
            return ref_pts[0][1]
        if target_d >= ref_pts[-1][0]:
            return ref_pts[-1][1]
        lo, hi = 0, len(ref_pts) - 1
        while lo < hi:
            mid = (lo + hi) >> 1
            if ref_pts[mid][0] < target_d:
                lo = mid + 1
            else:
                hi = mid
        if lo == 0:
            return ref_pts[0][1]
        d0, t0 = ref_pts[lo - 1]
        d1, t1 = ref_pts[lo]
        span = d1 - d0
        if span <= 1e-6:
            return t1
        return t0 + ((target_d - d0) / span) * (t1 - t0)

    driver_colors = resolve_comparison_colors(ordered)
    # Track map needs original X/Y before stripping X/Y from points sent to FE
    track_map = build_track_map_geometry(ordered, driver_colors, corners)
    primary_pts = ordered[0].get("points") or []
    corner_zones = build_corner_zones(corners, primary_pts, max_dist)

    pos_lookup = {opt["driver_code"]: idx + 1 for idx, opt in enumerate(driver_options)}

    min_d = 0.0
    max_d = 0.0
    drivers_out = []

    for idx, drv in enumerate(ordered):
        raw_pts = drv.get("points") or []
        start_t = float(raw_pts[0].get("t") or 0) if raw_pts else 0.0
        is_ref = idx == ref_idx

        lean_pts = []
        for p in raw_pts:
            dist_val = float(p.get("d") or 0)
            t_val = float(p.get("t") or 0)
            delta = 0.0 if is_ref else ((t_val - start_t) - interp_ref_time(dist_val)) / 1000.0
            if delta < min_d:
                min_d = delta
            if delta > max_d:
                max_d = delta
            lean_pts.append({
                "d": round(dist_val, 1),
                "t": round(t_val, 1),
                "s": round(float(p.get("s") or 0), 1),
                "th": round(float(p.get("th") or 0), 1),
                "b": bool(p.get("b")),
                "delta": round(delta, 4),
            })

        breakdown = compute_lap_breakdown(raw_pts)
        # Reference driver for gap text matches FE logic: slot 0 vs slot 1, slot 1 vs slot 0, slot 2+ vs slot 0
        if idx == 0 and len(ordered) > 1:
            gap_ref = ordered[1]
        else:
            gap_ref = ordered[0] if idx > 0 else None

        drv_ms = drv.get("lap_time_ms")
        ref_ms = gap_ref.get("lap_time_ms") if gap_ref else None
        if drv_ms is not None and ref_ms is not None:
            gap_ms = float(drv_ms) - float(ref_ms)
            gap_str = f"{'' if gap_ms <= 0 else '+'}{gap_ms / 1000.0:.3f}s"
        else:
            gap_ms = None
            gap_str = "-"

        first_name, last_name = split_driver_name(drv["driver_name"], drv["driver_code"])
        s_row = sector_map.get(drv["driver_code"])
        sector_strip = None
        if s_row:
            s_list = [
                ("S1", s_row.get("best_s1_ms"), bool(s_row.get("is_purple_s1")), sector_mins.get("s1")),
                ("S2", s_row.get("best_s2_ms"), bool(s_row.get("is_purple_s2")), sector_mins.get("s2")),
                ("S3", s_row.get("best_s3_ms"), bool(s_row.get("is_purple_s3")), sector_mins.get("s3")),
            ]
            if any(x[1] and float(x[1]) > 0 for x in s_list):
                sum_s = sum(float(x[1]) for x in s_list if x[1] and float(x[1]) > 0)
                total_ms = float(drv_ms) if (drv_ms and float(drv_ms) > 0) else (max_time_ms if max_time_ms > 0 else sum_s)
                cum = 0.0
                sector_strip = []
                for lbl, ms_val, is_p, min_ms in s_list:
                    ms_num = float(ms_val) if (ms_val and float(ms_val) > 0) else 0.0
                    share = (ms_num / sum_s) if (sum_s > 0 and ms_num > 0) else (1.0 / 3.0)
                    dur = share * total_ms
                    start_ms = cum
                    end_ms = cum + dur
                    cum = end_ms
                    tone = "is-yellow"
                    if is_p or (min_ms is not None and abs(ms_num - min_ms) < 1.0):
                        tone = "is-purple"
                    elif min_ms is not None and ms_num > 0 and ms_num <= min_ms * 1.012:
                        tone = "is-green"
                    sector_strip.append({
                        "label": lbl,
                        "ms": ms_num if ms_num > 0 else None,
                        "formatted": format_ms_to_lap_str(ms_num) if ms_num > 0 else "--.---",
                        "start_ms": round(start_ms, 1),
                        "end_ms": round(end_ms, 1),
                        "tone": tone,
                    })

        drivers_out.append({
            "driver_code": drv["driver_code"],
            "driver_name": drv["driver_name"],
            "first_name": first_name,
            "last_name": last_name,
            "team_name": drv["team_name"],
            "pos_idx": pos_lookup.get(drv["driver_code"], idx + 1),
            "lap_time_ms": float(drv_ms) if drv_ms is not None else None,
            "lap_time_str": drv.get("lap_time_str") or (format_ms_to_lap_str(drv_ms) if drv_ms is not None else "-"),
            "gap_ms": round(gap_ms, 2) if gap_ms is not None else None,
            "gap_str": gap_str,
            "color": driver_colors[idx],
            "breakdown": breakdown,
            "sectors": sector_strip,
            "points": lean_pts,
        })

    if max_d - min_d < 0.05:
        min_d, max_d = -0.1, 0.2
    else:
        pad = max(0.03, (max_d - min_d) * 0.1)
        min_d = (min_d - pad) if min_d < 0 else min(0.0, min_d)
        max_d = max_d + pad

    return {
        "max_time_ms": round(max_time_ms, 1),
        "max_dist": round(max_dist, 1),
        "min_speed": int(round(min_s)),
        "max_speed": int(round(max_s)),
        "min_delta": round(min_d, 2),
        "max_delta": round(max_d, 2),
        "corners": corners,
        "corner_zones": corner_zones,
        "track_map": track_map,
        "drivers": drivers_out,
    }


def compute_tyre_strategy(
    race_stints: List[Dict[str, Any]],
    sprint_stints: List[Dict[str, Any]],
    requested_session: str,
    driver_options: List[Dict[str, Any]],
) -> Dict[str, Any]:
    available_sessions = []
    if race_stints:
        available_sessions.append({"value": "R", "label": "Race"})
    if sprint_stints:
        available_sessions.append({"value": "S", "label": "Sprint"})

    req = str(requested_session or "R").upper()
    valid_codes = [s["value"] for s in available_sessions]
    active_session = req if req in valid_codes else (valid_codes[0] if valid_codes else "R")
    raw_list = sprint_stints if active_session == "S" else race_stints

    quali_order = {d["driver_code"]: idx + 1 for idx, d in enumerate(driver_options)}
    by_driver: Dict[str, Dict[str, Any]] = {}
    max_lap = 1

    for raw in raw_list:
        s = enrich_driver_meta(raw)
        end_l = int(s.get("lap_end") or 0)
        if end_l > max_lap:
            max_lap = end_l
        code = s["driver_code"]
        if code not in by_driver:
            pos_ord = int(s["position_order"]) if s.get("position_order") is not None else None
            grid_pos = int(s["grid_position"]) if s.get("grid_position") is not None else quali_order.get(code)
            by_driver[code] = {
                "driver_code": code,
                "driver_name": s["driver_name"],
                "team_name": s["team_name"],
                "position_order": pos_ord,
                "grid_position": grid_pos,
                "max_lap": 0,
                "stints": [],
            }
        if end_l > by_driver[code]["max_lap"]:
            by_driver[code]["max_lap"] = end_l
        by_driver[code]["stints"].append(s)

    total_pit_stops = 0
    drivers = list(by_driver.values())
    drivers.sort(
        key=lambda a: (
            a["position_order"] is None,
            a["position_order"] if a["position_order"] is not None else 999,
            -a["max_lap"],
            a["grid_position"] if a["grid_position"] is not None else 99,
        )
    )

    safe_max = max(1, max_lap)
    step = 5 if safe_max <= 25 else 10
    axis_ticks = list(range(0, safe_max + 1, step))
    grid_lines = list(axis_ticks)
    if axis_ticks and axis_ticks[-1] != safe_max and (safe_max - axis_ticks[-1]) >= 4:
        axis_ticks.append(safe_max)

    drivers_out = []
    for row_idx, drv in enumerate(drivers):
        drv["stints"].sort(key=lambda x: int(x.get("stint_number") or 0))
        total_pit_stops += max(0, len(drv["stints"]) - 1)
        is_retired_early = drv["max_lap"] > 0 and drv["max_lap"] < safe_max - 2

        stints_out = []
        for s_idx, st in enumerate(drv["stints"]):
            start_l = max(1, int(st.get("lap_start") or 1))
            end_l = max(start_l, int(st.get("lap_end") or start_l))
            laps_cnt = max(1, end_l - start_l + 1)
            meta = get_compound_meta(st.get("compound"))
            stints_out.append({
                "stint_number": int(st.get("stint_number") or (s_idx + 1)),
                "compound": st.get("compound"),
                "compound_label": meta["label"],
                "compound_short": meta["short"],
                "compound_color": meta["color"],
                "compound_icon": meta["icon"],
                "lap_start": start_l,
                "lap_end": end_l,
                "laps": laps_cnt,
                "fresh_tyre": st.get("fresh_tyre"),
                "left_pct": round(((start_l - 1) / safe_max) * 100.0, 4),
                "width_pct": round((laps_cnt / safe_max) * 100.0, 4),
                "show_stop_badge": bool(s_idx == len(drv["stints"]) - 1 and is_retired_early),
            })

        drivers_out.append({
            "driver_code": drv["driver_code"],
            "driver_name": drv["driver_name"],
            "team_name": drv["team_name"],
            "finish_pos": drv["position_order"] if drv["position_order"] is not None else (row_idx + 1),
            "stints": stints_out,
        })

    return {
        "active_session": active_session,
        "available_sessions": available_sessions,
        "max_lap": max_lap,
        "total_pit_stops": total_pit_stops,
        "axis_ticks": [{"lap": l, "left_pct": round((l / safe_max) * 100.0, 4)} for l in axis_ticks],
        "grid_lines": [{"lap": l, "left_pct": round((l / safe_max) * 100.0, 4)} for l in grid_lines],
        "compounds_legend": list(COMPOUND_META.values()),
        "drivers": drivers_out,
    }


def compute_laptime_records(
    race_laps_raw: List[Dict[str, Any]],
    race_stints_raw: List[Dict[str, Any]],
    api_sessions: List[str],
    requested_session: str,
) -> Dict[str, Any]:
    available_codes = api_sessions if api_sessions else (["R"] if race_laps_raw else [])
    available_sessions = [
        {"value": code, "label": LAP_SESSION_LABELS.get(code, code)}
        for code in available_codes
    ]
    req = str(requested_session or "R").upper()
    active_session = req if req in available_codes else (available_codes[0] if available_codes else "R")

    pit_out_lookup = set()
    finish_order_map: Dict[str, int] = {}
    for st in race_stints_raw:
        code = str(st.get("driver_code") or "").strip().upper()
        if int(st.get("stint_number") or 1) > 1 and st.get("lap_start") is not None:
            pit_out_lookup.add((code, int(st["lap_start"])))
        if code and st.get("position_order") is not None and code not in finish_order_map:
            finish_order_map[code] = int(st["position_order"])

    by_driver: Dict[str, Dict[str, Any]] = {}
    max_lap = 0
    global_best_sec = float("inf")

    for raw in race_laps_raw:
        r = enrich_driver_meta(raw)
        code = r["driver_code"]
        if not code:
            continue
        lap_no = int(r.get("lap_number") or 0)
        if lap_no <= 0:
            continue
        if lap_no > max_lap:
            max_lap = lap_no
        if code not in by_driver:
            _, last_name = split_driver_name(r["driver_name"], code)
            by_driver[code] = {
                "driver_code": code,
                "driver_name": r["driver_name"],
                "last_name": last_name.upper(),
                "team_name": r["team_name"],
                "team_color": get_team_color(r["team_name"]) if r["team_name"] else "#64748b",
                "position_order": int(r["position_order"]) if r.get("position_order") is not None else finish_order_map.get(code, 99),
                "best_sec": float("inf"),
                "laps": {},
            }

        sec = None
        if r.get("lap_time_sec") is not None:
            sec = float(r["lap_time_sec"])
        elif r.get("lap_time_ms") is not None:
            sec = round(float(r["lap_time_ms"]) / 1000.0, 3)

        time_str = r.get("lap_time_str")
        if not time_str:
            if r.get("lap_time_ms") is not None:
                time_str = format_ms_to_lap_str(float(r["lap_time_ms"]))
            elif sec is not None:
                time_str = format_ms_to_lap_str(sec * 1000.0)

        is_po = bool(r.get("is_pit_out")) or ((code, lap_no) in pit_out_lookup)
        by_driver[code]["laps"][str(lap_no)] = {
            "sec": sec,
            "str": time_str or "-",
            "is_po": is_po,
            "compound": r.get("compound"),
        }
        if sec is not None and sec > 0 and not is_po:
            if sec < by_driver[code]["best_sec"]:
                by_driver[code]["best_sec"] = sec
            if sec < global_best_sec:
                global_best_sec = sec

    valid_global = global_best_sec if math.isfinite(global_best_sec) else None
    drivers = sorted(by_driver.values(), key=lambda x: x["position_order"])

    # Assign status pill ("is-purple", "is-green", "is-yellow") per cell
    drivers_out = []
    for d in drivers:
        best_s = d["best_sec"] if math.isfinite(d["best_sec"]) else None
        laps_out = {}
        for lap_key, cell in d["laps"].items():
            sec = cell["sec"]
            is_po = cell["is_po"]
            if sec is None:
                status = "empty"
            elif (not is_po) and valid_global is not None and abs(sec - valid_global) < 0.0005:
                status = "is-purple"
            elif (not is_po) and best_s is not None and abs(sec - best_s) < 0.0005:
                status = "is-green"
            else:
                status = "is-yellow"
            laps_out[lap_key] = {
                "sec": sec,
                "time_str": cell["str"],
                "is_po": is_po,
                "status": status,
                "compound": cell["compound"],
            }

        drivers_out.append({
            "driver_code": d["driver_code"],
            "driver_name": d["driver_name"],
            "last_name": d["last_name"],
            "team_name": d["team_name"],
            "team_color": d["team_color"],
            "position_order": d["position_order"],
            "best_sec": best_s,
            "laps": laps_out,
        })

    session_label = next(
        (s["label"] for s in available_sessions if s["value"] == active_session),
        LAP_SESSION_LABELS.get(active_session, "Race"),
    )

    return {
        "active_session": active_session,
        "session_label": session_label,
        "available_sessions": available_sessions,
        "max_lap": max_lap,
        "global_best_sec": valid_global,
        "drivers": drivers_out,
    }


def compute_lap_chart_board(
    raw_laps: List[Dict[str, Any]],
    race_results: List[Dict[str, Any]],
    season: int,
    grand_prix_name: Optional[str],
    round_no: int,
) -> Dict[str, Any]:
    if not raw_laps:
        return {
            "grand_prix_name": grand_prix_name or f"Round {round_no}",
            "round": round_no,
            "max_lap": 0,
            "row_count": 20,
            "driver_count": 0,
            "drivers": [],
            "left_order": [],
            "right_order": [],
        }

    team_lookup: Dict[str, str] = {}
    rank_lookup: Dict[str, int] = {}
    for idx, r in enumerate(race_results):
        t_name = r.get("team_name") or ""
        rank = int(r.get("position_order") or (idx + 1))
        if r.get("driver_code"):
            team_lookup[r["driver_code"]] = t_name
            rank_lookup[r["driver_code"]] = rank
        if r.get("driver_name"):
            team_lookup[r["driver_name"]] = t_name
            rank_lookup[r["driver_name"]] = rank

    driver_map: Dict[str, Dict[str, Any]] = {}
    max_lap = 0
    max_pos = 20

    for row in raw_laps:
        name = row.get("driver_name") or "Unknown"
        if name not in driver_map:
            code = get_driver_code(name, row.get("driver_code"))
            team = team_lookup.get(row.get("driver_code") or "") or team_lookup.get(name) or ""
            color = get_driver_color(code, team, season)
            _, last_name = split_driver_name(name, name)
            driver_map[name] = {
                "name": name,
                "code": code,
                "last_name": last_name.upper(),
                "team": team,
                "color": color,
                "positions": {},
            }
        lap = int(row.get("lap") or 0)
        pos = int(row.get("track_position") or 0)
        if lap > 0 and pos > 0:
            driver_map[name]["positions"][lap] = pos
            if lap > max_lap:
                max_lap = lap
            if pos > max_pos:
                max_pos = pos

    enriched = []
    for name, d in driver_map.items():
        lap_nums = sorted(d["positions"].keys())
        first_lap = lap_nums[0] if lap_nums else 1
        last_lap = lap_nums[-1] if lap_nums else 1
        start_pos = d["positions"].get(first_lap, 99)
        end_pos = d["positions"].get(last_lap, 99)
        final_rank = rank_lookup.get(name) or rank_lookup.get(d["code"]) or end_pos
        is_dnf = last_lap < max_lap
        enriched.append({
            "name": name,
            "code": d["code"],
            "last_name": d["last_name"],
            "team": d["team"],
            "color": d["color"],
            "lap_nums": lap_nums,
            "positions": {str(k): v for k, v in d["positions"].items()},
            "first_lap": first_lap,
            "last_lap": last_lap,
            "start_pos": start_pos,
            "end_pos": end_pos,
            "final_rank": final_rank,
            "is_dnf": is_dnf,
        })

    left_ordered = sorted(enriched, key=lambda x: (x["start_pos"], x["final_rank"]))
    right_ordered = sorted(enriched, key=lambda x: (int(x["is_dnf"]), -x["last_lap"], x["end_pos"], x["final_rank"]))
    for idx, item in enumerate(right_ordered):
        item["finish_ordinal"] = "" if item["is_dnf"] else format_ordinal(idx + 1)

    return {
        "grand_prix_name": grand_prix_name or f"Round {round_no}",
        "round": round_no,
        "max_lap": max_lap,
        "row_count": max(len(enriched), max_pos),
        "driver_count": len(enriched),
        "drivers": enriched,
        "left_order": [d["name"] for d in left_ordered],
        "right_order": [d["name"] for d in right_ordered],
    }
