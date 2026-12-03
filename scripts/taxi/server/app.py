"""EV7 Smart Taxi Monitor + GI sales dashboard — web server + AI assistant (Claude Sonnet)

Pages
  /            taxi map (built folder WEB_DIR, falling back to the source folder scripts/taxi/web)
  /gi.html     GI Core sales dashboard (data: local SQLite summary written by scripts/taxi/gicore/sync_gicore.py)

Assistant (POST /api/agent · page = "map" | "gi")
  Server-side tools run here:   gi_query (SQL on the summary) · kb_search (Obsidian vault) · show_chart (chart in the chat)
  Map tools run in the browser: plates / positions never reach the server (vehicles appear only as car:<id>)
  The browser keeps the conversation and sends it each time; the server returns the new messages to append.

Run (local):  scripts\\taxi\\server\\run_local.bat      (sets the env below, then uvicorn on 127.0.0.1:8080)
Env
  ANTHROPIC_API_KEY or ANTHROPIC_API_KEY_FILE   key (never in the web files or the repo)
  WEB_DIR            built taxi web folder (build_dashboard.py --web …)
  GI_AGG_DB          GI summary SQLite (default D:\\Taxi\\gicore\\gicore_agg.db)
  KB_DIR             Obsidian vault (default COM7-Knowledge-Base in this repo)
  EV7_MODEL          default claude-sonnet-5-5 · EV7_EFFORT default low · EV7_MAX_TOKENS default 4096
  EV7_DAILY_USD      spending cap per day (default 2) — the assistant pauses until midnight when reached
  EV7_USER/EV7_PASS  optional basic auth (required if you listen on anything but 127.0.0.1)
"""
import base64
import json
import os
import re
import secrets
from datetime import date, datetime, timedelta
from pathlib import Path

import anthropic
from fastapi import FastAPI, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

import budget
import gi_store
from kb import KB

HERE = Path(__file__).parent
SRC_WEB = HERE.parent / "web"
WEB_DIR = Path(os.environ.get("WEB_DIR", SRC_WEB))
MODEL = os.environ.get("EV7_MODEL", "claude-sonnet-5-5")
EFFORT = os.environ.get("EV7_EFFORT", "medium")         # medium: reads the question more carefully than low (users found low answers off-target)
LOG_DIR = Path(os.environ.get("EV7_CHAT_LOG", Path(os.environ.get("GI_AGG_DB", r"D:\Taxi\gicore\gicore_agg.db")).with_name("chatlog")))
MAX_TOKENS = int(os.environ.get("EV7_MAX_TOKENS", "4096"))
MAX_STEPS = 6                                            # model calls per question on the server
AUTH = (os.environ.get("EV7_USER"), os.environ.get("EV7_PASS"))
# server-side fallback when a request is refused · drop thinking blocks instead of failing when the browser trims old turns
BETAS = ["server-side-fallback-2026-07-01", "thinking-binding-controls-2026-08-01"]


def _api_key():
    if os.environ.get("ANTHROPIC_API_KEY"):
        return os.environ["ANTHROPIC_API_KEY"]
    f = os.environ.get("ANTHROPIC_API_KEY_FILE")
    if f and Path(f).is_file():
        text = Path(f).read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"sk-ant-[\w-]+", text)
        return m.group(0) if m else text.strip()
    return None


_key = _api_key()
client = anthropic.Anthropic(api_key=_key, max_retries=2, timeout=120) if _key else None
del _key
KNOW = KB()

# ── prompts (stable text first → cached) ──────────────────────────────
BASE = "\n\n".join([(HERE / "prompts" / "assistant_th.md").read_text(encoding="utf-8"),
                    (HERE / "prompts" / "rules_ev.md").read_text(encoding="utf-8"),
                    "# GI Core summary tables\n" + gi_store.schema_text()])

