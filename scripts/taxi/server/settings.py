"""settings.py — every setting of the EV7 / GI server in one place (read from env at start)

Env
  ANTHROPIC_API_KEY or ANTHROPIC_API_KEY_FILE   key (never in the web files or the repo)
  WEB_DIR            built taxi web folder (build_dashboard.py --web …)
  GI_AGG_DB          GI summary SQLite (default D:\\Taxi\\gicore\\gicore_agg.db)
  KB_DIR             Obsidian vault (default COM7-Knowledge-Base in this repo)
  EV7_MODEL          default claude-sonnet-5-5 · EV7_EFFORT default medium · EV7_MAX_TOKENS default 4096
  EV7_DAILY_USD      spending cap per day (default 2) — the assistant pauses until midnight when reached
  EV7_USER/EV7_PASS  optional basic auth (required if you listen on anything but 127.0.0.1)
"""
import os
import re
from pathlib import Path

import anthropic

HERE = Path(__file__).parent
SRC_WEB = HERE.parent / "web"
WEB_DIR = Path(os.environ.get("WEB_DIR", SRC_WEB))
PROMPTS = HERE / "prompts"

MODEL = os.environ.get("EV7_MODEL", "claude-sonnet-5-5")
EFFORT = os.environ.get("EV7_EFFORT", "medium")          # medium reads the question more carefully than low (low answers were off-target)
MAX_TOKENS = int(os.environ.get("EV7_MAX_TOKENS", "4096"))
MAX_STEPS = 6                                             # model calls per question on the server
LOG_DIR = Path(os.environ.get("EV7_CHAT_LOG", Path(os.environ.get("GI_AGG_DB", r"D:\Taxi\gicore\gicore_agg.db")).with_name("chatlog")))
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


def make_client():
    key = _api_key()
    return anthropic.Anthropic(api_key=key, max_retries=2, timeout=120) if key else None
