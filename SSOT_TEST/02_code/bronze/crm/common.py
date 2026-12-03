# -*- coding: utf-8 -*-
"""
ฟังก์ชันที่ไฟล์อื่นในโฟลเดอร์นี้ใช้ร่วมกัน (ไฟล์นี้ไม่ได้รันเอง)

- ต่อฐาน:       crm_connect, target_connect, crm_now
- log:          start_log, log, new_run_id
- ตารางปลายทาง: target_columns, raw_count, max_id
- อ่าน/เขียน:   read_batch, insert_rows, upsert_rows
- สถานะ:        get_state, save_state, history_start, history_end
- ล็อก:         lock_table, unlock_table
"""
import json
import os
import socket
import sys
import time
from datetime import datetime

import config as C

try:
    sys.stdout.reconfigure(encoding="utf-8")  # ให้หน้าจอ Windows แสดงภาษาไทยได้
except AttributeError:
    pass


# ---------- ต่อฐานข้อมูล ----------

def _env(name):
    value = os.environ.get(name, "").strip()
    if not value:
        raise SystemExit(f"ยังไม่ได้ตั้ง env {name} — ตั้งด้วย [Environment]::SetEnvironmentVariable('{name}','...','User') "
                         "แล้วเปิดหน้าต่างใหม่")
    return value


def _null_if_invalid(convert):
    """วันที่ผิดใน MySQL (เช่น 0000-00-00) จะกลับมาเป็นข้อความ ใส่ลง SQL Server ไม่ได้ จึงเปลี่ยนเป็น NULL"""
    def wrapper(value):
        result = convert(value)
        if isinstance(result, (str, bytes, bytearray)):
            return None
        return result
    return wrapper


def crm_connect():
    """ต่อ CRM (อ่านอย่างเดียว)"""
    import pymysql
    from pymysql.constants import FIELD_TYPE
    from pymysql.converters import conversions, convert_date, convert_datetime

    converters = dict(conversions)
    converters[FIELD_TYPE.DATETIME] = _null_if_invalid(convert_datetime)
    converters[FIELD_TYPE.TIMESTAMP] = converters[FIELD_TYPE.DATETIME]
    converters[FIELD_TYPE.DATE] = _null_if_invalid(convert_date)
    return pymysql.connect(
        host=C.CRM_HOST, port=C.CRM_PORT,
        user=_env(C.CRM_USER_ENV), password=_env(C.CRM_PWD_ENV),
        database=C.CRM_DATABASE, charset="utf8mb4", ssl={"ssl": {}},
        connect_timeout=30, read_timeout=900, conv=converters,
    )


def target_connect():
    """ต่อเครื่อง 250 และเช็กว่าเป็นฐานที่ถูก (กันเขียนผิดฐาน) ต้อง commit เอง"""
    import pyodbc
    pyodbc.pooling = False  # ปิด connection แล้ว session และล็อกหลุดทันที
    conn = pyodbc.connect(
        f"DRIVER={{{C.ODBC_DRIVER}}};SERVER={C.TARGET_SERVER};DATABASE={C.TARGET_DATABASE};"
        f"UID={_env(C.TARGET_USER_ENV)};PWD={_env(C.TARGET_PWD_ENV)};TrustServerCertificate=yes;",
        timeout=60,
    )
    db_name = conn.cursor().execute("SELECT DB_NAME()").fetchone()[0]
    if db_name != C.TARGET_DATABASE:
        conn.close()
        raise SystemExit(f"ต่อได้ฐาน {db_name} ไม่ใช่ {C.TARGET_DATABASE} — หยุดเพื่อไม่ให้เขียนผิดฐาน")
    return conn


def crm_now(crm):
    """เวลาปัจจุบันของเครื่อง CRM ใช้เป็นจุดเริ่มของรอบถัดไป"""
    with crm.cursor() as cur:
        cur.execute("SELECT NOW()")
        return cur.fetchone()[0]


# ---------- log ----------

_LOG = None


def start_log(name):
    """เริ่มไฟล์ log ใหม่ที่ logs/<name>_<วันเวลา>.log"""
    global _LOG
    os.makedirs(C.LOG_DIR, exist_ok=True)
    _LOG = os.path.join(C.LOG_DIR, f"{name}_{time.strftime('%Y%m%d_%H%M%S')}.log")
    return _LOG


