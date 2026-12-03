"""tool_defs.py — the tools the assistant can call (schemas only · English on purpose: Thai costs 2–3× the tokens)

MAP_TOOLS     run in the user's browser (plates / positions never reach the server · vehicles are car:<id>)
SERVER_TOOLS  run on this server (agent.run_server_tool)
"""
_T = {"type": "string"}
_CAR = {"type": "string", "description": "car:<id>"}
_PERIOD = {"type": "string", "description": "today · yesterday · YYYY-MM-DD · empty = all data"}

MAP_TOOLS = [
    {"name": "cars_in_area", "description": "Vehicles online in a province, district or landmark at a time, with counts by status. Highlights them on the map.",
     "input_schema": {"type": "object", "properties": {
         "place": {"type": "string", "description": "Province, district or landmark, Thai or English"},
         "time": {"type": "string", "description": "Default: now (latest data)"},
         "status": {"type": "string", "enum": ["on_trip", "available", "parked"]}}, "required": ["place"]}},
    {"name": "vehicle_status", "description": "Where one vehicle is and what it is doing at a time. Selects it on the map.",
     "input_schema": {"type": "object", "properties": {"car": _CAR, "time": _T}, "required": ["car"]}},
    {"name": "vehicle_track", "description": "Route summary of one vehicle over a period (km, top speed, provinces, start/end). Draws the route.",
     "input_schema": {"type": "object", "properties": {"car": _CAR, "time": _PERIOD}, "required": ["car"]}},
    {"name": "out_of_zone", "description": "Vehicles that left the allowed zone in a period: counts by level and the top vehicles. Opens the Out of zone panel.",
     "input_schema": {"type": "object", "properties": {"time": _PERIOD,
         "zone": {"type": "string", "enum": ["bkk", "bkk_air", "metro"], "description": "bkk = Bangkok only · bkk_air = + Suvarnabhumi · metro = + vicinity"}}}},
    {"name": "fleet_stats", "description": "Fleet snapshot at a time: online, by status, share on trip, outside the zone, areas with most vehicles. Optional place narrows it (a province ranks its districts).",
     "input_schema": {"type": "object", "properties": {"time": _T, "place": _T, "level": {"type": "string", "enum": ["province", "district"]}}}},
    {"name": "nearest_chargers", "description": "Nearest EV chargers to a vehicle, a place, or the map centre. Shows them numbered on the map.",
     "input_schema": {"type": "object", "properties": {"car": _CAR, "place": _T, "time": _T, "n": {"type": "integer", "minimum": 1, "maximum": 10}}}},
    {"name": "parking_status", "description": "Is one vehicle really parked, and where (EV charger · depot · home = its usual overnight spot · street), engine state, and whether cutting its power would be safe now under two rules — basic (parked / engine off ≥ 10 min) and off-road (also not on a public road; road distance is the median over the still GPS points with a ±8–12 m margin) — with reasons. The dashboard cannot send the command itself.",
     "input_schema": {"type": "object", "properties": {"car": _CAR, "time": _T}, "required": ["car"]}},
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
     "description": "ONE read-only SQLite SELECT on the GI Core summary tables (aggregates, no personal data). Returns columns + up to 200 rows. "
                    "Use for numbers you state but do not chart; combine several numbers in one query.",
     "input_schema": {"type": "object", "properties": {"sql": {"type": "string", "description": "SELECT … (SQLite)"}}, "required": ["sql"]}},
    {"name": "kb_search",
     "description": "Search the team's knowledge base (business definitions, systems, processes). Returns the best passages with their note names.",
     "input_schema": {"type": "object", "properties": {"query": {"type": "string", "description": "key terms, Thai or English"},
                                                       "k": {"type": "integer", "minimum": 1, "maximum": 5}}, "required": ["query"]}},
    {"name": "show_chart",
     "description": "Draw a chart / KPI tiles / table in the chat from ONE SELECT (`sql`); the server runs it and returns the rows it drew — do not also gi_query the same numbers. "
                    "Columns: first = category or x · each further column = one series (alias in Thai, e.g. AS \"ใบจอง\") · sunburst = parent, child, value · heatmap = x, y, value · table = any. "
                    "Form by the data's job: line = trend · bar = few categories / months · stacked = a total's mix per month · hbar = ranking · donut = one whole in ≤ 6 parts (never 2 parts or close values) · "
                    "sunburst = two-level breakdown · heatmap = two categories grid · kpi = headline numbers (one row) · table = exact figures.",
     "input_schema": {"type": "object", "properties": {
         "sql": {"type": "string", "description": "SELECT returning the chart's data"},
         "kind": {"type": "string", "enum": ["line", "bar", "stacked", "hbar", "donut", "sunburst", "heatmap", "kpi", "table"]},
         "title": {"type": "string"}, "subtitle": {"type": "string", "description": "period / source / note"},
         "unit": {"type": "string", "description": "e.g. ใบ · คัน · บาท · %"}},
         "required": ["sql", "kind", "title"]}},
]

SERVER_TOOL_NAMES = {t["name"] for t in SERVER_TOOLS}
TOOLS = {"map": MAP_TOOLS + SERVER_TOOLS, "gi": SERVER_TOOLS}