PAGE = {
    # page notes in English on purpose: Thai costs 2–3× the tokens (the model still answers in Thai)
    "gi": "Page: GI sales dashboard (Aion + EV7 taxi applications). A user message may start with [บริบทหน้า …] = the date range on screen; use it when the user gives no period.",
    "map": """Page: "EV7 Smart Taxi Monitor", a read-only map of the EV7 taxi fleet, used by operations staff.
Map tools run in the user's browser and move the map/timeline to the answer; say briefly what the map now shows. The LAST tool you call is what the user sees — make it the one that answers the main question; skip unneeded tools.
Pick the tool: one car where/what/status → vehicle_status · where it went / route / km → vehicle_track (pass the asked time) · really parked / safe to cut power → parking_status · chargers near it → nearest_chargers(car) · cars in an area → cars_in_area · fleet overview → fleet_stats · out of zone → out_of_zone · busiest time → peak_time. A car question followed by its route → also vehicle_track.
"คันนี้" = selected_car in the page context, or the last car discussed. Vehicles are car:<id> only — write [[car:<id>]] exactly (the page shows the plate); never guess plates or ids.
GPS data is a batch pull, not live: "now" = latest point; state the as-of time. A message may start with [บริบทหน้า …] (data range, timeline time, selected car).
Times: now · today · yesterday · HH:MM · YYYY-MM-DD · Thai (ตี 3, บ่าย 2). Places: Thai/English provinces, districts, landmarks.
The page cannot cut power or lock cars — for a power-cut request run parking_status and say whether it is safe and why (they act in the telematics system).
Sales / taxi-application / definition questions → gi_query, show_chart and kb_search as on the dashboard.""",
}

