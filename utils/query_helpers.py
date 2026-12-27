"""
Reusable Query Helpers: Whitelisted Sorting, Pagination Metadata & Formatting
"""

import math
from typing import Dict, Generic, List, Optional, Tuple, TypeVar
from pydantic import BaseModel

T = TypeVar("T")


class PaginatedData(BaseModel, Generic[T]):
    items: List[T]
    page: int
    limit: int
    total_items: int
    total_pages: int


def resolve_order_by(
    sort_by: Optional[str],
    sort_dir: Optional[str],
    allowed_map: Dict[str, str],
    default_key: str,
    default_dir: str = "ASC",
) -> Tuple[str, str]:
    """
    Safely maps a client-provided `sort_by` key to a whitelisted SQL expression.
    Prevents SQL injection while enabling full server-side sorting.
    """
    key = (sort_by or default_key).strip()
    sql_expr = allowed_map.get(key) or allowed_map[default_key]
    direction = (sort_dir or default_dir).strip().upper()
    if direction not in ("ASC", "DESC"):
        direction = default_dir.upper() if default_dir.upper() in ("ASC", "DESC") else "ASC"
    return sql_expr, direction


def build_pagination(page: int, limit: int, total_items: int) -> Dict[str, int]:
    safe_limit = max(1, min(limit, 100))
    total_pages = max(1, math.ceil(total_items / safe_limit)) if total_items > 0 else 1
    safe_page = max(1, min(page, total_pages))
    return {
        "page": safe_page,
        "limit": safe_limit,
        "total_items": total_items,
        "total_pages": total_pages,
        "offset": (safe_page - 1) * safe_limit,
    }


def split_driver_name(full_name: Optional[str], fallback: str = "-") -> Tuple[str, str]:
    raw = str(full_name or fallback or "").strip()
    parts = [p for p in raw.split() if p]
    if len(parts) <= 1:
        return "", (parts[0] if parts else fallback)
    return " ".join(parts[:-1]), parts[-1]


def format_ordinal(n: Optional[int]) -> str:
    if n is None:
        return "-"
    try:
        num = int(n)
    except (TypeError, ValueError):
        return "-"
    if num <= 0:
        return "-"
    v = num % 100
    if 11 <= v <= 13:
        suffix = "th"
    elif num % 10 == 1:
        suffix = "st"
    elif num % 10 == 2:
        suffix = "nd"
    elif num % 10 == 3:
        suffix = "rd"
    else:
        suffix = "th"
    return f"{num}{suffix}"


def format_driver_number(val) -> Optional[str]:
    if val is None:
        return None
    s = str(val).strip()
    if not s or s == "\\N" or s.lower() == "null":
        return None
    try:
        num = float(s)
        if num > 0:
            return str(int(num))
    except (TypeError, ValueError):
        pass
    return s


def format_ms_to_lap_str(ms: Optional[float]) -> str:
    if ms is None:
        return "-"
    try:
        val = float(ms)
    except (TypeError, ValueError):
        return "-"
    if val < 0:
        return "-"
    rounded = int(round(val))
    mins = rounded // 60000
    rem = rounded % 60000
    secs = rem // 1000
    millis = rem % 1000
    if mins > 0:
        return f"{mins}:{secs:02d}.{millis:03d}"
    return f"{secs}.{millis:03d}"


COUNTRY_THREE_LETTER_CODES: Dict[str, str] = {
    "British": "GBR",
    "United Kingdom": "GBR",
    "UK": "GBR",
    "Dutch": "NED",
    "Netherlands": "NED",
    "Monegasque": "MON",
    "Monaco": "MON",
    "Spanish": "ESP",
    "Spain": "ESP",
    "Australian": "AUS",
    "Australia": "AUS",
    "Mexican": "MEX",
    "Mexico": "MEX",
    "German": "GER",
    "Germany": "GER",
    "French": "FRA",
    "France": "FRA",
    "Japanese": "JPN",
    "Japan": "JPN",
    "Canadian": "CAN",
    "Canada": "CAN",
    "Thai": "THA",
    "Thailand": "THA",
    "Chinese": "CHN",
    "China": "CHN",
    "Danish": "DEN",
    "Denmark": "DEN",
    "Finnish": "FIN",
    "Finland": "FIN",
    "Italian": "ITA",
    "Italy": "ITA",
    "American": "USA",
    "USA": "USA",
    "United States": "USA",
    "Brazilian": "BRA",
    "Brazil": "BRA",
    "Argentine": "ARG",
    "Argentina": "ARG",
    "New Zealander": "NZL",
    "New Zealand": "NZL",
    "Austrian": "AUT",
    "Austria": "AUT",
    "Swiss": "SUI",
    "Switzerland": "SUI",
    "Belgian": "BEL",
    "Belgium": "BEL",
    "Polish": "POL",
    "Poland": "POL",
    "Russian": "RUS",
    "Swedish": "SWE",
    "Sweden": "SWE",
    "South African": "RSA",
    "Colombian": "COL",
    "Venezuelan": "VEN",
    "Indonesian": "INA",
    "Indian": "IND",
    "Irish": "IRL",
    "Portuguese": "POR",
    "Hungarian": "HUN",
    "Czech": "CZE",
    "Malaysian": "MAS",
    "Chilean": "CHI",
    "Uruguayan": "URU",
    "Rhodesian": "RHO",
    "East German": "GDR",
    "Liechtensteiner": "LIE",
}


def get_nationality_code(nationality: Optional[str]) -> str:
    if not nationality:
        return "---"
    clean = str(nationality).strip()
    if clean in COUNTRY_THREE_LETTER_CODES:
        return COUNTRY_THREE_LETTER_CODES[clean]
    for k, v in COUNTRY_THREE_LETTER_CODES.items():
        if k.lower() == clean.lower():
            return v
    return clean[:3].upper()
