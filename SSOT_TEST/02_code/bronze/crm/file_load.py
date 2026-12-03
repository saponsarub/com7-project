# -*- coding: utf-8 -*-
"""
file_load.py — โหลดไฟล์ D-1 ที่ทีม CRM วางไว้ → raw_crm  (ใช้แทนการต่อ MySQL ตรง เมื่อฐาน CRM ถูก encrypt)

สถานะ 3 ธ.ค. 2026: เตรียมไว้ · รอทีม MySQL ตอบรูปแบบไฟล์ (ดู file_drop/README.md)
ค่าเริ่มต้น = ตรวจไฟล์อย่างเดียว ไม่เขียนอะไร · เขียนจริงต้องใส่ --apply

    python file_load.py                          ตรวจทุกวันที่ยังไม่ได้โหลด (อ่าน metadata จาก 250 อย่างเดียว)
    python file_load.py --apply                  โหลดจริงเข้า raw_crm
    python file_load.py --schema raw_crm_file --apply    โหลดเข้าตารางเทียบ (ช่วงรันคู่กับการต่อตรง)
    python file_load.py --drop D:\\ที่วางไฟล์     ที่วางไฟล์ (ค่าเริ่มต้น env CRM_DROP_DIR)
    python file_load.py --wait 60                รอไฟล์ของเมื่อวาน (_SUCCESS) ได้ถึง 60 นาที ไม่มา = exit 2

รูปแบบไฟล์ = file_drop/FILE_SPEC.md
    <drop>/<YYYY-MM-DD>/_manifest.json · <table>__001.csv … · <table>__deletes.csv (ถ้ามี) · _SUCCESS (วางเป็นไฟล์สุดท้าย)
สถานะเก็บใน meta.load_state / meta.load_history ด้วย bu = "crm_file" (แยกจากการต่อตรง bu = "crm" · รันคู่กันได้)
"""
import argparse
import csv
import hashlib
import json
import os
import sys
import time
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path

import config as C
import common
from common import (get_state, history_end, history_start, lock_table, log, new_run_id, save_state, start_log,
                    target_connect, unlock_table)

C.BU = "crm_file"                                # state / lock / stage names separate from the direct-DB loader
BATCH = 50_000
csv.field_size_limit(10_000_000)


# ---------- อ่านและตรวจไฟล์ ----------

def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _csv_rows(p: Path):
    """อ่าน CSV (UTF-8 มี/ไม่มี BOM) · คืน (header, iterator ของแถว) · ช่องว่าง = NULL"""
    f = p.open("r", encoding="utf-8-sig", newline="")
    reader = csv.reader(f)
    header = [h.strip() for h in next(reader, [])]
    def rows():
        try:
            for r in reader:
                yield [v if v != "" else None for v in r]
        finally:
            f.close()
    return header, rows()


def target_types(tc, schema, table) -> dict[str, str]:
    rows = tc.cursor().execute(
        "SELECT c.name, TYPE_NAME(c.user_type_id) FROM sys.columns c WHERE c.object_id = OBJECT_ID(?) "
        "AND c.name NOT IN ('_run_id', '_ingest_time') ORDER BY c.column_id", f"{schema}.{table}").fetchall()
    if not rows:
        raise SystemExit(f"ไม่มีตาราง {schema}.{table} บนเครื่อง 250")
    return {n: t for n, t in rows}


def check_day(day_dir: Path, types: dict[str, dict[str, str]]) -> tuple[dict, list[str]]:
    """ตรวจโฟลเดอร์ 1 วัน · คืน (manifest, ปัญหา) · ไม่มีปัญหา = โหลดได้"""
    problems = []
    if not (day_dir / "_SUCCESS").exists():
        return {}, ["ยังไม่มี _SUCCESS (ทีม CRM ยังวางไม่เสร็จ)"]
    try:
        man = json.loads((day_dir / "_manifest.json").read_text(encoding="utf-8-sig"))
    except Exception as e:
        return {}, [f"อ่าน _manifest.json ไม่ได้: {e}"]
    for table, spec in (man.get("tables") or {}).items():
        if table not in C.TABLES:
            problems.append(f"{table}: ไม่ใช่ตารางที่เรารับ (ข้าม)")
            continue
        mode = spec.get("mode")
        if mode not in ("delta", "full"):
            problems.append(f"{table}: mode ต้องเป็น delta หรือ full (ได้ {mode!r})")
        if mode == "delta" and not C.TABLES[table].get("key"):
            problems.append(f"{table}: ไม่มีคอลัมน์ id ต้องส่งแบบ full")
        want = set(types[table])
        for item in spec.get("files", []) + ([spec["deletes"]] if spec.get("deletes") else []):
            p = day_dir / item["name"]
            if not p.exists():
                problems.append(f"{table}: ไม่พบไฟล์ {item['name']}")
                continue
            if item.get("sha256") and _sha256(p) != item["sha256"].lower():
                problems.append(f"{table}: {item['name']} checksum ไม่ตรง (ไฟล์เสีย/วางไม่ครบ)")
            header, rows = _csv_rows(p)
            n = sum(1 for _ in rows)
            if item.get("rows") is not None and n != int(item["rows"]):
                problems.append(f"{table}: {item['name']} มี {n:,} แถว แต่ manifest บอก {int(item['rows']):,}")
            is_del = item is spec.get("deletes")
            if is_del:
                if header != [C.TABLES[table]["key"]]:
                    problems.append(f"{table}: ไฟล์ลบต้องมีคอลัมน์เดียว [{C.TABLES[table]['key']}] (ได้ {header})")
            else:
                missing, extra = want - set(header), set(header) - want
                if missing:
                    problems.append(f"{table}: {item['name']} ขาดคอลัมน์ {sorted(missing)}")
                if extra:
                    log(f"  {table}: {item['name']} มีคอลัมน์เกิน {sorted(extra)} → ไม่ใช้")
            item["_counted"] = n
    return man, problems


