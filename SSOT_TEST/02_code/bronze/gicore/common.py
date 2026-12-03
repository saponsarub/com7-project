# -*- coding: utf-8 -*-
"""
ฟังก์ชันที่ทุกขั้นใช้ร่วมกัน (ไม่ได้รันเอง)

  ต่อฐาน      src_connect · target_connect · src_now
  log        start_log · log
  ตาราง       target_columns · raw_count · max_id
  อ่าน/เขียน   read_batch · insert_rows · upsert_rows
  สถานะ       get_state · save_state · history_start · history_end   (meta.load_state / meta.load_history)
"""
import json
import os
import socket
import sys
import time
from datetime import datetime

import config as C

try:
    sys.stdout.reconfigure(encoding="utf-8")       # ภาษาไทยบนจอ Windows
except AttributeError:
    pass


# ══ ต่อฐาน ════════════════════════════════════════════════════════════════════════════════
def _env(name):
    v = os.environ.get(name, "").strip()
    if not v:
        raise SystemExit(f"ยังไม่ได้ตั้ง env {name} — ตั้งด้วย [Environment]::SetEnvironmentVariable('{name}','...','User') แล้วเปิดหน้าต่างใหม่")
    return v


def _null_if_invalid(fn):
    """วันที่ที่ MySQL เก็บได้แต่ไม่ใช่วันจริง (0000-00-00 · เดือน/วัน = 00) → pymysql คืนเป็นข้อความ → ใส่ datetime2 ไม่ได้ (ODBC 22018)
    แปลงเป็น NULL แทน"""
    def conv(v):
        r = fn(v)
        return None if isinstance(r, (str, bytes, bytearray)) else r
    return conv


def src_connect():
    """ต่อ GI Core (MySQL) แบบอ่านอย่างเดียว"""
    import pymysql
    from pymysql.constants import FIELD_TYPE
    from pymysql.converters import conversions, convert_date, convert_datetime
    conv = dict(conversions)
    conv[FIELD_TYPE.DATETIME] = conv[FIELD_TYPE.TIMESTAMP] = _null_if_invalid(convert_datetime)
    conv[FIELD_TYPE.DATE] = _null_if_invalid(convert_date)
    return pymysql.connect(host=C.SRC_HOST, port=C.SRC_PORT, user=_env(C.SRC_USER_ENV), password=_env(C.SRC_PWD_ENV),
                           database=C.SRC_DATABASE, charset="utf8mb4", ssl={"ssl": {}},
                           connect_timeout=30, read_timeout=900, conv=conv)


def target_connect():
    """ต่อเครื่อง 250 — ยอมเฉพาะฐาน TARGET_DATABASE (กันเขียนผิดฐาน) · ต้อง commit เอง"""
    import pyodbc
    pyodbc.pooling = False                     # ไม่ใช้ connection pool → ปิด connection แล้ว session (และล็อกรายตาราง) หลุดทันที
    cn = pyodbc.connect(f"DRIVER={{{C.ODBC_DRIVER}}};SERVER={C.TARGET_SERVER};DATABASE={C.TARGET_DATABASE};"
                        f"UID={_env(C.TARGET_USER_ENV)};PWD={_env(C.TARGET_PWD_ENV)};TrustServerCertificate=yes;", timeout=60)
    db = cn.cursor().execute("SELECT DB_NAME()").fetchone()[0]
    if db != C.TARGET_DATABASE:
        cn.close()
        raise SystemExit(f"ต่อได้ฐาน {db} ไม่ใช่ {C.TARGET_DATABASE} — หยุดเพื่อไม่ให้เขียนผิดฐาน")
    return cn


def src_now(src):
    """เวลาปัจจุบันของเครื่อง GI Core (เขตเวลาเดียวกับข้อมูลใน GI Core) → ใช้เป็นจุดเริ่มของรอบ CDC ถัดไป"""
    with src.cursor() as c:
        c.execute("SELECT NOW()")
        return c.fetchone()[0]


# ══ log ═════════════════════════════════════════════════════════════════════════════════
_LOG = None


def start_log(name):
    """เปิดไฟล์ log ใหม่ → logs/<name>_<วันเวลา>.log"""
    global _LOG
    os.makedirs(C.LOG_DIR, exist_ok=True)
    _LOG = os.path.join(C.LOG_DIR, f"{name}_{time.strftime('%Y%m%d_%H%M%S')}.log")
    return _LOG