_T = {"type": "string"}
MAP_TOOLS = [
    {"name": "cars_in_area", "description": "Vehicles online in a province, district or landmark at a time, with counts by status. Highlights them on the map.",
     "input_schema": {"type": "object", "properties": {
         "place": {"type": "string", "description": "Province, district or landmark, Thai or English"},
         "time": {"type": "string", "description": "Default: now (latest data)"},
         "status": {"type": "string", "enum": ["on_trip", "available", "parked"]}}, "required": ["place"]}},
    {"name": "vehicle_status", "description": "Where one vehicle is and what it is doing at a time. Selects it on the map.",
     "input_schema": {"type": "object", "properties": {"car": {"type": "string", "description": "car:<id>"}, "time": _T}, "required": ["car"]}},
    {"name": "vehicle_track", "description": "Route summary of one vehicle over a period (km, top speed, provinces, start/end). Draws the route.",
     "input_schema": {"type": "object", "properties": {"car": {"type": "string", "description": "car:<id>"},
         "time": {"type": "string", "description": "today · yesterday · YYYY-MM-DD · empty = all data"}}, "required": ["car"]}},
    {"name": "out_of_zone", "description": "Vehicles that left the allowed zone in a period: counts by level and the top vehicles. Opens the Out of zone panel.",
     "input_schema": {"type": "object", "properties": {"time": {"type": "string", "description": "today · yesterday · YYYY-MM-DD · empty = all data"},
         "zone": {"type": "string", "enum": ["bkk", "bkk_air", "metro"], "description": "bkk = Bangkok only · bkk_air = + Suvarnabhumi · metro = + vicinity"}}}},
    {"name": "fleet_stats", "description": "Fleet snapshot at a time: online, by status, share on trip, outside the zone, areas with most vehicles. Optional place narrows it (a province ranks its districts).",
     "input_schema": {"type": "object", "properties": {"time": _T, "place": _T, "level": {"type": "string", "enum": ["province", "district"]}}}},
    {"name": "nearest_chargers", "description": "Nearest EV chargers to a vehicle, a place, or the map centre. Shows them numbered on the map.",
     "input_schema": {"type": "object", "properties": {"car": {"type": "string", "description": "car:<id>"}, "place": _T, "time": _T,
         "n": {"type": "integer", "minimum": 1, "maximum": 10}}}},
    {"name": "parking_status", "description": "Is one vehicle really parked, and where (EV charger · depot · home = its usual overnight spot · street), engine state, and whether cutting its power would be safe now under two rules — basic (parked / engine off ≥ 10 min) and off-road (also not on a public road; road distance is the median over the still GPS points with a ±8–12 m margin) — with reasons. The dashboard cannot send the command itself.",
     "input_schema": {"type": "object", "properties": {"car": {"type": "string", "description": "car:<id>"}, "time": _T}, "required": ["car"]}},
    {"name": "peak_time", "description": "When the most vehicles were on a trip / online, and the quietest time. Moves the timeline to the peak.",
     "input_schema": {"type": "object", "properties": {}}},
    {"name": "data_info", "description": "Period covered by the GPS data, number of vehicles and GPS points.",
     "input_schema": {"type": "object", "properties": {}}},
    {"name": "control_map", "description": "Change the page: open a panel, base map, 2D/3D, zoom, layers, or clear highlights.",
     "input_schema": {"type": "object", "properties": {
         "action": {"type": "string", "enum": ["open_panel", "set_basemap", "set_view", "zoom_bangkok", "zoom_thailand", "zoom_place", "toggle_layer", "clear"]},
         "panel": {"type": "string", "enum": ["overview", "vehicles", "zone", "parking", "areas"]},
         "basemap": {"type": "string", "enum": ["light", "streets", "satellite"]},
         "view": {"type": "string", "enum": ["2d", "3d"]},
         "layer": {"type": "string", "enum": ["ev_chargers", "area_colors"]},
         "on": {"type": "boolean"}, "place": _T}, "required": ["action"]}},
]
SERVER_TOOLS = [
    {"name": "gi_query",
     "description": "Run ONE read-only SQLite SELECT on the GI Core summary tables described in the system prompt (sales bookings, contracts, taxi applications, leads, test drives, stock, new customers — aggregated, no personal data). Returns columns + up to 200 rows. Aggregate in SQL.",
     "input_schema": {"type": "object", "properties": {"sql": {"type": "string", "description": "SELECT … (SQLite dialect)"}}, "required": ["sql"]}},
    {"name": "kb_search",
     "description": "Search the team's Obsidian knowledge base (business definitions, systems, data catalog, project notes). Returns the best matching passages with their note names.",
     "input_schema": {"type": "object", "properties": {"query": {"type": "string", "description": "keywords, Thai or English"},
                                                       "k": {"type": "integer", "minimum": 1, "maximum": 8}}, "required": ["query"]}},
    {"name": "show_chart",
     "description": "Show a chart, KPI tiles or a table in the chat (the user can pin it to the dashboard). Use only numbers returned by gi_query. Pick the form by the data's job: "
                    "line = change over time · bar = few categories or months side by side · stacked = how a total's mix changes over months (labels = months, one series per part) · "
                    "hbar = ranking many categories · donut = one whole split into ≤ 6 parts (labels + series[0].values) · "
                    "sunburst = a two-level breakdown, e.g. model group → model (tree = [{name, children:[{name, value}]}]) · "
                    "heatmap = a grid of two categories, e.g. month × channel (labels = columns, y_labels = rows, matrix[row][col]) · "
                    "kpi = headline numbers (labels = metric names, series[0].values = values) · table = exact figures (columns + rows). "
                    "Mix forms in a dashboard; never a donut for 2 parts or for comparing close values. "
                    "PREFERRED: pass `sql` (one SELECT on the GI summary) instead of typing data — the server runs it and draws it, and returns the rows so you can write the answer. "
                    "Columns: first = category/x, each further column = one series (alias columns in Thai, e.g. AS \"ใบจอง\"); sunburst = parent, child, value; heatmap = x, y, value; table = any columns.",
     "input_schema": {"type": "object", "properties": {
         "sql": {"type": "string", "description": "SELECT that returns the chart's data (preferred over labels/series)"},
         "kind": {"type": "string", "enum": ["line", "bar", "stacked", "hbar", "donut", "sunburst", "heatmap", "kpi", "table"]},
         "title": {"type": "string"}, "subtitle": {"type": "string", "description": "period / source / note"},
         "unit": {"type": "string", "description": "e.g. ใบ · คัน · บาท · %"},
         "labels": {"type": "array", "items": {"type": "string"}, "description": "x categories / KPI names"},
         "series": {"type": "array", "items": {"type": "object", "properties": {
             "name": {"type": "string"}, "values": {"type": "array", "items": {"type": "number"}}}, "required": ["name", "values"]}},
         "tree": {"type": "array", "description": "sunburst only", "items": {"type": "object", "properties": {
             "name": {"type": "string"}, "children": {"type": "array", "items": {"type": "object", "properties": {
                 "name": {"type": "string"}, "value": {"type": "number"}}, "required": ["name", "value"]}}}, "required": ["name", "children"]}},
         "y_labels": {"type": "array", "items": {"type": "string"}, "description": "heatmap rows"},
         "matrix": {"type": "array", "items": {"type": "array", "items": {"type": "number"}}, "description": "heatmap values [row][col]"},
         "columns": {"type": "array", "items": {"type": "string"}},
         "rows": {"type": "array", "items": {"type": "array", "items": {"type": ["string", "number", "null"]}}}},
         "required": ["kind", "title"]}},
]
SERVER_TOOL_NAMES = {t["name"] for t in SERVER_TOOLS}
# 1-hour cache on tools + system: questions minutes apart no longer rewrite ~9k tokens each time (writes cost 2×, reads 0.05×)
SYSTEM = {p: [{"type": "text", "text": BASE}, {"type": "text", "text": PAGE[p], "cache_control": {"type": "ephemeral", "ttl": "1h"}}] for p in PAGE}
TOOLS = {"map": MAP_TOOLS + SERVER_TOOLS, "gi": SERVER_TOOLS}


