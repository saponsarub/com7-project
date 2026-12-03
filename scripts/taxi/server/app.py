"""app.py — EV7 Smart Taxi Monitor + GI Sales Pulse: web pages + JSON API

Pages
  /            taxi map (source folder scripts/taxi/web first, then the built folder WEB_DIR for data)
  /gi.html     GI Core sales dashboard (data: SQLite summary written by scripts/taxi/gicore/sync_gicore.py)
API
  GET  /api/health          AI on/off · model · GI sync time · knowledge base · budget left
  GET  /api/usage           today's tokens and spend
  GET  /api/gi/dashboard    every dashboard number for a period (?start&end or ?days)
  POST /api/agent           {page: "map"|"gi", messages} → new messages to append (agent.py)

Files: settings.py (env) · prompts.py + prompts/*.md · tool_defs.py · agent.py · chart_spec.py · gi_store.py · kb.py · budget.py
Run (local): scripts\\taxi\\server\\run_local.bat → http://127.0.0.1:8080
"""
import base64
import json
import re
import secrets
from datetime import date, timedelta

from fastapi import FastAPI, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

import agent
import budget
import gi_store
from prompts import PAGE
from settings import AUTH, MODEL, SRC_WEB, WEB_DIR

app = FastAPI(title="EV7 · GI", docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(GZipMiddleware, minimum_size=2048)


@app.middleware("http")
async def guard(request: Request, call_next):
    if AUTH[0] and AUTH[1]:          # optional basic auth for everything — the taxi data has plates / VINs / positions
        ok = False
        h = request.headers.get("authorization", "")
        if h.lower().startswith("basic "):
            try:
                u, _, p = base64.b64decode(h[6:]).decode().partition(":")
                ok = secrets.compare_digest(u, AUTH[0]) and secrets.compare_digest(p, AUTH[1])
            except Exception:
                ok = False
        if not ok:
            return Response(status_code=401, headers={"WWW-Authenticate": 'Basic realm="EV7"'})
    res = await call_next(request)
    if request.url.path.startswith("/api/"):
        res.headers["Cache-Control"] = "no-store"
    elif "v=" in request.url.query:
        res.headers["Cache-Control"] = "private, max-age=31536000, immutable"
    else:
        res.headers["Cache-Control"] = "private, no-cache"          # revalidate (ETag → 304)
    res.headers["X-Content-Type-Options"] = "nosniff"
    res.headers["Referrer-Policy"] = "same-origin"
    return res


@app.get("/api/health")
def health():
    m = gi_store.meta()
    on = agent.client is not None
    return {"ok": True, "ai": on, "endpoint": "/api/agent" if on else None, "model": MODEL if on else None,
            "gi_synced_at": m.get("synced_at"), "kb": agent.KNOW.stats(),
            "budget": {"limit_usd": budget.LIMIT, "left_usd": round(budget.left(), 3)}}


@app.get("/api/usage")
def usage():
    return {"date": date.today().isoformat(), "limit_usd": budget.LIMIT, **budget.today()}


@app.get("/api/gi/dashboard")
def gi_dashboard(start: str | None = None, end: str | None = None, days: int = 90):
    try:
        lo, hi = gi_store.bounds()
    except FileNotFoundError as e:
        return JSONResponse({"error": str(e)}, status_code=503)
    rx = re.compile(r"^\d{4}-\d{2}-\d{2}$")
    b = end if end and rx.match(end) else hi
    a = start if start and rx.match(start) else (date.fromisoformat(b) - timedelta(days=max(1, min(days, 3650)) - 1)).isoformat()
    out = gi_store.dashboard(a, b)
    out["bounds"] = {"from": lo, "to": hi}
    return out


@app.post("/api/agent")
async def ask(request: Request):
    if agent.client is None:
        return JSONResponse({"error": "AI is not configured on this server (no API key)."}, status_code=503)
    if budget.left() <= 0:
        return JSONResponse({"error": f"วันนี้ใช้งบ AI ครบ {budget.LIMIT} USD แล้ว — ใช้ได้อีกครั้งพรุ่งนี้ (ปรับได้ที่ EV7_DAILY_USD)"}, status_code=429)
    body = await request.body()
    if len(body) > 600_000:
        return JSONResponse({"error": "conversation too long — start a new chat"}, status_code=413)
    try:
        data = json.loads(body)
        messages = data["messages"]
        assert isinstance(messages, list) and 0 < len(messages) <= 80
        assert all(isinstance(m, dict) and m.get("role") in ("user", "assistant") for m in messages)
    except Exception:
        return JSONResponse({"error": "bad request"}, status_code=400)
    page = data.get("page") if data.get("page") in PAGE else "map"
    try:
        return await run_in_threadpool(agent.answer, page, messages)
    except agent.AgentError as e:
        return JSONResponse({"error": str(e)}, status_code=e.status)


class LayeredStatic(StaticFiles):
    """serve from the source web folder first (new pages / newer scripts), then the built folder (data, images)"""
    def __init__(self, dirs):
        super().__init__(directory=dirs[0], html=True)
        self.rest = [StaticFiles(directory=d, html=True) for d in dirs[1:]]

    async def get_response(self, path, scope):
        try:
            return await super().get_response(path, scope)
        except StarletteHTTPException as e:
            if e.status_code != 404:
                raise
            for s in self.rest:
                try:
                    return await s.get_response(path, scope)
                except StarletteHTTPException as e2:
                    if e2.status_code != 404:
                        raise
            raise


_dirs = [d for d in dict.fromkeys([SRC_WEB, WEB_DIR]) if d.is_dir()]
if _dirs:
    app.mount("/", LayeredStatic(_dirs), name="web")
