# -*- coding: utf-8 -*-
"""ขั้น 03 · ดึงข้อมูลต้นทางเข้า RAW ทีละไม่เกิน 50,000 แถว · ค้างตรงไหนรันใหม่ทำต่อได้

    python scripts/ssot/ingest/03_load_raw.py --probe                 อ่าน batch แรกของทุกตารางจากต้นทางแล้วจับเวลา (ไม่เขียนที่ไหน)
    python scripts/ssot/ingest/03_load_raw.py --bu k2 --dry-run       แสดง SQL ที่จะใช้
    python scripts/ssot/ingest/03_load_raw.py --bu k2                 โหลดจริง (โหมด auto)
    python scripts/ssot/ingest/03_load_raw.py --table SellItem --max-batches 20
    python scripts/ssot/ingest/03_load_raw.py --bu itos --restart     ล้างแล้วโหลดใหม่ทั้งตาราง

โหมด (auto เลือกให้จาก manifest + meta.load_state)
  full      ครั้งแรก: keyset ทีละ batch เขียนตรงเข้า raw · commit แถว + สถานะพร้อมกัน → หยุดกลางทางแล้วต่อได้
  incr      คืนถัดไปของตารางที่มี watermark: อ่านแถวที่ UTime/updated_at ≥ ค่าล่าสุด − 1 วัน → stg → ลบคีย์ซ้ำใน raw แล้ว insert
  append    คืนถัดไปของตารางที่มีแต่แถวใหม่: อ่านต่อจากคีย์ล่าสุด
  snapshot  ตารางเล็ก / ไม่มีคอลัมน์อัปเดต: โหลดทั้งตารางเข้า stg แล้วสลับเข้า raw ใน transaction เดียว

ข้อจำกัด
  - ITEC Customer2 / Cus2Address ถูกข้ามจนกว่าจะได้สิทธิ์ UNMASK (manifest: wait) · ใส่ --include-waiting เมื่อได้สิทธิ์แล้ว
  - incr ไม่เห็นแถวที่ถูกลบที่ต้นทาง → ทำ snapshot เต็มเป็นระยะ (เช่น เดือนละครั้ง)
"""
import argparse
import json
import socket
import time
from datetime import timedelta

from lib import (columns_of, from_json, jsonable, key_of, load_schema, log, page_of, q, select_sql, src_connect, start_log,
                 target_connect)
from manifest import BATCH, pick

OVERLAP = timedelta(days=1)


# ── meta ─────────────────────────────────────────────────────────────────
def get_state(tc, t):
    r = tc.cursor().execute("SELECT stage, mode, status, last_key, watermark, rows_loaded, batches FROM meta.load_state "
                            "WHERE bu = ? AND tbl = ?", t.bu, t.name).fetchone()
    return None if r is None else dict(zip(["stage", "mode", "status", "last_key", "watermark", "rows", "batches"], r))


def put_state(cur, t, **kv):
    kv["updated_at"] = "SYSDATETIME()"
    sets = ", ".join(f"{k} = SYSDATETIME()" if v == "SYSDATETIME()" else f"{k} = ?" for k, v in kv.items())
    vals = [v for v in kv.values() if v != "SYSDATETIME()"]
    cur.execute(f"UPDATE meta.load_state SET {sets} WHERE bu = ? AND tbl = ?", *vals, t.bu, t.name)
    if cur.rowcount == 0:
        cur.execute("INSERT INTO meta.load_state (bu, tbl, stage, mode, status) VALUES (?, ?, 'raw', 'full', 'running')", t.bu, t.name)
        cur.execute(f"UPDATE meta.load_state SET {sets} WHERE bu = ? AND tbl = ?", *vals, t.bu, t.name)


def new_run(tc, args):
    cur = tc.cursor()
    cur.execute("INSERT INTO meta.load_run (args, host, status) OUTPUT INSERTED.run_id VALUES (?, ?, 'running')",
                json.dumps(vars(args), ensure_ascii=False)[:400], socket.gethostname())
    rid = cur.fetchone()[0]; tc.commit()
    return rid


# ── โหลด 1 ตาราง ─────────────────────────────────────────────────────────
def choose_mode(t, st, forced):
    if forced != "auto":
        return forced
    if t.mode == "snapshot":
        return "snapshot"
    if st is None:
        return "full"                                     # ยังไม่เคยโหลด
    if st["status"] != "done":
        return st["mode"]                                 # รอบก่อนค้าง → ทำโหมดเดิมต่อ
    return "incr" if t.watermark and t.mode != "append" else "append"