def _from_sql(inp: dict) -> dict:
    """show_chart with sql: run it here and build labels/series/tree/matrix from the columns — the model never retypes numbers
    columns: first = category / x · the rest = one series each (alias them in Thai) · sunburst = parent, child, value · heatmap = x, y, value"""
    r = gi_store.query(inp["sql"])
    if "error" in r:
        return r
    cols, rows = r["columns"], r["rows"]
    if not rows:
        return {"error": "the query returned no rows"}
    kind, out = inp.get("kind"), {k: v for k, v in inp.items() if k != "sql"}
    if kind == "table":
        out.update(columns=cols, rows=rows)
    elif kind == "kpi" and len(rows) == 1:
        out.update(labels=cols, series=[{"name": "", "values": rows[0]}])
    elif kind == "sunburst":
        tree = {}
        for p, c, v in (x[:3] for x in rows):
            tree.setdefault(str(p), []).append({"name": str(c), "value": v or 0})
        out["tree"] = [{"name": p, "children": ch} for p, ch in tree.items()]
    elif kind == "heatmap":
        xs = list(dict.fromkeys(str(x[0]) for x in rows))
        tot = {}
        for x in rows:
            tot[str(x[1])] = tot.get(str(x[1]), 0) + (x[2] or 0)
        ys = sorted(tot, key=lambda k: -tot[k])
        at = {(str(x[0]), str(x[1])): x[2] or 0 for x in rows}
        out.update(labels=xs, y_labels=ys, matrix=[[at.get((x, y), 0) for x in xs] for y in ys])
    else:
        out["labels"] = [str(x[0]) for x in rows]
        out["series"] = [{"name": cols[i], "values": [x[i] or 0 for x in rows]} for i in range(1, len(cols))]
        if kind in ("donut", "kpi"):
            out["series"] = out["series"][:1]
    out["_rows"] = rows[:40]
    return out


def _chart(inp: dict) -> dict:
    kind = inp.get("kind")
    if inp.get("sql"):
        inp = _from_sql(inp)
        if "error" in inp:
            return inp
    if kind == "table":
        if not inp.get("columns") or not isinstance(inp.get("rows"), list):
            return {"error": "table needs columns and rows"}
        inp["rows"] = inp["rows"][:100]
        return inp
    if kind == "sunburst":
        if not inp.get("tree"):
            return {"error": "sunburst needs tree = [{name, children:[{name, value}]}]"}
        return inp
    if kind == "heatmap":
        lab, ys, mx = inp.get("labels") or [], inp.get("y_labels") or [], inp.get("matrix") or []
        if not lab or not ys or len(mx) != len(ys) or any(len(r) != len(lab) for r in mx):
            return {"error": "heatmap needs labels (columns), y_labels (rows) and matrix with len(y_labels) rows of len(labels) numbers"}
        return inp
    labels, series = inp.get("labels") or [], inp.get("series") or []
    if not labels or not series:
        return {"error": f"{kind} needs labels and series"}
    for s in series:
        if len(s.get("values") or []) != len(labels):
            return {"error": f"series '{s.get('name')}' has {len(s.get('values') or [])} values for {len(labels)} labels"}
    return inp


def run_server_tool(block, charts: list) -> tuple[str, bool]:
    inp = block.input if isinstance(block.input, dict) else {}
    try:
        if block.name == "gi_query":
            r = gi_store.query(inp.get("sql", ""))
        elif block.name == "kb_search":
            r = {"results": [{"note": x["note"], "heading": x["heading"], "text": x["text"]}          # 3 × 600 chars: Thai is token-heavy
                             for x in KNOW.search(inp.get("query", ""), k=min(int(inp.get("k") or 3), 5), max_chars=600)]}
        else:
            spec = _chart(dict(inp))
            if "error" in spec:
                r = spec
            else:
                rows = spec.pop("_rows", None)
                spec["id"] = block.id
                charts.append(spec)
                r = {"shown": True, **({"rows": rows} if rows is not None else {})}   # the numbers drawn, for the written answer
    except Exception as e:                       # a broken tool must not break the conversation
        r = {"error": f"{type(e).__name__}: {e}"}
    text = json.dumps(r, ensure_ascii=False, default=str)
    if len(text) > 12000:
        text = text[:12000] + ' …(cut — aggregate more)"'
    return text, "error" in r


