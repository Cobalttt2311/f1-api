"""
Formula 1 Analytics REST API (v1 Legacy + v2 BFF / Server-Compute)
Architecture: Controller - Service - Repository (CSR)
"""

from datetime import datetime
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from core.config import settings
from utils.messages.success_message import SuccessMessage
from utils.messages.error_message import ErrorMessage
from utils.responses.base_response import BaseResponse

# v1 Legacy Controllers (preserved for backward compatibility)
from controllers.seasons_controller import router as seasons_router_v1
from controllers.circuits_controller import router as circuits_router_v1
from controllers.drivers_controller import router as drivers_router_v1
from controllers.constructors_controller import router as constructors_router_v1
from controllers.races_controller import router as races_router_v1
from controllers.standings_controller import router as standings_router_v1
from controllers.analytics_controller import router as analytics_router_v1
from controllers.telemetry_controller import router as telemetry_router_v1

# v2 Lean BFF & Server-Compute Controllers
from controllers.v2.dashboard_controller import router as dashboard_router_v2
from controllers.v2.calendar_controller import (
    calendar_router as calendar_router_v2,
    practices_router as practices_router_v2,
    sprints_router as sprints_router_v2,
)
from controllers.v2.weekend_hub_controller import router as weekend_hub_router_v2
from controllers.v2.standings_controller import router as standings_router_v2
from controllers.v2.directory_controller import (
    drivers_router as drivers_router_v2,
    constructors_router as constructors_router_v2,
    circuits_router as circuits_router_v2,
)
from controllers.v2.race_analytics_controller import router as race_analytics_router_v2
from controllers.v2.season_insights_controller import (
    hall_of_fame_router as hall_of_fame_router_v2,
    season_insights_router as season_insights_router_v2,
    seasons_router as seasons_router_v2,
    system_router as system_router_v2,
)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description=(
        "High-performance REST API for Formula 1 Historical Data, Race Weekends, "
        "Standings, Analytics, and FastF1 Telemetry. "
        "Provides `/api/v1` (legacy) and `/api/v2` (lean BFF + server-side search/sort/pagination/compute)."
    ),
    version=settings.PROJECT_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
)

# GZip + CORS Middleware
app.add_middleware(GZipMiddleware, minimum_size=500)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Smart HTTP Cache-Control Middleware for CDN (Vercel Edge) + Browser Caching
@app.middleware("http")
async def add_cache_control_headers(request: Request, call_next):
    response = await call_next(request)
    if request.method == "GET" and response.status_code == 200:
        path = request.url.path
        if "last-sync" in path or path in ("/", "/docs", "/redoc", "/openapi.json"):
            response.headers.setdefault("Cache-Control", "no-cache")
        else:
            year_param = request.query_params.get("year")
            current_year = datetime.utcnow().year
            is_historical = False
            if year_param:
                try:
                    is_historical = int(year_param) < current_year
                except ValueError:
                    is_historical = False
            elif any(
                seg in path
                for seg in ("/hall-of-fame", "/circuits/detail", "/drivers/profile")
            ):
                is_historical = True

            if is_historical:
                response.headers.setdefault(
                    "Cache-Control",
                    "public, max-age=3600, s-maxage=86400, stale-while-revalidate=86400",
                )
            else:
                response.headers.setdefault(
                    "Cache-Control",
                    "public, max-age=60, s-maxage=300, stale-while-revalidate=600",
                )
    return response


# Global Exception Handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content=BaseResponse.error(
            message=f"{ErrorMessage.INTERNAL_SERVER_ERROR} Details: {str(exc)}"
        ).model_dump(),
    )


# Root Health Check
@app.get("/", response_model=BaseResponse[dict], tags=["System"])
def root():
    return BaseResponse.ok(
        data={
            "status": "online",
            "version": settings.PROJECT_VERSION,
            "api_versions": [settings.API_V1_PREFIX, settings.API_V2_PREFIX],
            "docs": "/docs",
        },
        message=SuccessMessage.HEALTH_CHECK_SUCCESS,
    )


# Register v1 Legacy Routers under /api/v1
app.include_router(seasons_router_v1, prefix=settings.API_V1_PREFIX)
app.include_router(circuits_router_v1, prefix=settings.API_V1_PREFIX)
app.include_router(drivers_router_v1, prefix=settings.API_V1_PREFIX)
app.include_router(constructors_router_v1, prefix=settings.API_V1_PREFIX)
app.include_router(races_router_v1, prefix=settings.API_V1_PREFIX)
app.include_router(standings_router_v1, prefix=settings.API_V1_PREFIX)
app.include_router(analytics_router_v1, prefix=settings.API_V1_PREFIX)
app.include_router(telemetry_router_v1, prefix=settings.API_V1_PREFIX)

# Register v2 Lean BFF & Compute Routers under /api/v2
app.include_router(seasons_router_v2, prefix=settings.API_V2_PREFIX)
app.include_router(system_router_v2, prefix=settings.API_V2_PREFIX)
app.include_router(dashboard_router_v2, prefix=settings.API_V2_PREFIX)
app.include_router(calendar_router_v2, prefix=settings.API_V2_PREFIX)
app.include_router(practices_router_v2, prefix=settings.API_V2_PREFIX)
app.include_router(sprints_router_v2, prefix=settings.API_V2_PREFIX)
app.include_router(weekend_hub_router_v2, prefix=settings.API_V2_PREFIX)
app.include_router(standings_router_v2, prefix=settings.API_V2_PREFIX)
app.include_router(drivers_router_v2, prefix=settings.API_V2_PREFIX)
app.include_router(constructors_router_v2, prefix=settings.API_V2_PREFIX)
app.include_router(circuits_router_v2, prefix=settings.API_V2_PREFIX)
app.include_router(race_analytics_router_v2, prefix=settings.API_V2_PREFIX)
app.include_router(season_insights_router_v2, prefix=settings.API_V2_PREFIX)
app.include_router(hall_of_fame_router_v2, prefix=settings.API_V2_PREFIX)
