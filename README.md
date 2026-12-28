# 🏎️ Formula 1 Analytics REST API (`f1-api`)

A high-performance RESTful API built with **FastAPI** and **PostgreSQL**, providing Formula 1 historical archives (1950 – present), season standings, race weekend telemetry, FastF1 car telemetry analysis, and strategic insights.

Supports **two API versions**:
- **`/api/v2` (Recommended):** Component-scoped endpoints with minimal payloads (zero over-fetching), server-side `search`, `sort_by`/`sort_dir`, `page`/`limit` pagination, and backend-computed telemetry math (`% Full Throttle / Heavy Braking / Cornering`, `delta`, corner speed zones, track map SVG geometry, laptime matrix, and tyre stint timelines).
- **`/api/v1` (Legacy — Backward Compatible):** Original endpoints preserved for existing integrations.

---

## 🌐 Live Demo (Production)

Try the deployed API and Web App directly without local setup:

- **Live Web App:** [https://f1-view-nine.vercel.app/dashboard](https://f1-view-nine.vercel.app/dashboard)
- **Swagger UI (Try API Demo):** [https://f1-api-neon.vercel.app/docs](https://f1-api-neon.vercel.app/docs)
- **ReDoc API Docs:** [https://f1-api-neon.vercel.app/redoc](https://f1-api-neon.vercel.app/redoc)
- **Production Base URL (v2):** `https://f1-api-neon.vercel.app/api/v2`
- **Production Base URL (v1):** `https://f1-api-neon.vercel.app/api/v1`

---

## 📌 Ecosystem

| Component | Repository / Link | Description |
| --- | --- | --- |
| **Live Web App** | [Tifosi F1 Dashboard](https://f1-view-nine.vercel.app/dashboard) | React 19 + Vite + TanStack Query + Zustand frontend |
| **Backend API (This Repo)** | `f1-api` | FastAPI CSR (v1 + v2) + Native Rust Pydantic JSON + TTL Cache + Edge `Cache-Control` |
| **ETL Pipeline** | [f1-race-data](https://github.com/Cobalttt2311/f1-race-data) | Automated Kaggle + FastF1 ingestion into PostgreSQL |

---

## 🏗️ Architecture

```text
f1-api/
├── controllers/
│   ├── *.py                     # v1 Legacy routers (/api/v1)
│   └── v2/                      # v2 Optimized routers (/api/v2)
│       ├── dashboard_controller.py
│       ├── calendar_controller.py
│       ├── weekend_hub_controller.py
│       ├── standings_controller.py
│       ├── directory_controller.py
│       ├── race_analytics_controller.py
│       └── season_insights_controller.py
├── services/
│   ├── interfaces/              # v1 Service ABC interfaces
│   ├── *.py                     # v1 Services
│   └── v2/
│       ├── interfaces/          # v2 Service ABC interfaces (I*ServiceV2)
│       ├── race_analytics_compute.py
│       └── *_service.py         # v2 Services implementing I*ServiceV2
├── repositories/
│   ├── interfaces/              # v1 Repository ABC interfaces
│   ├── *.py                     # v1 Repositories
│   └── v2/
│       ├── interfaces/          # v2 Repository ABC interfaces (I*RepositoryV2)
│       └── *_repository.py      # v2 Repositories implementing I*RepositoryV2
├── models/
│   ├── *.py                     # v1 Pydantic DTOs
│   └── v2/                      # v2 Lean Pydantic schemas
├── core/
│   ├── config.py                # Settings (API_V1_PREFIX, API_V2_PREFIX, DB env)
│   ├── database.py              # Thread-safe psycopg2 connection pool
│   └── cache.py                 # TTLCache (historical vs active season) & table_exists cache
├── utils/
│   ├── query_helpers.py         # Whitelisted sorting, PaginatedData, formatting helpers
│   ├── messages/
│   └── responses/
├── api-doc/                     # OpenCollection (Bruno) documentation (v1 + v2)
├── Formula_1_API.postman_collection.json
├── main.py                      # FastAPI entrypoint (Rust Pydantic JSON + GZip + Cache-Control)
└── requirements.txt
```

### Performance Highlights
- **FastAPI Native Pydantic v2 Rust JSON Serialization**: Direct Rust-level JSON encoding via `response_model` for fast telemetry traces and lap matrices without Python dict overhead.
- **Smart `Cache-Control` Headers**: Historical seasons (`year < current_year`) receive long CDN/browser cache lifetimes (`max-age=3600, s-maxage=86400, stale-while-revalidate=86400`); active season data uses short revalidation (`max-age=60, s-maxage=300, stale-while-revalidate=600`).
- **In-Memory `TTLCache`**: Warm process caching for heavy telemetry & standings computations plus one-time `table_exists` caching.
- **32 Composite PostgreSQL Indexes**: Dedicated indexes across `races`, `results`, `driver_standings`, `constructor_standings`, `qualifying`, `lap_times`, `pit_stops`, `drivers`, `constructors`, `circuits`, `f1_hall_of_fame`, and all `fastf1_*` tables.

---

## ⚙️ Setup & Running Locally

```powershell
cd f1-api
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Configure PostgreSQL credentials in `.env`:
```env
DB_USER=postgres
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=formula_one
```

Run the FastAPI server:
```powershell
uvicorn main:app --reload --port 8000
```

- **Swagger UI:** `http://127.0.0.1:8000/docs`
- **ReDoc:** `http://127.0.0.1:8000/redoc`

---

## 📡 API v2 Endpoints (`/api/v2`)

### 1. Dashboard (`/api/v2/dashboard`)
| Method | Endpoint | Query Params | Description |
| --- | --- | --- | --- |
| `GET` | `/api/v2/dashboard/spotlight` | `year` | Active/next Grand Prix spotlight + UTC countdown timestamp |
| `GET` | `/api/v2/dashboard/schedule` | `year` | Lean season schedule (`round`, `GP`, `circuit`, `date`, `status` only) |
| `GET` | `/api/v2/dashboard/top-drivers` | `year`, `limit=5` | Top N drivers for Dashboard cards & Top 5 table |
| `GET` | `/api/v2/dashboard/top-constructor` | `year` | Current P1 Constructor card |

### 2. Calendar, Practices & Sprints (`/api/v2/calendar`, `/api/v2/practices`, `/api/v2/sprints`)
| Method | Endpoint | Query Params | Description |
| --- | --- | --- | --- |
| `GET` | `/api/v2/calendar/rounds` | `year` | Left-rail GP list + precomputed next session countdown target |
| `GET` | `/api/v2/calendar/round-detail` | `year`, `round_no`, `tz=WIB\|UTC` | Selected round sessions formatted in requested timezone + track info |
| `GET` | `/api/v2/practices/view` | `year`, `round_no`, `tz=WIB\|UTC` | Round picker options + formatted FP1/FP2/FP3 timetable |
| `GET` | `/api/v2/sprints/view` | `year`, `tz=WIB\|UTC` | Season sprint weekends pre-formatted in requested timezone |

### 3. Weekend Hub (`/api/v2/weekend-hub`)
| Method | Endpoint | Query Params | Description |
| --- | --- | --- | --- |
| `GET` | `/api/v2/weekend-hub/header` | `year`, `round_no` | Lean hero banner, round options, and available session tabs (2026+ FP rule) |
| `GET` | `/api/v2/weekend-hub/race-results` | `year`, `round_no`, `sort_by`, `sort_dir` | Server-sorted Race classification |
| `GET` | `/api/v2/weekend-hub/starting-grid` | `year`, `round_no`, `sort_by`, `sort_dir` | Server-sorted Official Starting Grid (`round_no` directly) |
| `GET` | `/api/v2/weekend-hub/qualifying` | `year`, `round_no`, `sort_by`, `sort_dir` | Server-sorted Qualifying Q1/Q2/Q3 |
| `GET` | `/api/v2/weekend-hub/sprint-qualifying` | `year`, `round_no`, `sort_by`, `sort_dir` | Server-ranked Sprint Qualifying SQ1/SQ2/SQ3 |
| `GET` | `/api/v2/weekend-hub/sprint-results` | `year`, `round_no`, `sort_by`, `sort_dir` | Server-sorted Sprint Race classification |
| `GET` | `/api/v2/weekend-hub/pit-stops` | `year`, `round_no`, `sort_by`, `sort_dir` | Server-sorted Pit Stop telemetry |
| `GET` | `/api/v2/weekend-hub/practice` | `year`, `round_no`, `session=FP1\|FP2\|FP3`, `sort_by`, `sort_dir` | Single-session Practice leaderboard with server-computed leader gap |

### 4. Standings (`/api/v2/standings`)
| Method | Endpoint | Query Params | Description |
| --- | --- | --- | --- |
| `GET` | `/api/v2/standings/drivers` | `year`, `sort_by`, `sort_dir` | Podium top 3 + server-sorted Drivers Championship table |
| `GET` | `/api/v2/standings/constructors` | `year`, `sort_by`, `sort_dir` | Podium top 3 + server-sorted Constructors Championship table |

### 5. Drivers, Constructors & Circuits (`/api/v2/drivers`, `/api/v2/constructors`, `/api/v2/circuits`)
| Method | Endpoint | Query Params | Description |
| --- | --- | --- | --- |
| `GET` | `/api/v2/drivers/season` | `year`, `search` | Season driver cards with `driver_id` & `permanent_number` joined in SQL |
| `GET` | `/api/v2/drivers/directory` | `search`, `sort_by`, `sort_dir`, `page`, `limit` | Paginated, server-searched & server-sorted all-time Drivers archive |
| `GET` | `/api/v2/drivers/profile` | `driver_id`, `year` *(optional)* | Driver career profile details |
| `GET` | `/api/v2/constructors/season` | `year`, `search` | Season constructor cards with embedded driver lineup chips |
| `GET` | `/api/v2/constructors/directory` | `search`, `sort_by`, `sort_dir`, `page`, `limit` | Paginated, server-searched & server-sorted all-time Constructors archive |
| `GET` | `/api/v2/circuits/directory` | `search`, `page`, `limit` | Fast paginated Circuits card grid (no historical `results` scan) |
| `GET` | `/api/v2/circuits/detail` | `circuit_id` | On-demand circuit specs, lap record, and past Grand Prix winners |

### 6. Race Analytics (`/api/v2/race-analytics`)
| Method | Endpoint | Query Params | Description |
| --- | --- | --- | --- |
| `GET` | `/api/v2/race-analytics/rounds` | `year` | Unified round options (FastF1 rounds + calendar fallback) |
| `GET` | `/api/v2/race-analytics/qualifying-meta` | `year`, `round_no`, `sort_dir` | Weather, driver options, and server-computed Qualifying Timing Tower |
| `GET` | `/api/v2/race-analytics/qualifying-comparison` | `year`, `round_no`, `drivers` | Server-computed `% Full Throttle / Heavy Braking / Cornering`, delta traces, corner speed zones, and track map SVG geometry |
| `GET` | `/api/v2/race-analytics/tyre-strategy` | `year`, `round_no`, `session` | Pre-grouped stint timeline, bar percentages, axis ticks, and total pit stops |
| `GET` | `/api/v2/race-analytics/laptime-records` | `year`, `round_no`, `session` | Pre-computed laptime progression & lap-by-lap matrix with purple/green/yellow pills |
| `GET` | `/api/v2/race-analytics/lap-chart` | `year`, `round_no` | Pre-joined, server-ranked Lap Chart broadcast bump chart payload |

### 7. Season Insights, Hall of Fame & System (`/api/v2/season-insights`, `/api/v2/hall-of-fame`, `/api/v2/seasons`, `/api/v2/system`)
| Method | Endpoint | Query Params | Description |
| --- | --- | --- | --- |
| `GET` | `/api/v2/season-insights/teammate-h2h` | `year` | Pre-paired teammate qualifying H2H cards with split percentages |
| `GET` | `/api/v2/season-insights/driver-form` | `year` | Rolling form rows bundled with standings metadata |
| `GET` | `/api/v2/season-insights/points-progression` | `year` | Cumulative points progression rows bundled with standings metadata |
| `GET` | `/api/v2/season-insights/table/{metric}` | `year`, `sort_by`, `sort_dir` | Server-sorted seasonal insights table (`pit-stops-eff`, `biggest-movers`) |
| `GET` | `/api/v2/hall-of-fame/cards` | — | Lean Hall of Fame cards (`slug`, `driver_name`, `image_path` only) |
| `GET` | `/api/v2/hall-of-fame/{slug}` | — | On-demand champion biography & nationality |
| `GET` | `/api/v2/hall-of-fame/records/{metric}` | `year`, `sort_by`, `sort_dir` | Server-sorted historical records table (`all-time-winners`, `circuit-masters`, `youngest-winners`, `fastest-speeds`, `pole-to-win`, `most-laps-led`, `deep-grid-wins`, `dnf-circuits`, `constructor-one-twos`) |
| `GET` | `/api/v2/seasons` | — | Compact list of season years |
| `GET` | `/api/v2/system/last-sync` | — | Latest ETL sync status & UTC/WIB timestamps |

---

## 📡 Legacy API v1 (`/api/v1`)
All original `/api/v1/*` endpoints remain fully active for backward compatibility (see Swagger UI at `/docs`, `api-doc/`, or `Formula_1_API.postman_collection.json`).

---

## 🧪 Postman & OpenCollection Documentation
- **Postman Collection:** [Formula_1_API.postman_collection.json](Formula_1_API.postman_collection.json) (includes `baseUrl` for v1 and `baseUrlV2` for v2)
- **OpenCollection / Bruno:** [`api-doc/`](api-doc/README.md) (folders `1`–`7` for v1 and `8. API v2` for v2)

---

## 👨‍💻 Author
**Made by Cobalt**
