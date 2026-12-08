"""Serve only the Lunex API and built customer application on one origin."""

import asyncio
import logging
import os
import re
import sqlite3
from contextlib import asynccontextmanager, closing, suppress
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import requests

from api import lunex
from api.lunex import purge_expired_public_transcripts, router


ROOT = Path(__file__).resolve().parents[1]
EMBED_PATH = re.compile(r"/receptionist/[A-Za-z0-9_-]{32}/?")
REQUEST_PATH = re.compile(r"/request/[A-Za-z0-9_-]{32}/?")
HTML_ROUTES = {"/", "/workspace", "/workspace/", "/manage-booking", "/manage-booking/", "/join-team", "/join-team/",
               "/forgot-password", "/reset-password"}
CSP = (
    "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; font-src 'self'; connect-src 'self'; "
    "object-src 'none'; base-uri 'none'; form-action 'self'"
)
ENTRY_ASSET = re.compile(r'(?:src|href)="(/assets/[A-Za-z0-9_.-]+)"')


def build_ready(dist):
    try:
        assets = ENTRY_ASSET.findall((dist / "index.html").read_text(encoding="utf-8"))
        return any(asset.endswith(".js") for asset in assets) and all(
            (dist / asset.lstrip("/")).is_file() for asset in assets
        )
    except (OSError, UnicodeError):
        return False


def database_ready():
    try:
        with closing(sqlite3.connect(lunex.DB.resolve().as_uri() + "?mode=rw", uri=True, timeout=.25)) as connection:
            if connection.execute("PRAGMA user_version").fetchone()[0] != lunex.SCHEMA_VERSION:
                return False
            connection.execute("BEGIN IMMEDIATE")
            connection.execute("SELECT id FROM businesses LIMIT 1").fetchone()
            connection.rollback()
        return True
    except (OSError, sqlite3.Error):
        return False


def model_ready():
    if lunex.provider.name != "ollama":
        return lunex.provider.ready()
    # Listing installed models avoids loading weights just to answer a probe.
    model =lunex.MODEL if ":" in lunex.MODEL.rsplit("/", 1)[-1] else f"{lunex.MODEL}:latest"
    try:
        response = requests.get(lunex.config.OLLAMA_URL.rstrip("/") + "/api/tags",
                                timeout=(.6, 1), allow_redirects=False)
        if response.status_code != 200:
            return False
        items = response.json().get("models")
        return isinstance(items, list) and any(
            isinstance(item, dict) and model in (item.get("name"), item.get("model")) for item in items
        )
    except (requests.RequestException, AttributeError, ValueError):
        return False


async def apply_retention():
    while True:
        try:
            while await asyncio.to_thread(purge_expired_public_transcripts) == 250:
                await asyncio.sleep(.2)
        except sqlite3.Error:
            logging.getLogger(__name__).exception("Public transcript retention job failed.")
        await asyncio.sleep(3600)


@asynccontextmanager
async def lifespan(_app):
    task = asyncio.create_task(apply_retention())
    try:
        yield
    finally:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task


def create_app(dist=ROOT / "web" / "dist", origin=None):
    app = FastAPI(title="Lunex.ai", docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
    app.include_router(router, prefix="/api")
    static = StaticFiles(directory=dist, check_dir=False)

    @app.middleware("http")
    async def enforce_headers(request: Request, call_next):
        path = request.url.path
        is_embed = EMBED_PATH.fullmatch(path) is not None
        request_origin = request.headers.get("origin")
        if (origin and path.startswith("/api/") and request.method not in {"GET", "HEAD", "OPTIONS"}
                and request_origin and request_origin != origin):
            response = JSONResponse({"detail": "Request origin is not allowed."}, status_code=403)
        else:
            response = await call_next(request)
        response.headers["Content-Security-Policy"] = CSP if is_embed else CSP + "; frame-ancestors 'none'"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Content-Type-Options"] = "nosniff"
        if not is_embed:
            response.headers["X-Frame-Options"] = "DENY"
        if path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        elif response.status_code in {200, 206, 304} and path.startswith("/assets/"):
            response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
        return response

    @app.get("/healthz")
    def health():
        return {"status": "ok"}

    @app.get("/readyz")
    def readiness():
        checks = {"web": build_ready(dist), "database": database_ready(), "assistant": model_ready()}
        ready = all(checks.values())
        return JSONResponse({"status": "ready" if ready else "unavailable", "checks": checks},
                            status_code=200 if ready else 503, headers={"Cache-Control": "no-store"})

    @app.api_route("/{path:path}", methods=["GET", "HEAD"])
    async def frontend(request: Request, path: str):
        url_path = request.url.path
        if url_path.startswith("/api/"):
            return JSONResponse({"detail": "Not found."}, status_code=404)
        if url_path in HTML_ROUTES or REQUEST_PATH.fullmatch(url_path) or EMBED_PATH.fullmatch(url_path):
            index = dist / "index.html"
            if not index.is_file():
                return JSONResponse({"detail": "Build the web app before starting Lunex."}, status_code=503)
            cache_policy = "no-cache" if url_path == "/" else "no-store"
            return FileResponse(index, headers={"Cache-Control": cache_policy})
        if not dist.is_dir():
            return JSONResponse({"detail": "Not found."}, status_code=404)
        return await static.get_response(path, request.scope)

    return app


app = create_app(origin=os.environ.get("LUNEX_ORIGIN"))