def log(*msg):
    """พิมพ์ข้อความขึ้นจอ และเขียนต่อท้ายไฟล์ log"""
    line = time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(m) for m in msg)
    print(line, flush=True)
    if _LOG:
        with open(_LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def new_run_id():
    """เลขรอบ = เวลาที่เริ่ม (yyyymmddhhmmss)"""
    return int(datetime.now().strftime("%Y%m%d%H%M%S"))


# ---------- ตารางปลายทาง ----------

def target_columns(tc, table):
    """รายชื่อคอลัมน์ของ raw_crm.<table> (ไม่รวม _run_id, _ingest_time) ใช้เป็นคอลัมน์ที่ดึงจาก CRM"""
    rows = tc.cursor().execute(
        "SELECT c.name FROM sys.columns c WHERE c.object_id = OBJECT_ID(?) AND c.name NOT IN ('_run_id', '_ingest_time') "
        "ORDER BY c.column_id",
        f"{C.TARGET_SCHEMA}.{table}",
    ).fetchall()
    if not rows:
        raise SystemExit(f"ไม่มีตาราง {C.TARGET_SCHEMA}.{table} บนเครื่อง 250 — รัน step2_create_tables.py ก่อน")
    return [r[0] for r in rows]


def raw_count(tc, table):
    """จำนวนแถวในตาราง raw (นับจาก sys.partitions เร็วกว่า COUNT)"""
    count = tc.cursor().execute(
        "SELECT SUM(rows) FROM sys.partitions WHERE object_id = OBJECT_ID(?) AND index_id IN (0, 1)",
        f"{C.TARGET_SCHEMA}.{table}",
    ).fetchone()[0]
    return count or 0


def max_id(tc, table, key):
    """id สูงสุดในตาราง raw (ตารางว่าง = 0)"""
    return tc.cursor().execute(f"SELECT ISNULL(MAX([{key}]), 0) FROM {C.TARGET_SCHEMA}.[{table}]").fetchone()[0]


# ---------- อ่าน CRM / เขียนเครื่อง 250 ----------

def read_batch(crm, table, cols, where, params, order_by):
    """อ่านจาก CRM ทีละ BATCH_ROWS แถว ระบุชื่อคอลัมน์ทุกครั้ง (ไม่ใช้ SELECT *)"""
    col_list = ", ".join(f"`{c}`" for c in cols)
    sql = f"SELECT {col_list} FROM `{table}` WHERE {where} ORDER BY {order_by} LIMIT {C.BATCH_ROWS}"
    with crm.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def _insert_sql(target, cols):
    col_list = ", ".join(f"[{c}]" for c in cols) + ", [_run_id]"
    marks = ", ".join("?" * (len(cols) + 1))
    return f"INSERT INTO {target} ({col_list}) VALUES ({marks})"


def insert_rows(tc, table, cols, rows, run_id):
    """เพิ่มแถวใหม่ลง raw_crm.<table> ทีเดียวทั้งก้อน (ยังไม่ commit)"""
    cur = tc.cursor()
    cur.fast_executemany = True
    data = [tuple(r) + (run_id,) for r in rows]
    cur.executemany(_insert_sql(f"{C.TARGET_SCHEMA}.[{table}]", cols), data)


def upsert_rows(tc, table, cols, key, rows, run_id):
    """แถวที่อาจมีอยู่แล้ว: ลบแถว id เดียวกันออกก่อน แล้วใส่ใหม่ (ยังไม่ commit)

    พักข้อมูลในตาราง stg.<bu>__<table>__chg ก่อน
    ใช้ตารางจริงแทน #temp เพราะ fast_executemany เขียนลง #temp ไม่ได้
    """
    col_list = ", ".join(f"[{c}]" for c in cols) + ", [_run_id]"
    raw = f"{C.TARGET_SCHEMA}.[{table}]"
    stage = f"stg.[{C.BU}__{table}__chg]"
    cur = tc.cursor()
    cur.execute(f"IF OBJECT_ID('stg.{C.BU}__{table}__chg') IS NOT NULL DROP TABLE {stage}")
    cur.execute(f"SELECT TOP 0 {col_list} INTO {stage} FROM {raw}")
    cur.fast_executemany = True
    data = [tuple(r) + (run_id,) for r in rows]
    cur.executemany(_insert_sql(stage, cols), data)
    cur.execute(f"DELETE r FROM {raw} r WHERE EXISTS (SELECT 1 FROM {stage} s WHERE s.[{key}] = r.[{key}])")
    cur.execute(f"INSERT INTO {raw} ({col_list}) SELECT {col_list} FROM {stage}")
    cur.execute(f"DROP TABLE {stage}")


# ---------- สถานะ (meta.load_state 1 แถวต่อตาราง) ----------
# mode:      full = โหลดครั้งแรก, incr = ดึงเฉพาะที่เปลี่ยน
# status:    running = โหลดครั้งแรกยังไม่ครบ, done = ครบแล้ว, failed = รอบล่าสุดล้ม
# last_key:  id สุดท้ายที่โหลดแล้ว เช่น "[151233]"
# watermark: เวลา CRM ตอนเริ่มรอบล่าสุด รอบหน้าจะอ่านตั้งแต่เวลานี้ลบ overlap_days

def get_state(tc, table):
    row = tc.cursor().execute(
        "SELECT mode, status, last_key, watermark, rows_loaded, batches FROM meta.load_state WHERE bu = ? AND tbl = ?",
        C.BU, table,
    ).fetchone()
    if row is None:
        return None
    mode, status, last_key, watermark, rows, batches = row
    last_id = json.loads(last_key)[0] if last_key else 0
    watermark = datetime.fromisoformat(watermark) if watermark else None
    return dict(mode=mode, status=status, last_id=last_id or 0, watermark=watermark, rows=rows, batches=batches)


def save_state(tc, table, **values):
    """อัปเดตสถานะของตาราง (ยังไม่มีแถวก็สร้างให้) ยังไม่ commit
    เช่น save_state(tc, "members", last_id=151233, rows=150000, status="running")"""
    values = dict(values)
    if "last_id" in values:
        values["last_key"] = json.dumps([values.pop("last_id")])
    if values.get("watermark") is not None:
        values["watermark"] = values["watermark"].isoformat(timespec="seconds")
    if "rows" in values:
        values["rows_loaded"] = values.pop("rows")

    cur = tc.cursor()
    exists = cur.execute("SELECT 1 FROM meta.load_state WHERE bu = ? AND tbl = ?", C.BU, table).fetchone()
    if exists is None:
        cur.execute("INSERT INTO meta.load_state (bu, tbl, mode, status, stage) VALUES (?, ?, 'full', 'running', 'raw')",
                    C.BU, table)

    set_sql = ", ".join(f"{k} = ?" for k in values) + ", updated_at = SYSDATETIME()"
    if values.get("status") == "done":
        set_sql += ", last_ok_at = SYSDATETIME()"
    cur.execute(f"UPDATE meta.load_state SET {set_sql} WHERE bu = ? AND tbl = ?", *values.values(), C.BU, table)


# ---------- ประวัติ (meta.load_history 1 แถวต่อรอบต่อตาราง) ----------

def history_start(tc, run_id, table, mode, since=None):
    cur = tc.cursor()
    cur.execute("DELETE FROM meta.load_history WHERE run_id = ? AND bu = ? AND tbl = ?", run_id, C.BU, table)
    since_text = since.isoformat(timespec="seconds") if since else None
    cur.execute(
        "INSERT INTO meta.load_history (run_id, bu, tbl, mode, status, since, host) VALUES (?, ?, ?, ?, 'running', ?, ?)",
        run_id, C.BU, table, mode, since_text, socket.gethostname()[:64],
    )
    tc.commit()


def history_end(tc, run_id, table, status, h, error=None):
    """status: done, partial (หยุดเพราะครบจำนวนแถวที่กำหนด) หรือ failed  ·  h = ตัวนับของรอบ"""
    last_key = json.dumps([h.get("last_id")]) if h.get("last_id") else None
    error_text = (error or "")[:2000] or None
    tc.cursor().execute(
        "UPDATE meta.load_history SET status = ?, ended_at = SYSDATETIME(), rows_loaded = ?, batches = ?, read_sec = ?, "
        "write_sec = ?, last_key = ?, raw_rows = ?, error = ? WHERE run_id = ? AND bu = ? AND tbl = ?",
        status, h.get("rows", 0), h.get("batches", 0), round(h.get("read", 0), 1), round(h.get("write", 0), 1),
        last_key, raw_count(tc, table), error_text, run_id, C.BU, table,
    )
    tc.commit()


# ---------- ล็อกรายตาราง (กันสองรอบโหลดตารางเดียวกันพร้อมกันจนแถวซ้ำ) ----------
# ใช้ application lock ของ SQL Server ผูกกับ session ถ้าโปรแกรมปิดไป ล็อกจะหลุดเอง

def lock_table(tc, table):
    """คืน True ถ้าได้ล็อก, False ถ้ามีรอบอื่นกำลังโหลดตารางนี้อยู่"""
    result = tc.cursor().execute(
        "DECLARE @r int; EXEC @r = sp_getapplock @Resource = ?, @LockMode = 'Exclusive', "
        "@LockOwner = 'Session', @LockTimeout = 0; SELECT @r",
        f"bronze:{C.BU}:{table}",
    ).fetchone()[0]
    return result >= 0


def unlock_table(tc, table):
    try:
        tc.cursor().execute("EXEC sp_releaseapplock @Resource = ?, @LockOwner = 'Session'", f"bronze:{C.BU}:{table}")
    except Exception:
        pass  # connection ใหม่ไม่ได้ถือล็อก ล็อกเดิมหลุดไปพร้อม session เก่าแล้ว
