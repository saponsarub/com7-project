"""gi_store.py — read-only access to the GI Core summary (SQLite written by scripts/taxi/gicore/sync_gicore.py)

query(sql)       the AI's SQL tool: one SELECT, read-only connection + authorizer, row and time caps
schema_text()    table/column descriptions for the system prompt
dashboard(a, b)  every number the dashboard page shows for a period (YYYY-MM-DD … YYYY-MM-DD)
"""
import os
import re
import sqlite3
import time
from pathlib import Path

DB = Path(os.environ.get("GI_AGG_DB", r"D:\Taxi\gicore\gicore_agg.db"))
MAX_ROWS = 200
MAX_SEC = 3.0
_ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE}


def _auth(action, *_):
    return sqlite3.SQLITE_OK if action in _ALLOWED else sqlite3.SQLITE_DENY


def _conn():
    if not DB.exists():
        raise FileNotFoundError(f"no GI summary yet ({DB}) — run scripts/taxi/gicore/sync_gicore.py")
    cn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    cn.set_authorizer(_auth)
    return cn


def query(sql: str) -> dict:
    sql = (sql or "").strip().rstrip(";").strip()
    if not re.match(r"(?is)^(select|with)\b", sql) or ";" in sql:
        return {"error": "only one SELECT (or WITH … SELECT) statement is allowed"}
    cn = _conn()
    t0 = time.time()
    cn.set_progress_handler(lambda: 1 if time.time() - t0 > MAX_SEC else 0, 20000)
    try:
        cur = cn.execute(sql)
        cols = [d[0] for d in cur.description or []]
        rows = cur.fetchmany(MAX_ROWS + 1)
    except sqlite3.Error as e:
        return {"error": f"SQL error: {e}"}
    finally:
        cn.close()
    out = {"columns": cols, "rows": [[round(v, 2) if isinstance(v, float) else v for v in r] for r in rows[:MAX_ROWS]]}
    if len(rows) > MAX_ROWS:
        out["truncated"] = f"only the first {MAX_ROWS} rows — aggregate more (GROUP BY) or add LIMIT"
    return out


def meta() -> dict:
    try:
        cn = _conn()
    except FileNotFoundError:
        return {}
    try:
        return dict(cn.execute("SELECT key, value FROM meta").fetchall())
    finally:
        cn.close()


SCHEMA_NOTES = {
    "booking_daily": "car bookings per day; branch_company GI01–GI12 or '-'; branch_mode Event/Shop/HQ; order_type normal/fleet; cust_channel = customer source; deposit in baht",
    "booking_cancel_reason": "cancel reasons by booking month",
    "booking_status_now": "booking.status_match today",
    "contract_monthly": "contracts by contract month; mode cash/leasing; finance = normalized finance company ('-' for cash) — ALWAYS group/filter by finance, never finance_company (raw names changed format in May 2026, so year-over-year on raw names is wrong); sums in baht; avg price = sum_price/n_priced",
    "taxi_daily": "EV7 taxi applications per day; status/assessment as in the rule base; channel e.g. 'Facebook - EV7'; source e.g. 'Social - EV7'",
    "interest_daily": "leads per day; interest = test drive / booking interest",
    "testdrive_daily": "test drives per day; cancelled 0/1",
    "lead_follow_monthly": "sales follow-ups; result = outcome text",
    "stock_now": "stock today; status_car Available/Matched/Fleet/Unavailable/Delivered",
    "customers_monthly": "new customers; province '(ไม่ระบุ)' for ~2/3",
    "car_series": "models; price in baht; active 1/0",
}


def schema_text() -> str:
    try:
        cn = _conn()
    except FileNotFoundError as e:
        return f"(GI summary not available: {e})"
    try:
        m = dict(cn.execute("SELECT key, value FROM meta").fetchall())
        # compact on purpose (Thai text costs 2–3× the tokens of English): table · columns · only the notes that matter
        parts = [f"GI Core summary, synced {m.get('synced_at', '?')}, Thai time, aggregates only. Tables (SQLite):"]
        for name, cols in cn.execute("SELECT name, columns FROM table_doc ORDER BY rowid"):
            names = [c.split(" (", 1)[0] for c in cols.splitlines()]
            parts.append(f"- {name}({', '.join(names)})" + (f" — {SCHEMA_NOTES[name]}" if name in SCHEMA_NOTES else ""))
        parts.append("d = 'YYYY-MM-DD', ym = 'YYYY-MM'; month from d = substr(d,1,7). Status/enum values: see the rule base.")
        return "\n".join(parts)
    finally:
        cn.close()