def copy_batches(t, sc, sc_cols, page, src, tc, dest, mode, run_id, since, after, max_batches, rows0=0, b0=0):
    """วน keyset: อ่าน ≤ 50k จากต้นทาง → เขียน dest + สถานะใน transaction เดียว"""
    names = [c["name"] for c in sc_cols]
    pidx = [names.index(k) for k in page]
    ins = (f"INSERT INTO {dest} ({', '.join(q(n) for n in names)}, [_run_id]) "
           f"VALUES ({', '.join('?' * len(names))}, ?)")
    rows, b = rows0, b0
    while True:
        sql, params = select_sql(t, sc_cols, page, after, BATCH, since)
        t0 = time.time()
        sc_cur = src.cursor(); sc_cur.execute(sql, params); data = sc_cur.fetchall()
        rt = time.time() - t0
        if not data:
            break
        t1 = time.time()
        cur = tc.cursor(); cur.fast_executemany = True
        cur.executemany(ins, [tuple(r) + (run_id,) for r in data])
        after = [data[-1][i] for i in pidx]
        rows += len(data); b += 1
        lk = json.dumps([jsonable(v) for v in after], ensure_ascii=False)
        put_state(cur, t, last_key=lk, rows_loaded=rows, batches=b, mode=mode, status="running", run_id=run_id)
        cur.execute("INSERT INTO meta.load_log (run_id, bu, tbl, mode, batch_no, rows, read_sec, write_sec, last_key) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", run_id, t.bu, t.name, mode, b, len(data), round(rt, 2),
                    round(time.time() - t1, 2), lk)
        tc.commit()                                       # แถว + สถานะ commit พร้อมกัน → ต่อจากตรงนี้ได้เสมอ
        log(f"  {t.fq} batch {b:,} · {len(data):,} rows (total {rows:,}) · read {rt:.1f}s · write {time.time() - t1:.1f}s · last key {lk}")
        if len(data) < BATCH - 2000 or (max_batches and b - b0 >= max_batches):
            return rows, b, len(data) < BATCH - 2000
    return rows, b, True


def load_table(t, args, tc, run_id):
    sc = load_schema(t)
    cols, page = columns_of(t, sc), page_of(t, sc)
    key = key_of(t, sc)
    st = get_state(tc, t)
    mode = choose_mode(t, st, args.mode)
    raw, stg = f"raw_{t.bu}.{q(t.name)}", f"stg.{q(t.bu + '__' + t.name)}"
    colmap = {c["name"]: c for c in cols}
    src = src_connect(t)
    cur = tc.cursor()

    if args.restart:
        st, mode = None, ("snapshot" if t.mode == "snapshot" else "full")
    resume = st is not None and st["status"] in ("running", "failed") and st["mode"] == mode
    after = [from_json(v, colmap[k]) for v, k in zip(json.loads(st["last_key"]), page)] if resume and st["last_key"] else None
    log(f"{t.fq} · {mode}{' · ต่อจาก ' + st['last_key'] if after else ''}")

    if mode == "full":
        if not resume:
            cur.execute(f"TRUNCATE TABLE {raw}")
        put_state(cur, t, stage="raw", mode="full", status="running", started_at="SYSDATETIME()", run_id=run_id,
                  **({} if resume else dict(last_key=None, rows_loaded=0, batches=0))); tc.commit()
        rows, b, done = copy_batches(t, sc, cols, page, src, tc, raw, "full", run_id, None, after, args.max_batches,
                                     st["rows"] if resume else 0, st["batches"] if resume else 0)
        if done:
            wm = cur.execute(f"SELECT CONVERT(nvarchar(40), MAX({q(t.watermark)}), 126) FROM {raw}").fetchone()[0] if t.watermark else None
            put_state(cur, t, status="done", watermark=wm); tc.commit()
        return rows

    if mode == "append":
        after = [from_json(v, colmap[k]) for v, k in zip(json.loads(st["last_key"]), page)]
        put_state(cur, t, mode="append", status="running", run_id=run_id); tc.commit()
        rows, b, done = copy_batches(t, sc, cols, page, src, tc, raw, "append", run_id, None, after, args.max_batches, st["rows"], st["batches"])
        if done:
            put_state(cur, t, status="done"); tc.commit()                   # คืนต่อไปก็ append ต่อ
        return rows

    # snapshot / incr → พักใน stg ก่อน แล้วค่อยสลับเข้า raw
    since = None
    if mode == "incr":
        since = from_json(st["watermark"], colmap[t.watermark]) - OVERLAP if st["watermark"] else None
    if not resume:
        cur.execute(f"TRUNCATE TABLE {stg}")
        put_state(cur, t, stage="stg", mode=mode, status="running", started_at="SYSDATETIME()", run_id=run_id,
                  last_key=None, rows_loaded=0, batches=0); tc.commit()
    rows, b, done = copy_batches(t, sc, cols, page, src, tc, stg, mode, run_id, since, after, args.max_batches,
                                 st["rows"] if resume else 0, st["batches"] if resume else 0)
    if not done:
        return rows
    names = ", ".join(q(c["name"]) for c in cols) + ", [_run_id]"
    cur.execute("SET XACT_ABORT ON")
    if mode == "snapshot":
        cur.execute(f"TRUNCATE TABLE {raw}")
    else:                                                                   # incr: แทนแถวที่เปลี่ยน
        on = " AND ".join(f"r.{q(k)} = s.{q(k)}" for k in key)
        cur.execute(f"DELETE r FROM {raw} r WHERE EXISTS (SELECT 1 FROM {stg} s WHERE {on})")
    cur.execute(f"INSERT INTO {raw} ({names}) SELECT {names} FROM {stg}")
    wm = cur.execute(f"SELECT CONVERT(nvarchar(40), MAX({q(t.watermark)}), 126) FROM {raw}").fetchone()[0] if t.watermark else None
    put_state(cur, t, stage="raw", status="done", watermark=wm, message=f"{mode}: {rows:,} rows from source")
    tc.commit()
    log(f"  {t.fq} สลับเข้า raw แล้ว ({rows:,} แถว)")
    return rows


