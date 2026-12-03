# -*- coding: utf-8 -*-
"""
UFUND ใบสมัคร (ITOS) → CSV → [Public-Zone].Operation.Ufund_App บนเครื่อง 250 · 1 แถวต่อ 1 application_id (26 พ.ย. 2026)
นำเข้าแบบเดียวกับตอนทำ district (scripts/geo/thai_admin_dim.py): CSV utf-8-sig + ไฟล์ .sql (CREATE TABLE + BULK INSERT CODEPAGE 65001)

    python load_ufund_app.py --dry-run                  อ่าน 1 เดือน (ค่าเริ่ม 2026-10) วัดเวลา + ตรวจไม่เบิ้ล · ไม่เขียนอะไร
    python load_ufund_app.py --dry-run --month 2025-03
    python load_ufund_app.py                            ดึงทุกเดือน → _out\\ufund_app.csv + _out\\ufund_app_import.sql (ทำต่อจากเดือนที่เสร็จได้)
    python load_ufund_app.py --restart                  ลบ CSV เดิมแล้วดึงใหม่ทั้งหมด
    python load_ufund_app.py --load                     (ทางเลือก) นำ CSV ขึ้น 250 จากเครื่องนี้ทีละ 50,000 แถว แทน BULK INSERT

query: ufund_app.sql (query ของทีม UFUND ที่แก้ให้ไม่เบิ้ลแล้ว · ดูป้าย [แก้ n] ในไฟล์) · สคริปต์ใช้ไฟล์นี้ตรง ๆ + เติมเงื่อนไขเดือน
คอลัมน์ข้อมูลส่วนตัวเป็น 'xx' ตามต้นฉบับ (ผู้ใช้เลือกคงไว้ 26 พ.ย. 2026) · ไม่มีชื่อ/เลขบัตร/เบอร์จริง → CSV ไม่มี PII

กันค้าง
  - ทั้ง query ส่งไปรันบนเครื่อง ITOS ด้วย OPENQUERY · กลับมาแค่ผลลัพธ์
  - ทีละเดือนตาม DOCUMENT_DATE · CTE track / เบอร์ กรองเฉพาะใบในเดือนนั้น · พัก 1s ระหว่างเดือน
  - INTERFACE_QUOTATIONS ไม่มี index → [แก้ 2] ใช้ group by (~1 นาที/รอบ) · row_number / กรองด้วย in (...) เกิน 10 นาที
  - ทุกเดือนตรวจ: แถว = application_id ไม่ซ้ำ (และไม่ซ้ำข้ามเดือน) · ถ้าเบิ้ลหยุดทันที ไม่เขียน
ต้นทาง K2 (profile k2) → linked server ILOAN_DATASOURCE · อ่านอย่างเดียว · ห้าม NOLOCK
"""
import argparse
import csv
import datetime as dt
import decimal
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(os.path.dirname(HERE), "02_code")          # D:\SSOT_TEST\02_code (db.py · ssot)
sys.path[:0] = [CODE]
sys.stdout.reconfigure(encoding="utf-8")

import db  # noqa: E402
from ssot.layer_common import log, start_log, target_connect  # noqa: E402

DB, SCHEMA, TABLE = "[Public-Zone]", "Operation", "Ufund_App"
FINAL, LOAD = f"{DB}.{SCHEMA}.{TABLE}", f"{DB}.{SCHEMA}.{TABLE}_load"
LS = "[ILOAN_DATASOURCE]"
PAUSE = 1.0
SQL_FILE = os.path.join(HERE, "ufund_app.sql")
OUT = os.path.join(HERE, "_out")
CSV_FILE = os.path.join(OUT, "ufund_app.csv")
DONE_FILE = os.path.join(OUT, "ufund_app.done.json")        # เดือนที่เขียนลง CSV แล้ว + ชนิดคอลัมน์
IMPORT_SQL = os.path.join(OUT, "ufund_app_import.sql")


def remote(sql):
    """ห่อด้วย OPENQUERY · ตัดคอมเมนต์ (ภาษาไทยในสตริง varchar เพี้ยน + ประหยัดเพดาน 8KB)"""
    sql = "\n".join(re.sub(r"--.*$", "", ln).rstrip() for ln in sql.splitlines())
    sql = "\n".join(ln for ln in sql.splitlines() if ln.strip())
    if len(sql) > 7500:
        raise SystemExit(f"query ยาว {len(sql)} ตัวอักษร เกินเพดาน OPENQUERY")
    return f"SELECT * FROM OPENQUERY({LS}, '{sql.replace(chr(39), chr(39) * 2)}')"