def _one(cn, sql, args=()):
    return cn.execute(sql, args).fetchone()


def _rows(cn, sql, args=()):
    return [list(r) for r in cn.execute(sql, args).fetchall()]


def _kpis(cn, a: str, b: str) -> dict:
    D, M = (a, b), (a[:7], b[:7])
    bk = _one(cn, "SELECT COALESCE(SUM(n),0), COALESCE(SUM(cancelled),0), COALESCE(SUM(deposit),0), "
                  "COALESCE(SUM(CASE WHEN order_type='fleet' THEN n END),0) FROM booking_daily WHERE d BETWEEN ? AND ?", D)
    ct = _one(cn, "SELECT COALESCE(SUM(n),0), COALESCE(SUM(CASE WHEN mode='leasing' THEN n END),0), "
                  "SUM(sum_price)/NULLIF(SUM(n_priced),0) FROM contract_monthly WHERE ym BETWEEN ? AND ?", M)
    tx = _one(cn, "SELECT COALESCE(SUM(n),0), COALESCE(SUM(CASE WHEN status='delivery' THEN n END),0), "
                  "COALESCE(SUM(CASE WHEN status IN ('pre_approve','Approve','wait_match_car','wait_contract','check_slip_delivery','delivery') THEN n END),0) "
                  "FROM taxi_daily WHERE d BETWEEN ? AND ?", D)
    it = _one(cn, "SELECT COALESCE(SUM(n),0) FROM interest_daily WHERE d BETWEEN ? AND ?", D)[0]
    td = _one(cn, "SELECT COALESCE(SUM(n),0) FROM testdrive_daily WHERE cancelled=0 AND d BETWEEN ? AND ?", D)[0]
    return {"bookings": bk[0], "bookings_cancelled": bk[1], "deposit": bk[2], "fleet_bookings": bk[3],
            "contracts": ct[0], "contracts_leasing": ct[1], "avg_price": ct[2],
            "taxi_apps": tx[0], "taxi_delivered": tx[1], "taxi_approved_or_later": tx[2],
            "interests": it, "testdrives": td}


