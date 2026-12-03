# -*- coding: utf-8 -*-
"""
ฟังก์ชันกลางของชั้น SILVER / GOLD (ใช้ทุก BU) — ไม่ได้รันเอง · อยู่ที่ 02_code/ssot/ (bronze/migrate มี common.py ของตัวเอง)

  ต่อ 250        target_connect            ยอมเฉพาะฐาน _db1_ (กันเขียนผิดฐาน) · ค่าเดียวกับ bronze
  log            start_log · log
  สถานะ          get_state · save_state · history_start · history_end   (meta.load_state / meta.load_history)
  เขียน          upsert                    ตารางพัก stg → ลบแถว key เดียวกัน → ใส่ใหม่ (ไม่มีแถวซ้ำ)
                 update_cols               อัปเดตเฉพาะบางคอลัมน์ (silver เขียน silver_id · gold เขียน master_id ในตารางเดียวกัน)
                 write_log                 เลขที่ถูกรวม/แยก → gold.id_merge_log
  อ่าน           read_arrays               ผล SELECT ใหญ่ → numpy array

แนวคิด incremental
  ทุกแถวใน raw_<bu>.* มี _run_id = รอบ migrate ที่เขียนแถวนั้น (Phase 1 และ CDC upsert เขียนทั้งแถวใหม่ → _run_id ใหม่)
  ชั้น CLEAN จำ _run_id สูงสุดที่ทำแล้ว → รอบหน้าอ่านเฉพาะ _run_id >= ค่านั้น
  (ใช้ >= เพราะรอบ migrate ที่ยังรันอยู่อาจเขียนแถวเพิ่มด้วย _run_id เดิม · ทำซ้ำได้เพราะ upsert ไม่สร้างแถวซ้ำ)
"""
import json
import os
import socket
import sys
import time
from datetime import datetime

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.dirname(HERE)                                   # D:\SSOT_TEST\02_code (มี ssot/cleanse.py)
if CODE not in sys.path:
    sys.path.insert(0, CODE)

try:
    sys.stdout.reconfigure(encoding="utf-8")
except AttributeError:
    pass

SCHEMA = "silver"           # ชั้น CLEAN + ซ้ำภายในตาราง  (gold = ซ้ำข้ามตาราง + master id)
TARGET_SERVER = os.environ.get("SSOT_TEST_SERVER", "192.168.43.250,18963")
TARGET_DATABASE = os.environ.get("SSOT_TEST_DB", "_db1_3f9c2a7e-8b41-4d6f-9c25-1a7e5c0d2b8f")
ODBC_DRIVER = os.environ.get("ODBC_DRIVER", "ODBC Driver 18 for SQL Server")


def _env(name):
    v = os.environ.get(name, "").strip()
    if not v:
        raise SystemExit(f"ยังไม่ได้ตั้ง env {name}")
    return v


def target_connect():
    """ต่อเครื่อง 250 (env SSOT_TEST_USER / SSOT_TEST_PWD) · ต้อง commit เอง"""
    import pyodbc
    cn = pyodbc.connect(f"DRIVER={{{ODBC_DRIVER}}};SERVER={TARGET_SERVER};DATABASE={TARGET_DATABASE};"
                        f"UID={_env('SSOT_TEST_USER')};PWD={_env('SSOT_TEST_PWD')};TrustServerCertificate=yes;", timeout=60)
    db = cn.cursor().execute("SELECT DB_NAME()").fetchone()[0]
    if db != TARGET_DATABASE:
        cn.close()
        raise SystemExit(f"ต่อได้ฐาน {db} ไม่ใช่ {TARGET_DATABASE} — หยุดเพื่อไม่ให้เขียนผิดฐาน")
    return cn


# ── log ──────────────────────────────────────────────────────────────────────────────
_LOG = None


def start_log(folder, name):
    global _LOG
    d = os.path.join(folder, "logs")
    os.makedirs(d, exist_ok=True)
    _LOG = os.path.join(d, f"{name}_{time.strftime('%Y%m%d_%H%M%S')}.log")
    return _LOG