def log(*msg):
    """พิมพ์ลงจอ + ต่อท้ายไฟล์ log"""
    line = time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(m) for m in msg)
    print(line, flush=True)
    if _LOG:
        with open(_LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def new_run_id():
    """เลขรอบ = เวลาเริ่ม yyyymmddhhmmss · เขียนลง _run_id ของทุกแถว และ meta.load_history"""
    return int(datetime.now().strftime("%Y%m%d%H%M%S"))


# ══ ตารางปลายทาง ══════════════════════════════════════════════════════════════════════════
def target_columns(tc, table):
    """คอลัมน์ข้อมูลของตาราง raw_gicore.<table> (ไม่รวม _run_id / _ingest_time) = คอลัมน์ที่จะ SELECT จาก GI Core"""
    rows = tc.cursor().execute(
        "SELECT c.name FROM sys.columns c WHERE c.object_id = OBJECT_ID(?) AND c.name NOT IN ('_run_id', '_ingest_time') "
        "ORDER BY c.column_id", f"{C.TARGET_SCHEMA}.{table}").fetchall()
    if not rows:
        raise SystemExit(f"ไม่มีตาราง {C.TARGET_SCHEMA}.{table} บนเครื่อง 250 — รัน step2_create_tables.py ก่อน")
    return [r[0] for r in rows]


def raw_count(tc, table):
    """จำนวนแถวในตาราง raw (นับเร็วจาก sys.partitions)"""
    return tc.cursor().execute("SELECT SUM(rows) FROM sys.partitions WHERE object_id = OBJECT_ID(?) AND index_id IN (0, 1)",
                               f"{C.TARGET_SCHEMA}.{table}").fetchone()[0] or 0


def max_id(tc, table, key):
    """id สูงสุดที่มีในตาราง raw (0 = ว่าง)"""
    return tc.cursor().execute(f"SELECT ISNULL(MAX([{key}]), 0) FROM {C.TARGET_SCHEMA}.[{table}]").fetchone()[0]


# ══ อ่าน GI Core / เขียน 250 ═════════════════════════════════════════════════════════════════
def read_batch(src, table, cols, where, params, order_by):
    """SELECT <คอลัมน์ระบุชื่อ> FROM <table> WHERE ... ORDER BY ... LIMIT BATCH_ROWS → list ของแถว (ไม่มี SELECT *)"""
    sel = ", ".join(f"`{c}`" for c in cols)
    sql = f"SELECT {sel} FROM `{table}` WHERE {where} ORDER BY {order_by} LIMIT {C.BATCH_ROWS}"
    with src.cursor() as c:
        c.execute(sql, params)
        return c.fetchall()


def _insert_sql(target, cols):
    names = ", ".join(f"[{c}]" for c in cols) + ", [_run_id]"
    return f"INSERT INTO {target} ({names}) VALUES ({', '.join('?' * (len(cols) + 1))})"


def insert_rows(tc, table, cols, rows, run_id):
    """เพิ่มแถวลง raw_gicore.<table> ทั้งก้อน (fast_executemany) · ยังไม่ commit"""
    cur = tc.cursor()
    cur.fast_executemany = True
    cur.executemany(_insert_sql(f"{C.TARGET_SCHEMA}.[{table}]", cols), [tuple(r) + (run_id,) for r in rows])


def upsert_rows(tc, table, cols, key, rows, run_id):
    """แถวที่อาจมีอยู่แล้ว: ใส่ลงตารางพัก stg.<bu>__<table>__chg → ลบแถว id เดียวกันใน raw → ใส่ใหม่ (ไม่มีแถวซ้ำ) · ยังไม่ commit
    (ใช้ตารางจริงใน stg ไม่ใช่ #temp เพราะ fast_executemany เขียนลง #temp ไม่ได้ — ODBC error HY090)"""
    names = ", ".join(f"[{c}]" for c in cols) + ", [_run_id]"
    raw = f"{C.TARGET_SCHEMA}.[{table}]"
    chg = f"stg.[{C.BU}__{table}__chg]"
    cur = tc.cursor()
    cur.execute(f"IF OBJECT_ID('stg.{C.BU}__{table}__chg') IS NOT NULL DROP TABLE {chg}")
    cur.execute(f"SELECT TOP 0 {names} INTO {chg} FROM {raw}")
    cur.fast_executemany = True
    cur.executemany(_insert_sql(chg, cols), [tuple(r) + (run_id,) for r in rows])
    cur.execute(f"DELETE r FROM {raw} r WHERE EXISTS (SELECT 1 FROM {chg} s WHERE s.[{key}] = r.[{key}])")
    cur.execute(f"INSERT INTO {raw} ({names}) SELECT {names} FROM {chg}")
    cur.execute(f"DROP TABLE {chg}")


# ══ สถานะ (meta.load_state · 1 แถวต่อตาราง) ═════════════════════════════════════════════════
# mode    full = Phase 1 (migrate ครั้งแรก) · incr = Phase 2 (CDC)
# status  running = Phase 1 ยังไม่ครบ (รอบหน้าทำต่อ) · done = ครบแล้ว · failed = รอบล่าสุดพัง
# last_key  id สุดท้ายที่โหลดแล้ว เช่น "[151233]"  ·  watermark  เวลา GI Core ตอนเริ่มรอบล่าสุด → CDC รอบหน้าอ่านตั้งแต่ watermark − overlap
def get_state(tc, table):
    r = tc.cursor().execute("SELECT mode, status, last_key, watermark, rows_loaded, batches FROM meta.load_state "
                            "WHERE bu = ? AND tbl = ?", C.BU, table).fetchone()
    if r is None:
        return None
    last = json.loads(r[2])[0] if r[2] else 0
    wm = datetime.fromisoformat(r[3]) if r[3] else None
    return dict(mode=r[0], status=r[1], last_id=last or 0, watermark=wm, rows=r[4], batches=r[5])


def save_state(tc, table, **kv):
    """อัปเดตแถวสถานะ (สร้างใหม่ถ้ายังไม่มี) · ยังไม่ commit — commit พร้อมแถวข้อมูล
    เช่น save_state(tc, "members", last_id=151233, rows=150000, status="running")"""
    m = dict(kv)
    if "last_id" in m:
        m["last_key"] = json.dumps([m.pop("last_id")])
    if "watermark" in m and m["watermark"] is not None:
        m["watermark"] = m["watermark"].isoformat(timespec="seconds")
    if "rows" in m:
        m["rows_loaded"] = m.pop("rows")
    cur = tc.cursor()
    if cur.execute("SELECT 1 FROM meta.load_state WHERE bu = ? AND tbl = ?", C.BU, table).fetchone() is None:
        cur.execute("INSERT INTO meta.load_state (bu, tbl, mode, status, stage) VALUES (?, ?, 'full', 'running', 'raw')", C.BU, table)
    sets = ", ".join(f"{k} = ?" for k in m) + ", updated_at = SYSDATETIME()"
    if m.get("status") == "done":
        sets += ", last_ok_at = SYSDATETIME()"
    cur.execute(f"UPDATE meta.load_state SET {sets} WHERE bu = ? AND tbl = ?", *m.values(), C.BU, table)


# ══ ประวัติ (meta.load_history · 1 แถวต่อรอบต่อตาราง) ══════════════════════════════════════
def history_start(tc, run_id, table, mode, since=None):
    cur = tc.cursor()
    cur.execute("DELETE FROM meta.load_history WHERE run_id = ? AND bu = ? AND tbl = ?", run_id, C.BU, table)
    cur.execute("INSERT INTO meta.load_history (run_id, bu, tbl, mode, status, since, host) VALUES (?, ?, ?, ?, 'running', ?, ?)",
                run_id, C.BU, table, mode, since.isoformat(timespec="seconds") if since else None, socket.gethostname()[:64])
    tc.commit()


def history_end(tc, run_id, table, status, h, error=None):
    """status: done (ครบ) · partial (หยุดตาม max rows · รอบหน้าทำต่อ) · failed · h = ตัวนับของรอบ"""
    tc.cursor().execute(
        "UPDATE meta.load_history SET status = ?, ended_at = SYSDATETIME(), rows_loaded = ?, batches = ?, read_sec = ?, "
        "write_sec = ?, last_key = ?, raw_rows = ?, error = ? WHERE run_id = ? AND bu = ? AND tbl = ?",
        status, h.get("rows", 0), h.get("batches", 0), round(h.get("read", 0), 1), round(h.get("write", 0), 1),
        json.dumps([h.get("last_id")]) if h.get("last_id") else None, raw_count(tc, table),
        (error or "")[:2000] or None, run_id, C.BU, table)
    tc.commit()


# ══ ล็อกรายตาราง (กันรันซ้อน) ═══════════════════════════════════════════════════════════
# รอบ 2 รอบโหลดตารางเดียวกันพร้อมกัน → ต่างคนต่างเริ่มจาก id ล่าสุดเดียวกัน → แถวซ้ำ (เคยเกิด 24 พ.ย. 2026: ซ้ำ 2M แถว)
# ใช้ application lock ของ SQL Server ผูกกับ session · process ตาย/ปิดหน้าต่าง → ล็อกหลุดเอง ไม่ค้าง
def lock_table(tc, table):
    """True = ได้ล็อก · False = มีรอบอื่นกำลังโหลดตารางนี้อยู่"""
    r = tc.cursor().execute("DECLARE @r int; EXEC @r = sp_getapplock @Resource = ?, @LockMode = 'Exclusive', "
                            "@LockOwner = 'Session', @LockTimeout = 0; SELECT @r", f"bronze:{C.BU}:{table}").fetchone()[0]
    return r >= 0


def unlock_table(tc, table):
    try:
        tc.cursor().execute("EXEC sp_releaseapplock @Resource = ?, @LockOwner = 'Session'", f"bronze:{C.BU}:{table}")
    except Exception:
        pass                                   # connection ใหม่ (reconnect) ไม่ได้ถือล็อก — ล็อกเดิมหลุดไปพร้อม session เก่าแล้ว