# ── probe / dry-run (ไม่แตะปลายทาง) ─────────────────────────────────────
def probe(t, args):
    sc = load_schema(t)
    cols, page = columns_of(t, sc), page_of(t, sc)
    sql, params = select_sql(t, cols, page, None, BATCH)
    if args.dry_run:
        print(f"-- {t.fq} [{t.mode}]{' WAIT: ' + t.wait if t.wait else ''}\n{sql}\n"); return
    if t.wait:
        log(f"{t.fq} ข้าม — {t.wait}"); return
    t0 = time.time()
    cur = src_connect(t).cursor(); cur.execute(sql, params); n = len(cur.fetchall())
    log(f"{t.fq:38} batch แรก {n:>6,} แถว · {time.time() - t0:5.1f}s")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bu"); ap.add_argument("--table")
    ap.add_argument("--mode", default="auto", choices=["auto", "full", "incr", "append", "snapshot"])
    ap.add_argument("--max-batches", type=int, default=0, help="หยุดหลัง N batch (ทดสอบ) · รันใหม่ทำต่อ")
    ap.add_argument("--restart", action="store_true", help="ล้างตารางแล้วเริ่มใหม่")
    ap.add_argument("--include-waiting", action="store_true", help="รวมตารางที่ manifest ติด wait (เช่น ได้สิทธิ์ UNMASK แล้ว)")
    ap.add_argument("--probe", action="store_true", help="อ่าน batch แรกจากต้นทางเท่านั้น")
    ap.add_argument("--dry-run", action="store_true", help="แสดง SQL เท่านั้น")
    a = ap.parse_args()
    tables = pick(a.bu, a.table)
    if a.probe or a.dry_run:
        for t in tables:
            try:
                probe(t, a)
            except Exception as e:
                log(f"{t.fq} ERROR {str(e)[:150]}")
        return
    lf = start_log(f"03_load_raw_{a.bu or a.table or 'all'}")
    tc = target_connect()
    run_id = new_run(tc, a)
    log(f"run_id {run_id} · args {vars(a)} · log file {lf}")
    status = "done"
    for t in tables:
        if t.wait and not a.include_waiting:
            log(f"{t.fq} ข้าม — {t.wait}"); continue
        try:
            load_table(t, a, tc, run_id)
        except Exception as e:
            status = "failed"
            try:
                tc.rollback(); cur = tc.cursor(); put_state(cur, t, status="failed", message=str(e)[:1000]); tc.commit()
            except Exception:
                tc = target_connect()                     # connection หลุด → เปิดใหม่ ทำตารางถัดไปต่อ
            log(f"{t.fq} FAILED {str(e)[:200]} → รันคำสั่งเดิมอีกครั้งเพื่อทำต่อ")
    tc.cursor().execute("UPDATE meta.load_run SET finished_at = SYSDATETIME(), status = ? WHERE run_id = ?", status, run_id)
    tc.commit()


if __name__ == "__main__":
    main()