# ---------- แปลงค่าให้ตรงชนิดคอลัมน์ ----------

def _converter(sql_type: str):
    t = sql_type.lower()
    if t in ("int", "bigint", "smallint", "tinyint"):
        return int
    if t == "bit":
        return lambda v: v.strip().lower() in ("1", "true", "t", "yes", "y")
    if t in ("decimal", "numeric", "money"):
        return Decimal
    if t in ("float", "real"):
        return float
    if t in ("datetime", "datetime2", "smalldatetime"):
        return lambda v: None if v.startswith("0000-00-00") else datetime.fromisoformat(v.replace("Z", "").replace("T", " ")[:26])
    if t == "date":
        return lambda v: None if v.startswith("0000-00-00") else date.fromisoformat(v[:10])
    return str


def _rows_typed(p: Path, cols: list[str], types: dict[str, str]):
    header, rows = _csv_rows(p)
    pos = [header.index(c) for c in cols]
    conv = [_converter(types[c]) for c in cols]
    for r in rows:
        yield tuple(None if r[i] is None else f(r[i]) for i, f in zip(pos, conv))


def _batches(it, n=BATCH):
    buf = []
    for x in it:
        buf.append(x)
        if len(buf) >= n:
            yield buf
            buf = []
    if buf:
        yield buf


# ---------- เขียนลง 250 ----------

def load_table(tc, day_dir: Path, table: str, spec: dict, cols: list[str], types: dict, run_id: int, day: date) -> dict:
    raw, key = f"{C.TARGET_SCHEMA}.[{table}]", C.TABLES[table].get("key")
    h = {"rows": 0, "batches": 0, "read": 0.0, "write": 0.0}
    cur = tc.cursor()
    if spec["mode"] == "full":                   # stage everything, then swap in one transaction (like snapshot.py)
        stage = f"stg.[{C.BU}__{table}__snap]"
        col_list = ", ".join(f"[{c}]" for c in cols) + ", [_run_id]"
        cur.execute(f"IF OBJECT_ID('stg.{C.BU}__{table}__snap') IS NOT NULL DROP TABLE {stage}")
        cur.execute(f"SELECT TOP 0 {col_list} INTO {stage} FROM {raw}")
        cur.fast_executemany = True
        for item in spec["files"]:
            for b in _batches(_rows_typed(day_dir / item["name"], cols, types)):
                t0 = time.time()
                cur.executemany(common._insert_sql(stage, cols), [r + (run_id,) for r in b])
                h["write"] += time.time() - t0
                h["rows"] += len(b)
                h["batches"] += 1
        cur.execute(f"TRUNCATE TABLE {raw}")
        cur.execute(f"INSERT INTO {raw} ({col_list}) SELECT {col_list} FROM {stage}")
        cur.execute(f"DROP TABLE {stage}")
        tc.commit()
    else:                                        # delta: replace rows with the same id · then deletes
        for item in spec["files"]:
            for b in _batches(_rows_typed(day_dir / item["name"], cols, types)):
                t0 = time.time()
                common.upsert_rows(tc, table, cols, key, b, run_id)
                tc.commit()
                h["write"] += time.time() - t0
                h["rows"] += len(b)
                h["batches"] += 1
        if spec.get("deletes"):
            _, rows = _csv_rows(day_dir / spec["deletes"]["name"])
            conv = _converter(types[key])
            ids = [conv(r[0]) for r in rows if r and r[0] is not None]
            for b in _batches(ids, 1000):
                cur.execute(f"DELETE FROM {raw} WHERE [{key}] IN ({', '.join('?' * len(b))})", *b)
                tc.commit()
            h["deleted"] = len(ids)
    save_state(tc, table, mode="file", status="done", stage="raw", rows=h["rows"], batches=h["batches"],
               watermark=datetime.combine(day, datetime.min.time()))
    tc.commit()
    return h