def _log(page: str, messages: list, new: list, cost: float, stop):
    """one line per server round: the question, the tools the model used, its text — to see later where answers miss
    (stays on this machine · plates never reach the server, vehicles appear as car:<id> · GI data is aggregates only)"""
    try:
        q = next((m["content"] for m in reversed(messages) if m.get("role") == "user" and isinstance(m.get("content"), str)), "")
        tools, text = [], []
        for m in new:
            if m["role"] != "assistant":
                continue
            for b in m["content"]:
                if b.get("type") == "tool_use":
                    tools.append({"name": b.get("name"), "input": b.get("input")})
                elif b.get("type") == "text":
                    text.append(b.get("text", ""))
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        with open(LOG_DIR / f"{date.today().isoformat()}.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({"t": datetime.now().strftime("%H:%M:%S"), "page": page, "q": q[-600:], "tools": tools,
                                "answer": "\n".join(text)[:3000], "stop": stop, "usd": round(cost, 4)}, ensure_ascii=False) + "\n")
    except Exception:
        pass                                     # logging must never break an answer


def _call(page: str, messages: list):
    return client.beta.messages.create(
        model=MODEL, max_tokens=MAX_TOKENS, betas=BETAS, fallbacks="default",
        thinking={"type": "adaptive", "block_binding": {"prefix_mismatch_behavior": "drop_block"}},
        output_config={"effort": EFFORT},
        system=SYSTEM[page], tools=TOOLS[page], messages=messages,
        cache_control={"type": "ephemeral"},     # also cache the conversation → later steps of a question read earlier tool results from cache
    )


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
    p = request.url.path
    if p.startswith("/api/"):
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
    return {"ok": True, "ai": client is not None, "endpoint": "/api/agent" if client else None,
            "model": MODEL if client else None, "gi_synced_at": m.get("synced_at"), "kb": KNOW.stats(),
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
async def agent(request: Request):
    if client is None:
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

    new, charts, cost, resp = [], [], 0.0, None
    for _ in range(MAX_STEPS):
        try:
            resp = await run_in_threadpool(_call, page, messages + new)
        except anthropic.RateLimitError:
            return JSONResponse({"error": "Claude API ถูกจำกัดอัตราชั่วคราว — ลองใหม่ในอีกสักครู่"}, status_code=429)
        except anthropic.APIStatusError as e:
            return JSONResponse({"error": f"Claude API {e.status_code}: {e.message}"}, status_code=502)
        except anthropic.APIConnectionError:
            return JSONResponse({"error": "ต่อ Claude API ไม่ได้ (เน็ต?)"}, status_code=502)
        cost += budget.add(resp.model, resp.usage)
        new.append({"role": "assistant", "content": [b.model_dump(exclude_none=True) for b in resp.content]})
        uses = [b for b in resp.content if b.type == "tool_use"]
        if resp.stop_reason != "tool_use" or not uses:
            break
        done = {}
        for u in uses:
            if u.name in SERVER_TOOL_NAMES:
                done[u.id] = run_server_tool(u, charts)
        if len(done) < len(uses):                # map tools left → the browser runs them and sends every result back together
            _log(page, messages, new, cost, "browser_tools")
            return {"messages": new, "stop_reason": "tool_use", "charts": charts,
                    "server_results": {k: {"content": v[0], "is_error": v[1]} for k, v in done.items()},
                    "cost_usd": round(cost, 4), "budget_left_usd": round(budget.left(), 3)}
        new.append({"role": "user", "content": [{"type": "tool_result", "tool_use_id": k, "content": v[0], **({"is_error": True} if v[1] else {})}
                                                for k, v in done.items()]})
        if budget.left() <= 0:
            break
    _log(page, messages, new, cost, resp.stop_reason if resp else None)
    return {"messages": new, "stop_reason": resp.stop_reason if resp else None, "charts": charts,
            "cost_usd": round(cost, 4), "budget_left_usd": round(budget.left(), 3)}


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