def month_sql(cond):
    """ufund_app.sql → query ของ 1 ก้อน · รันบนเครื่อง ITOS (ชื่อ 3 ส่วน)"""
    s = open(SQL_FILE, encoding="utf-8").read()
    s = s.replace("[ILOAN_DATASOURCE].[ILOAN_DATASOURCE].[dbo].", "[ILOAN_DATASOURCE].[dbo].")
    apps = f"(select x.application_id from [ILOAN_DATASOURCE].[dbo].[R_APPLICATION] x where {cond('x')})"
    cust = f"(select x.customer_id from [ILOAN_DATASOURCE].[dbo].[R_APPLICATION] x where {cond('x')})"
    rep = [("where a.[status] = 'R'", f"where a.[status] = 'R' and a.application_id in {apps}"),
           ("where a.[status] in ('C1', 'C2')", f"where a.[status] in ('C1', 'C2') and a.application_id in {apps}"),
           ("where m.phone_no_type_id = 'P02' and m.active = 1", f"where m.phone_no_type_id = 'P02' and m.active = 1 and m.customer_id in {cust}")]
    for old, new in rep:
        if s.count(old) != 1:
            raise SystemExit(f"หา '{old}' ใน ufund_app.sql ไม่เจอ (หรือเจอมากกว่า 1) — ไฟล์ถูกแก้? หยุด")
        s = s.replace(old, new)
    return remote(s.rstrip() + f"\nwhere {cond('appin')}")


def month_cond(a, b):
    return lambda t: f"{t}.DOCUMENT_DATE >= '{a:%Y-%m-%d}' and {t}.DOCUMENT_DATE < '{b:%Y-%m-%d}'"


def null_cond(t):
    return f"{t}.DOCUMENT_DATE is null"


def sql_type(d):
    """คอลัมน์จาก cursor.description → ชนิดบน 250"""
    _, tp, _, size, prec, scale, _ = d
    if tp is str:
        return f"nvarchar({size})" if size and 0 < size <= 4000 else "nvarchar(max)"
    if tp is int:
        return "bigint" if (prec or 0) > 10 else "int"
    if tp is decimal.Decimal:
        return f"decimal({prec},{scale})"
    if tp is dt.datetime:
        return "datetime2"
    if tp is dt.date:
        return "date"
    if tp is bool:
        return "bit"
    if tp is float:
        return "float"
    return "nvarchar(max)"


def fetch(kc, cond):
    cur = kc.cursor()
    cur.execute(month_sql(cond))
    desc = cur.description
    rows = [tuple(r) for r in cur.fetchall()]
    ids = [r[0] for r in rows]
    if len(ids) != len(set(ids)):
        raise SystemExit(f"เบิ้ล: {len(ids):,} แถว แต่ application_id ไม่ซ้ำ {len(set(ids)):,} — หยุด ไม่เขียน")
    return desc, rows


def months(kc):
    lo, hi, n, nnull = kc.cursor().execute(remote(
        "select min(DOCUMENT_DATE), max(DOCUMENT_DATE), count_big(*), sum(case when DOCUMENT_DATE is null then 1 else 0 end) "
        "from [ILOAN_DATASOURCE].[dbo].[R_APPLICATION]")).fetchone()
    out, m, end = [], dt.date(lo.year, lo.month, 1), (hi.date() if isinstance(hi, dt.datetime) else hi)
    while m <= end:
        nx = dt.date(m.year + (m.month == 12), m.month % 12 + 1, 1)
        out.append((m, nx))
        m = nx
    return out, int(n), int(nnull or 0), lo, hi


def cell(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, dt.datetime):
        return v.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    if isinstance(v, dt.date):
        return v.strftime("%Y-%m-%d")
    return v


def ddl(cols, table):
    body = ",\n    ".join(f"[{c}] {t}" + (" NOT NULL" if i == 0 else " NULL") for i, (c, t) in enumerate(cols))
    return f"CREATE TABLE {table} (\n    {body},\n    PRIMARY KEY ([{cols[0][0]}])\n);"


def write_import_sql(cols, n):
    with open(IMPORT_SQL, "w", encoding="utf-8") as f:
        f.write(f"""-- นำเข้า ufund_app.csv → {FINAL} บนเครื่อง 250 ({n:,} แถว · สร้างโดย load_ufund_app.py {dt.datetime.now():%Y-%m-%d %H:%M})
-- แบบเดียวกับ dim_province / dim_district: BULK INSERT ต้องระบุ CODEPAGE='65001' ไม่งั้นภาษาไทยเพี้ยน
-- ไฟล์ CSV ต้องอยู่ในที่ที่ SQL Server เครื่อง 250 อ่านได้ (เช่น ก๊อปไปไว้บนเครื่อง 250 แล้วแก้ path ด้านล่าง)
USE [Public-Zone];
GO
IF SCHEMA_ID('{SCHEMA}') IS NULL EXEC('CREATE SCHEMA {SCHEMA}');
GO
IF OBJECT_ID('{SCHEMA}.{TABLE}') IS NOT NULL DROP TABLE {SCHEMA}.{TABLE};
GO
{ddl(cols, f"{SCHEMA}.{TABLE}")}
GO
BULK INSERT {SCHEMA}.{TABLE} FROM 'C:\\path\\on\\250\\ufund_app.csv'
WITH (FORMAT = 'CSV', FIRSTROW = 2, CODEPAGE = '65001', DATAFILETYPE = 'char', TABLOCK, BATCHSIZE = 50000);
GO
SELECT COUNT_BIG(*) AS n_rows, COUNT_BIG(DISTINCT application_id) AS n_apps FROM {SCHEMA}.{TABLE};   -- ต้องได้ {n:,} ทั้งคู่
""")