# ---------- หลัก ----------

def pending_days(drop: Path, tc) -> list[tuple[date, Path]]:
    done = {}
    for t in C.TABLES:
        s = get_state(tc, t)
        done[t] = s["watermark"].date() if s and s.get("watermark") else date.min
    floor = min(done.values())
    days = []
    for d in sorted(p for p in drop.iterdir() if p.is_dir()):
        try:
            day = date.fromisoformat(d.name)
        except ValueError:
            continue
        if day > floor:
            days.append((day, d))
    return days


def wait_for(drop: Path, minutes: int) -> bool:
    target = drop / (date.today() - timedelta(days=1)).isoformat() / "_SUCCESS"
    end = time.time() + minutes * 60
    while time.time() < end:
        if target.exists():
            return True
        log(f"รอไฟล์ {target} …")
        time.sleep(60)
    return target.exists()


def main():
    ap = argparse.ArgumentParser(description="โหลดไฟล์ D-1 ของ CRM → raw_crm")
    ap.add_argument("--drop", default=os.environ.get("CRM_DROP_DIR", ""), help="โฟลเดอร์ที่ทีม CRM วางไฟล์")
    ap.add_argument("--schema", default=C.TARGET_SCHEMA, help="schema ปลายทาง (raw_crm · ช่วงรันคู่ใช้ raw_crm_file)")
    ap.add_argument("--apply", action="store_true", help="เขียนจริง (ไม่ใส่ = ตรวจอย่างเดียว)")
    ap.add_argument("--wait", type=int, default=0, help="รอ _SUCCESS ของเมื่อวานกี่นาที")
    a = ap.parse_args()
    if not a.drop:
        raise SystemExit("ยังไม่ได้บอกที่วางไฟล์ — ใส่ --drop หรือตั้ง env CRM_DROP_DIR")
    drop = Path(a.drop)
    if not drop.is_dir():
        raise SystemExit(f"ไม่พบโฟลเดอร์ {drop}")
    C.TARGET_SCHEMA = a.schema

    start_log("file_load")
    if a.wait and not wait_for(drop, a.wait):
        log(f"ไฟล์ของเมื่อวานยังไม่มาหลังรอ {a.wait} นาที")
        sys.exit(2)

    tc = target_connect()
    types = {t: target_types(tc, a.schema, t) for t in C.TABLES}
    days = pending_days(drop, tc)
    log(f"{'โหลดจริง' if a.apply else 'ตรวจอย่างเดียว'} · {drop} → {a.schema} · ยังไม่โหลด {len(days)} วัน")
    run_id, failed = new_run_id(), []
    for day, d in days:
        man, problems = check_day(d, types)
        for p in problems:
            log(f"  {day} ✗ {p}")
        if any("_SUCCESS" in p or "_manifest.json" in p for p in problems):
            failed.append(str(day))
            break                                # load days in order — never skip a day
        for table, spec in (man.get("tables") or {}).items():
            if table not in C.TABLES:
                continue
            bad = [p for p in problems if p.startswith(f"{table}:") and "ไม่ใช้" not in p and "ข้าม" not in p]
            rows = sum(i.get("_counted", 0) for i in spec.get("files", []))
            dels = spec["deletes"].get("_counted", 0) if spec.get("deletes") else 0
            s = get_state(tc, table)
            if s and s.get("watermark") and s["watermark"].date() >= day:
                continue
            if bad:
                failed.append(f"{day}/{table}")
                continue
            log(f"  {day} ✓ {table}: {spec['mode']} {rows:,} แถว" + (f" · ลบ {dels:,}" if dels else ""))
            if not a.apply:
                continue
            if not lock_table(tc, table):
                log(f"  {table}: มีรอบอื่นโหลดอยู่ → ข้าม")
                failed.append(f"{day}/{table}")
                continue
            history_start(tc, run_id, table, "file", datetime.combine(day, datetime.min.time()))
            try:
                h = load_table(tc, d, table, spec, list(types[table]), types[table], run_id, day)
                history_end(tc, run_id, table, "done", h)
            except Exception as e:
                tc.rollback()
                history_end(tc, run_id, table, "failed", {}, f"{type(e).__name__}: {e}")
                log(f"  {table}: ล้ม {type(e).__name__}: {str(e)[:200]}")
                failed.append(f"{day}/{table}")
            finally:
                unlock_table(tc, table)
        if failed:
            break                                # stop at the first bad day so the next run retries it in order
    if failed:
        log(f"จบ · มีปัญหา: {failed}")
        sys.exit(1)
    log("จบ · ไม่มีปัญหา")


if __name__ == "__main__":
    main()
