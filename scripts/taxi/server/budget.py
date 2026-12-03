"""budget.py — daily spending cap for the Claude API key (the key has a limited allowance)

Every response's usage is priced and added to today's total (usage.json next to the GI summary).
When today's total reaches EV7_DAILY_USD the assistant stops calling the API until midnight (local time).
"""
import json
import os
import threading
from datetime import date
from pathlib import Path

# USD per 1M tokens: input · output · cache read · cache write (5-minute)
PRICES = {"claude-sonnet-5-5": (2.0, 10.0, 0.10, 2.5), "claude-sonnet-5": (2.0, 10.0, 0.20, 2.5)}
FILE = Path(os.environ.get("EV7_USAGE_FILE", Path(os.environ.get("GI_AGG_DB", r"D:\Taxi\gicore\gicore_agg.db")).with_name("usage.json")))
LIMIT = float(os.environ.get("EV7_DAILY_USD", "2"))
_lock = threading.Lock()


def _load() -> dict:
    try:
        return json.loads(FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def today() -> dict:
    return _load().get(date.today().isoformat(), {"usd": 0.0, "requests": 0, "input": 0, "output": 0, "cache_read": 0, "cache_write": 0})


def left() -> float:
    return max(0.0, LIMIT - today()["usd"])


def add(model: str, usage) -> float:
    p = PRICES.get(model, PRICES["claude-sonnet-5-5"])
    i = getattr(usage, "input_tokens", 0) or 0
    o = getattr(usage, "output_tokens", 0) or 0
    cr = getattr(usage, "cache_read_input_tokens", 0) or 0
    cw = getattr(usage, "cache_creation_input_tokens", 0) or 0
    det = getattr(usage, "cache_creation", None)                  # split by TTL when the API reports it
    cw1h = (getattr(det, "ephemeral_1h_input_tokens", 0) or 0) if det is not None else 0
    usd = (i * p[0] + o * p[1] + cr * p[2] + (cw - cw1h) * p[3] + cw1h * p[0] * 2) / 1e6   # 1-hour writes = 2× input price
    with _lock:
        data = _load()
        d = data.setdefault(date.today().isoformat(), {"usd": 0.0, "requests": 0, "input": 0, "output": 0, "cache_read": 0, "cache_write": 0})
        d["usd"] = round(d["usd"] + usd, 5)
        d["requests"] += 1
        d["input"] += i; d["output"] += o; d["cache_read"] += cr; d["cache_write"] += cw
        FILE.parent.mkdir(parents=True, exist_ok=True)
        FILE.write_text(json.dumps(data, indent=1), encoding="utf-8")
    return usd