def export(kc, restart):
    os.makedirs(OUT, exist_ok=True)
    if restart:
        for p in (CSV_FILE, DONE_FILE):
            if os.path.exists(p):
                os.remove(p)
    state = json.load(open(DONE_FILE, encoding="utf-8")) if os.path.exists(DONE_FILE) else {"done": {}, "cols": None}
    ms, n_start, nnull, lo, hi = months(kc)
    log(f"ufund_app → CSV · ต้นทาง {n_start:,} ใบ · {len(ms)} เดือน ({lo:%Y-%m} → {hi:%Y-%m}) + DOCUMENT_DATE ว่าง {nnull:,} · ทำแล้ว {len(state['done'])} ก้อน")
    chunks = [(f"{a:%Y-%m}", month_cond(a, b)) for a, b in ms] + ([("null", null_cond)] if nnull else [])
    seen = set()
    if os.path.exists(CSV_FILE):                                       # ตรวจซ้ำข้ามเดือนกับของที่เขียนไปแล้ว
        with open(CSV_FILE, encoding="utf-8-sig", newline="") as f:
            r = csv.reader(f)
            next(r, None)
            seen = {row[0] for row in r}
    t_all = time.time()
    for i, (key, cond) in enumerate(chunks, 1):
        if key in state["done"]:
            continue
        t0 = time.time()
        desc, rows = fetch(kc, cond)
        t1 = time.time()
        cols = [(d[0], sql_type(d)) for d in desc]
        if state["cols"] is None:
            state["cols"] = cols
        elif [c for c, _ in state["cols"]] != [c for c, _ in cols]:
            raise SystemExit("คอลัมน์ไม่ตรงกับก้อนก่อนหน้า — หยุด")
        ids = {str(r[0]) for r in rows}
        if ids & seen:
            raise SystemExit(f"{key}: application_id ซ้ำกับเดือนก่อน {len(ids & seen):,} ใบ — หยุด ไม่เขียน")
        new = not os.path.exists(CSV_FILE)
        with open(CSV_FILE, "a", encoding="utf-8-sig" if new else "utf-8", newline="") as f:
            w = csv.writer(f)
            if new:
                w.writerow([c for c, _ in cols])
            w.writerows([cell(v) for v in r] for r in rows)
        seen |= ids
        state["done"][key] = len(rows)
        json.dump(state, open(DONE_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        left = sum(1 for k, _ in chunks if k not in state["done"])
        log(f"[{i}/{len(chunks)}] {key}: {len(rows):>7,} ใบ · อ่าน {t1 - t0:.0f}s · เขียน CSV {time.time() - t1:.1f}s · "
            f"รวม {len(seen):,} · ใช้ไป {(time.time() - t_all) / 60:.1f} นาที · เหลือ {left} ก้อน")
        time.sleep(PAUSE)
    total = sum(state["done"].values())
    if total != len(seen) or total < n_start:
        raise SystemExit(f"ยอดไม่ตรง: CSV {total:,} แถว · ไม่ซ้ำ {len(seen):,} · ต้นทางตอนเริ่ม {n_start:,} — ตรวจก่อนนำเข้า")
    write_import_sql(state["cols"], total)
    log(f"เสร็จ ✓ {CSV_FILE} ({total:,} แถว · {os.path.getsize(CSV_FILE) / 1e6:.0f} MB) + {IMPORT_SQL}")


def load_csv():
    """ทางเลือกแทน BULK INSERT: อ่าน CSV แล้วเขียนขึ้น 250 จากเครื่องนี้ · ลงตารางพักก่อน ครบแล้วค่อยสลับชื่อ"""
    state = json.load(open(DONE_FILE, encoding="utf-8"))
    cols, total = state["cols"], sum(state["done"].values())
    conv = []
    for _, t in cols:
        if t in ("int", "bigint"):
            conv.append(int)
        elif t.startswith("decimal"):
            conv.append(decimal.Decimal)
        elif t == "float":
            conv.append(float)
        elif t == "bit":
            conv.append(lambda s: bool(int(s)))
        elif t == "date":
            conv.append(lambda s: dt.date.fromisoformat(s))
        elif t == "datetime2":
            conv.append(lambda s: dt.datetime.fromisoformat(s))
        else:
            conv.append(str)
    tc = target_connect()
    cur = tc.cursor()
    cur.execute("SET LOCK_TIMEOUT 30000")
    cur.execute(f"IF NOT EXISTS (SELECT 1 FROM {DB}.sys.schemas WHERE name = '{SCHEMA}') EXEC {DB}.sys.sp_executesql N'CREATE SCHEMA {SCHEMA}'")
    cur.execute(f"IF OBJECT_ID('{DB}.{SCHEMA}.{TABLE}_load') IS NOT NULL DROP TABLE {LOAD}")
    cur.execute(ddl(cols, LOAD))
    tc.commit()
    names = ", ".join(f"[{c}]" for c, _ in cols)
    ins = f"INSERT INTO {LOAD} ({names}) VALUES ({', '.join('?' * len(cols))})"
    cur.fast_executemany = True
    t0, n, buf = time.time(), 0, []
    with open(CSV_FILE, encoding="utf-8-sig", newline="") as f:
        r = csv.reader(f)
        next(r)
        for row in r:
            buf.append(tuple(None if v == "" else fn(v) for fn, v in zip(conv, row)))
            if len(buf) == 50_000:
                cur.executemany(ins, buf)
                tc.commit()
                n += len(buf)
                buf = []
                log(f"   ขึ้น 250 แล้ว {n:,}/{total:,} · {time.time() - t0:.0f}s")
        if buf:
            cur.executemany(ins, buf)
            tc.commit()
            n += len(buf)
    cur.fast_executemany = False
    got, nd = cur.execute(f"SELECT COUNT_BIG(*), COUNT_BIG(DISTINCT application_id) FROM {LOAD}").fetchone()
    if got != total or nd != total:
        raise SystemExit(f"ยอดไม่ตรง: ตารางพัก {got:,} · ไม่ซ้ำ {nd:,} · CSV {total:,} — ไม่สลับ ({LOAD} ยังอยู่)")
    cur.execute(f"IF OBJECT_ID('{DB}.{SCHEMA}.{TABLE}') IS NOT NULL EXEC {DB}.sys.sp_rename N'{SCHEMA}.{TABLE}', N'{TABLE}_old'")
    cur.execute(f"EXEC {DB}.sys.sp_rename N'{SCHEMA}.{TABLE}_load', N'{TABLE}'")
    cur.execute(f"IF OBJECT_ID('{DB}.{SCHEMA}.{TABLE}_old') IS NOT NULL DROP TABLE {DB}.{SCHEMA}.[{TABLE}_old]")
    tc.commit()
    log(f"เสร็จ ✓ {FINAL}: {got:,} แถว (ไม่ซ้ำ {nd:,}) · {time.time() - t0:.0f}s")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--month", default="2026-10")
    ap.add_argument("--restart", action="store_true")
    ap.add_argument("--load", action="store_true")
    o = ap.parse_args()
    start_log(HERE, "ufund_app")
    if o.load:
        return load_csv()
    kc = db.connect("k2", timeout=580)
    kc.timeout = 580                                   # เพดานต่อ query (ต่ำกว่าของ linked server 600s)
    if o.dry_run:
        a = dt.datetime.strptime(o.month, "%Y-%m").date()
        b = dt.date(a.year + (a.month == 12), a.month % 12 + 1, 1)
        t0 = time.time()
        desc, rows = fetch(kc, month_cond(a, b))
        sec = time.time() - t0
        log(f"dry-run {o.month}: {len(rows):,} แถว = {len(rows):,} ใบ (ไม่เบิ้ล) · {sec:.1f}s · ไม่ได้เขียนอะไร")
        filled = sum(1 for r in rows if r[[d[0] for d in desc].index("product_series")] is not None)
        log(f"   มี product_series {filled:,}/{len(rows):,}")
        for d in desc:
            log(f"   {d[0]:34} {sql_type(d)}")
        ms, n, nnull, lo, hi = months(kc)
        log(f"ทั้งหมด {n:,} ใบ · {len(ms)} เดือน ({lo:%Y-%m-%d} → {hi:%Y-%m-%d}) · DOCUMENT_DATE ว่าง {nnull:,} ใบ")
        log(f"ประมาณเวลาดึงทั้งหมด ≈ {len(ms)} เดือน × ({sec:.0f}s + พัก {PAUSE:.0f}s) ≈ {len(ms) * (sec + PAUSE) / 60:.0f} นาที")
        return
    export(kc, o.restart)


if __name__ == "__main__":
    main()
