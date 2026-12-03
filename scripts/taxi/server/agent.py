"""agent.py — one question → Claude with tools, up to MAX_STEPS model calls

Server tools (gi_query · kb_search · show_chart) run here. When the model also asks for map tools, the loop stops and hands
everything back to the browser: it runs the map tools, then sends all results together with the next request.
The browser keeps the conversation; answer() returns only the new messages to append.
"""
import json
from datetime import date, datetime

import anthropic

import budget
import chart_spec
import gi_store
from kb import KB
from prompts import SYSTEM
from settings import BETAS, EFFORT, LOG_DIR, MAX_STEPS, MAX_TOKENS, MODEL, make_client
from tool_defs import SERVER_TOOL_NAMES, TOOLS

client = make_client()
KNOW = KB()
RESULT_CAP = 12000                                # chars of one tool result sent back to the model


class AgentError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status


def run_server_tool(block, charts: list) -> tuple[str, bool]:
    inp = block.input if isinstance(block.input, dict) else {}
    try:
        if block.name == "gi_query":
            r = gi_store.query(inp.get("sql", ""))
        elif block.name == "kb_search":
            r = {"results": [{"note": x["note"], "heading": x["heading"], "text": x["text"]}          # 3 × 600 chars: Thai is token-heavy
                             for x in KNOW.search(inp.get("query", ""), k=min(int(inp.get("k") or 3), 5), max_chars=600)]}
        else:                                    # show_chart
            spec = chart_spec.build(dict(inp))
            if "error" in spec:
                r = spec
            else:
                rows = spec.pop("_rows", None)
                spec["id"] = block.id
                charts.append(spec)
                r = {"shown": True, "rows": rows}   # the numbers drawn, for the written answer
    except Exception as e:                       # a broken tool must not break the conversation
        r = {"error": f"{type(e).__name__}: {e}"}
    text = json.dumps(r, ensure_ascii=False, default=str, separators=(",", ":"))
    if len(text) > RESULT_CAP:
        text = text[:RESULT_CAP] + ' …(cut — aggregate more)"'
    return text, "error" in r


def _call(page: str, messages: list):
    return client.beta.messages.create(
        model=MODEL, max_tokens=MAX_TOKENS, betas=BETAS, fallbacks="default",
        thinking={"type": "adaptive", "block_binding": {"prefix_mismatch_behavior": "drop_block"}},
        output_config={"effort": EFFORT},
        system=SYSTEM[page], tools=TOOLS[page], messages=messages,
        cache_control={"type": "ephemeral"},     # also cache the conversation → later steps read earlier tool results from cache
    )


def _usage_add(tot: dict, u) -> None:
    det = getattr(u, "cache_creation", None)
    for k, v in (("in", u.input_tokens), ("out", u.output_tokens), ("cache_read", u.cache_read_input_tokens),
                 ("cache_write", u.cache_creation_input_tokens),
                 ("cache_write_1h", getattr(det, "ephemeral_1h_input_tokens", 0) if det is not None else 0)):
        tot[k] = tot.get(k, 0) + (v or 0)


def _log(page: str, messages: list, new: list, cost: float, stop, usage: dict, steps: int) -> None:
    """one line per server round: question · tools used · answer · tokens — to see later where answers miss or cost too much
    (stays on this machine · plates never reach the server, vehicles appear as car:<id> · GI data is aggregates only)"""
    try:
        q = next((m["content"] for m in reversed(messages) if m.get("role") == "user" and isinstance(m.get("content"), str)), "")
        tools, text = [], []
        for m in new:
            if m["role"] == "assistant":
                for b in m["content"]:
                    if b.get("type") == "tool_use":
                        tools.append({"name": b.get("name"), "input": b.get("input")})
                    elif b.get("type") == "text":
                        text.append(b.get("text", ""))
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        with open(LOG_DIR / f"{date.today().isoformat()}.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({"t": datetime.now().strftime("%H:%M:%S"), "page": page, "q": q[-600:], "tools": tools,
                                "answer": "\n".join(text)[:3000], "stop": stop, "usd": round(cost, 4),
                                "steps": steps, "tokens": usage}, ensure_ascii=False) + "\n")
    except Exception:
        pass                                     # logging must never break an answer


def answer(page: str, messages: list) -> dict:
    """run until the model answers, needs the browser (map tools), or MAX_STEPS · raises AgentError for API failures"""
    new, charts, cost, resp, usage, steps = [], [], 0.0, None, {}, 0
    for _ in range(MAX_STEPS):
        try:
            resp = _call(page, messages + new)
        except anthropic.RateLimitError:
            raise AgentError(429, "Claude API ถูกจำกัดอัตราชั่วคราว — ลองใหม่ในอีกสักครู่")
        except anthropic.APIStatusError as e:
            raise AgentError(502, f"Claude API {e.status_code}: {e.message}")
        except anthropic.APIConnectionError:
            raise AgentError(502, "ต่อ Claude API ไม่ได้ (เน็ต?)")
        steps += 1
        cost += budget.add(resp.model, resp.usage)
        _usage_add(usage, resp.usage)
        new.append({"role": "assistant", "content": [b.model_dump(exclude_none=True) for b in resp.content]})
        uses = [b for b in resp.content if b.type == "tool_use"]
        if resp.stop_reason != "tool_use" or not uses:
            break
        done = {u.id: run_server_tool(u, charts) for u in uses if u.name in SERVER_TOOL_NAMES}
        if len(done) < len(uses):                # map tools left → the browser runs them and sends every result back together
            _log(page, messages, new, cost, "browser_tools", usage, steps)
            return {"messages": new, "stop_reason": "tool_use", "charts": charts,
                    "server_results": {k: {"content": v[0], "is_error": v[1]} for k, v in done.items()},
                    "cost_usd": round(cost, 4), "budget_left_usd": round(budget.left(), 3)}
        new.append({"role": "user", "content": [{"type": "tool_result", "tool_use_id": k, "content": v[0], **({"is_error": True} if v[1] else {})}
                                                for k, v in done.items()]})
        if budget.left() <= 0:
            break
    stop = resp.stop_reason if resp else None
    _log(page, messages, new, cost, stop, usage, steps)
    return {"messages": new, "stop_reason": stop, "charts": charts, "cost_usd": round(cost, 4), "budget_left_usd": round(budget.left(), 3)}