def dashboard(a: str, b: str) -> dict:
    """all dashboard numbers for days a..b (inclusive) · monthly tables use the months that overlap
    kpi_prev = the same numbers for the period of the same length just before (for ▲▼ on the cards)"""
    from datetime import date as _d, timedelta as _td
    cn = _conn()
    ma, mb = a[:7], b[:7]
    D, M = (a, b), (ma, mb)
    da, db = _d.fromisoformat(a), _d.fromisoformat(b)
    pb, pa = da - _td(days=1), da - _td(days=(db - da).days + 1)
    try:
        k = _kpis(cn, a, b)
        st = _one(cn, "SELECT COALESCE(SUM(n),0), COALESCE(SUM(CASE WHEN status_car='Available' THEN n END),0) FROM stock_now")
        k.update(stock_total=st[0], stock_available=st[1])
        lo = _one(cn, "SELECT MIN(d) FROM booking_daily")[0]
        prev = _kpis(cn, pa.isoformat(), pb.isoformat()) if lo and pa.isoformat() >= lo else None
        top = lambda sql, args, k=8: _top(_rows(cn, sql, args), k)
        out = {
            "period": {"from": a, "to": b, "days": (db - da).days + 1},
            "prev_period": {"from": pa.isoformat(), "to": pb.isoformat()} if prev else None,
            "meta": dict(cn.execute("SELECT key, value FROM meta").fetchall()),
            "kpi": k, "kpi_prev": prev,
            "funnel": [["ความสนใจ", k["interests"]], ["ทดลองขับ", k["testdrives"]], ["จอง", k["bookings"]], ["สัญญา", k["contracts"]]],
            "monthly": {
                "months": [], "bookings": [], "cancelled": [], "contracts": [], "taxi_apps": [], "taxi_delivered": [],
            },
            "booking_by_series": top("SELECT series, SUM(n) FROM booking_daily WHERE d BETWEEN ? AND ? GROUP BY 1 ORDER BY 2 DESC", D),
            "taxi_by_status": _rows(cn, "SELECT status, SUM(n) FROM taxi_daily WHERE d BETWEEN ? AND ? GROUP BY 1 ORDER BY 2 DESC", D),
            "taxi_by_channel": top("SELECT channel, SUM(n) FROM taxi_daily WHERE d BETWEEN ? AND ? GROUP BY 1 ORDER BY 2 DESC", D, 6),
            "finance_companies": top("SELECT COALESCE(finance, finance_company), SUM(n) FROM contract_monthly WHERE mode='leasing' AND ym BETWEEN ? AND ? GROUP BY 1 ORDER BY 2 DESC", M, 7),
            "interest_by_channel": top("SELECT channel, SUM(n) FROM interest_daily WHERE d BETWEEN ? AND ? GROUP BY 1 ORDER BY 2 DESC", D, 7),
            "cancel_reasons": top("SELECT reason, SUM(n) FROM booking_cancel_reason WHERE ym BETWEEN ? AND ? GROUP BY 1 ORDER BY 2 DESC", M, 6),
            "stock_by_status": _rows(cn, "SELECT status_car, SUM(n) FROM stock_now GROUP BY 1 ORDER BY 2 DESC"),
            # two-level breakdowns (sunburst) · month × category grids (heatmap) · mix per month (stacked bar)
            "booking_tree": _rows(cn, "SELECT model, series, SUM(n) FROM booking_daily WHERE d BETWEEN ? AND ? GROUP BY 1,2 ORDER BY 1, 3 DESC", D),
            "taxi_assessment": _rows(cn, "SELECT assessment, SUM(n) FROM taxi_daily WHERE d BETWEEN ? AND ? GROUP BY 1 ORDER BY 2 DESC", D),
            "taxi_tree": _rows(cn, "SELECT source, channel, SUM(n) FROM taxi_daily WHERE d BETWEEN ? AND ? GROUP BY 1,2 ORDER BY 1, 3 DESC", D),
            "contract_mode_monthly": _rows(cn, "SELECT ym, mode, SUM(n) FROM contract_monthly WHERE ym BETWEEN ? AND ? GROUP BY 1,2 ORDER BY 1", M),
            "booking_heat": _rows(cn, "SELECT substr(d,1,7), series, SUM(n) FROM booking_daily WHERE d BETWEEN ? AND ? AND series IN "
                                      "(SELECT series FROM booking_daily WHERE d BETWEEN ? AND ? GROUP BY 1 ORDER BY SUM(n) DESC LIMIT 8) GROUP BY 1,2", D + D),
            "interest_heat": _rows(cn, "SELECT substr(d,1,7), channel, SUM(n) FROM interest_daily WHERE d BETWEEN ? AND ? AND channel IN "
                                       "(SELECT channel FROM interest_daily WHERE d BETWEEN ? AND ? GROUP BY 1 ORDER BY SUM(n) DESC LIMIT 7) GROUP BY 1,2", D + D),
        }
        mo = {}
        for ym, n, c in cn.execute("SELECT substr(d,1,7), SUM(n), SUM(cancelled) FROM booking_daily WHERE d BETWEEN ? AND ? GROUP BY 1", D):
            mo.setdefault(ym, {})["b"], mo[ym]["c"] = n, c
        for ym, n in cn.execute("SELECT ym, SUM(n) FROM contract_monthly WHERE ym BETWEEN ? AND ? GROUP BY 1", M):
            mo.setdefault(ym, {})["k"] = n
        for ym, n, dv in cn.execute("SELECT substr(d,1,7), SUM(n), SUM(CASE WHEN status='delivery' THEN n ELSE 0 END) FROM taxi_daily WHERE d BETWEEN ? AND ? GROUP BY 1", D):
            mo.setdefault(ym, {})["t"], mo[ym]["v"] = n, dv
        m = out["monthly"]
        for ym in sorted(mo):
            v = mo[ym]
            m["months"].append(ym)
            for key, k in (("bookings", "b"), ("cancelled", "c"), ("contracts", "k"), ("taxi_apps", "t"), ("taxi_delivered", "v")):
                m[key].append(v.get(k, 0) or 0)
        return out
    finally:
        cn.close()


def _top(rows, k):
    if len(rows) <= k:
        return rows
    return rows[:k - 1] + [[f"รวมที่เหลือ ({len(rows) - k + 1})", sum(r[1] or 0 for r in rows[k - 1:])]]   # not "อื่นๆ" — that is a real channel value


def bounds() -> tuple[str, str]:
    cn = _conn()
    try:
        return _one(cn, "SELECT MIN(d), MAX(d) FROM (SELECT d FROM booking_daily UNION ALL SELECT d FROM taxi_daily)")
    finally:
        cn.close()
