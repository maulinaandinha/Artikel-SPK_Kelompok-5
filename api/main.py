"""FastAPI application for SPK Skrining Risiko Jatuh Lansia DM.

Serves both public REST API endpoints (CORS enabled, no auth) and static files from web/.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from api.schemas import ElderlyListResponse, ScreeningRequest, ScreeningResponse
from api.scoring import get_engine

ROOT_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT_DIR / "web"

app = FastAPI(
    title="SPK Skrining Risiko Jatuh Lansia DM",
    description=(
        "Sistem Pendukung Keputusan berbasis Weighted Product dan Random Forest "
        "untuk skrining risiko jatuh pada lansia dengan diabetes melitus."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Return structured per-field error messages in Indonesian."""
    field_errors: dict[str, str] = {}
    details: list[dict[str, Any]] = []
    for err in exc.errors():
        loc = err.get("loc", [])
        field = str(loc[-1]) if loc else "body"
        msg = str(err.get("msg", "Input tidak valid."))
        if msg.startswith("Value error, "):
            msg = msg[len("Value error, ") :]
        field_errors[field] = msg
        details.append({"field": field, "message": msg})

    return JSONResponse(
        status_code=422,
        content={
            "detail": details,
            "field_errors": field_errors,
            "message": "Validasi input gagal. Periksa kembali nilai kriteria yang ditandai.",
        },
    )


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/screen", response_model=ScreeningResponse)
def screen_elderly(payload: ScreeningRequest) -> dict[str, Any]:
    engine = get_engine()
    return engine.screen(payload.model_dump())


@app.get("/api/elderly", response_model=ElderlyListResponse)
def get_elderly(
    category: str = Query(
        default="all",
        description="Filter kategori WP: all, high (V < theta), atau low (V >= theta)",
    )
) -> dict[str, Any]:
    engine = get_engine()
    try:
        return engine.list_elderly(category=category)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/model")
def get_model_config() -> dict[str, Any]:
    engine = get_engine()
    return engine.config


if WEB_DIR.exists():
    app.mount("/", StaticFiles(directory=str(WEB_DIR), html=True), name="web")