def log(*msg):
    line = time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(m) for m in msg)
    print(line, flush=True)
    if _LOG:
        with open(_LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def new_run_id():
    return int(datetime.now().strftime("%Y%m%d%H%M%S"))


# ── สถานะ (meta.load_state · 1 แถวต่อ bu + ตาราง) · last_key = [_run_id ของ raw สูงสุดที่ clean แล้ว] ──
def get_state(tc, bu, tbl):
    r = tc.cursor().execute("SELECT status, last_key, rows_loaded, batches FROM meta.load_state WHERE bu = ? AND tbl = ?",
                            bu, tbl).fetchone()
    if r is None:
        return None
    return dict(status=r[0], last_run=(json.loads(r[1])[0] if r[1] else 0) or 0, rows=r[2] or 0, batches=r[3] or 0)


def save_state(tc, bu, tbl, status, last_run, rows, batches, run_id):
    cur = tc.cursor()
    if cur.execute("SELECT 1 FROM meta.load_state WHERE bu = ? AND tbl = ?", bu, tbl).fetchone() is None:
        cur.execute("INSERT INTO meta.load_state (bu, tbl, mode, status, stage) VALUES (?, ?, 'incr', 'running', 'clean')", bu, tbl)
    cur.execute("UPDATE meta.load_state SET status = ?, last_key = ?, rows_loaded = ?, batches = ?, run_id = ?, updated_at = SYSDATETIME()"
                + (", last_ok_at = SYSDATETIME()" if status == "done" else "") + " WHERE bu = ? AND tbl = ?",
                status, json.dumps([int(last_run)]), rows, batches, run_id, bu, tbl)


def history_start(tc, run_id, bu, tbl, since):
    cur = tc.cursor()
    cur.execute("DELETE FROM meta.load_history WHERE run_id = ? AND bu = ? AND tbl = ?", run_id, bu, tbl)
    cur.execute("INSERT INTO meta.load_history (run_id, bu, tbl, mode, status, since, host) VALUES (?, ?, ?, 'clean', 'running', ?, ?)",
                run_id, bu, tbl, f"_run_id>={since}", socket.gethostname()[:64])
    tc.commit()


def history_end(tc, run_id, bu, tbl, status, h, error=None):
    tc.cursor().execute(
        "UPDATE meta.load_history SET status = ?, ended_at = SYSDATETIME(), rows_loaded = ?, batches = ?, read_sec = ?, write_sec = ?, "
        "last_key = ?, checks = ?, error = ? WHERE run_id = ? AND bu = ? AND tbl = ?",
        status, h.get("rows", 0), h.get("batches", 0), round(h.get("read", 0), 1), round(h.get("write", 0), 1),
        json.dumps([h.get("last_run")]) if h.get("last_run") else None,
        json.dumps(h.get("checks"), ensure_ascii=False) if h.get("checks") else None,
        (error or "")[:2000] or None, run_id, bu, tbl)
    tc.commit()


# ── เขียน ────────────────────────────────────────────────────────────────────────────
def upsert(tc, target, key_cols, df, schema=SCHEMA, batch=50_000):
    """เขียน DataFrame ลง <schema>.<target> ไม่ให้มีแถวซ้ำตาม key_cols · ยังไม่ commit
    (ใช้ตารางพักจริงใน stg เพราะ fast_executemany เขียนลง #temp ไม่ได้)"""
    if df is None or len(df) == 0:
        return
    cols = list(df.columns)
    names = ", ".join(f"[{c}]" for c in cols)
    chg = f"stg.[{schema}__{target}__chg]"
    cur = tc.cursor()
    cur.execute(f"IF OBJECT_ID('stg.{schema}__{target}__chg') IS NOT NULL DROP TABLE {chg}")
    cur.execute(f"SELECT TOP 0 {names} INTO {chg} FROM {schema}.[{target}]")
    cur.fast_executemany = True
    rows = [tuple(None if (v is None or v != v) else v for v in r) for r in df.itertuples(index=False, name=None)]
    for i in range(0, len(rows), batch):
        cur.executemany(f"INSERT INTO {chg} ({names}) VALUES ({', '.join('?' * len(cols))})", rows[i:i + batch])
    on = " AND ".join(f"s.[{k}] = t.[{k}]" for k in key_cols)
    cur.execute(f"DELETE t FROM {schema}.[{target}] t WHERE EXISTS (SELECT 1 FROM {chg} s WHERE {on})")
    cur.execute(f"INSERT INTO {schema}.[{target}] ({names}) SELECT {names} FROM {chg}")
    cur.execute(f"DROP TABLE {chg}")


def update_cols(tc, target, key_cols, df, schema, batch=50_000):
    """อัปเดตเฉพาะคอลัมน์ใน df (นอกจาก key) ของ <schema>.<target> · แถวที่ยังไม่มี → เพิ่มใหม่ (คอลัมน์อื่น = NULL/ค่าเริ่มต้น)
    ใช้กับ gold.customer_xref ที่ silver เขียน silver_id และ gold เขียน master_id คนละรอบ · ยังไม่ commit"""
    if df is None or len(df) == 0:
        return
    cols = list(df.columns)
    upd = [c for c in cols if c not in key_cols]
    names = ", ".join(f"[{c}]" for c in cols)
    chg = f"stg.[{schema}__{target}__upd]"
    cur = tc.cursor()
    cur.execute(f"IF OBJECT_ID('stg.{schema}__{target}__upd') IS NOT NULL DROP TABLE {chg}")
    cur.execute(f"SELECT TOP 0 {names} INTO {chg} FROM {schema}.[{target}]")
    cur.fast_executemany = True
    rows = [tuple(None if (v is None or v != v) else v for v in r) for r in df.itertuples(index=False, name=None)]
    for i in range(0, len(rows), batch):
        cur.executemany(f"INSERT INTO {chg} ({names}) VALUES ({', '.join('?' * len(cols))})", rows[i:i + batch])
    on = " AND ".join(f"s.[{k}] = t.[{k}]" for k in key_cols)
    sets = ", ".join(f"t.[{c}] = s.[{c}]" for c in upd) + ", t.updated_at = SYSDATETIME()"
    cur.execute(f"UPDATE t SET {sets} FROM {schema}.[{target}] t JOIN {chg} s ON {on}")
    cur.execute(f"INSERT INTO {schema}.[{target}] ({names}) SELECT {names} FROM {chg} s "
                f"WHERE NOT EXISTS (SELECT 1 FROM {schema}.[{target}] t WHERE {on})")
    cur.execute(f"DROP TABLE {chg}")


def write_log(tc, logdf, level, src_table, run_id):
    """เลขที่ถูกรวม (merge) / แยก (split) จาก identity.stable_ids → gold.id_merge_log · level = silver | gold · ยังไม่ commit"""
    if logdf is None or len(logdf) == 0:
        return
    rows = [(level, src_table, int(r.old_id), int(r.new_id), int(r.rows), r.reason, int(run_id)) for r in logdf.itertuples(index=False)]
    cur = tc.cursor()
    cur.fast_executemany = True
    cur.executemany("INSERT INTO gold.id_merge_log (level, src_table, old_id, new_id, rows_moved, reason, run_id) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)", rows)


def read_arrays(tc, sql, dtypes, params=(), chunk=500_000, say=None):
    """อ่านผล SELECT ใหญ่ ๆ เป็น dict ของ numpy array (คอลัมน์ตัวเลขล้วน) · ทีละ chunk ประหยัดหน่วยความจำ"""
    cur = tc.cursor()
    cur.execute(sql, *params)
    names = [d[0] for d in cur.description]
    parts = {k: [] for k in names}
    total = 0
    while True:
        rows = cur.fetchmany(chunk)
        if not rows:
            break
        arr = np.array(rows, dtype="i8") if rows else None
        for j, k in enumerate(names):
            parts[k].append(arr[:, j].astype(dtypes.get(k, "i8")))
        total += len(rows)
        if say:
            say(f"  อ่านแล้ว {total:,} แถว")
    return {k: (np.concatenate(v) if v else np.empty(0, dtypes.get(k, "i8"))) for k, v in parts.items()}
