# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════════════════════════╗
║  ขั้น 03 · ดึงข้อมูลจากระบบต้นทาง → เขียนลงตาราง raw_<bu>.* บนเครื่อง 250               ║
╚══════════════════════════════════════════════════════════════════════════════════════╝

ทำงานยังไง (ภาพรวม)
  1. อ่านรายการตารางจาก manifest.py (เลือกด้วย --bu / --table)
  2. แต่ละตาราง: ดูสถานะเดิมใน meta.load_state → เลือกโหมด (full · incr · append · snapshot)
  3. วนอ่านต้นทางทีละ BATCH แถว (50,000) เรียงตามคีย์ → เขียนลง raw → บันทึกคีย์สุดท้าย
     แถวข้อมูล + คีย์สุดท้าย commit พร้อมกัน → หยุด/พังกลางทาง รันคำสั่งเดิมซ้ำก็ทำต่อจาก batch ถัดไป
  4. จบตาราง → เขียนสรุปลง meta.load_history (กี่แถว · ใช้กี่วินาที · done / partial / failed)

วิธีใช้
    python 03_load_raw.py --bu crm --probe            อ่าน batch แรกของทุกตารางจากต้นทางแล้วจับเวลา (ไม่เขียนที่ไหน)
    python 03_load_raw.py --bu crm --dry-run          แสดง SQL ที่จะใช้ (ไม่ต่อฐาน)
    python 03_load_raw.py --bu crm                    โหลดจริง (เลือกโหมดให้เอง)
    python 03_load_raw.py --bu crm --max-batches 1    โหลดตารางละ 1 batch แล้วหยุด (ทดสอบ · รันใหม่ทำต่อ)
    python 03_load_raw.py --bu crm --table members    เฉพาะตารางเดียว
    python 03_load_raw.py --bu crm --restart          ล้างตารางแล้วเริ่มใหม่ทั้งหมด
    ปกติไม่ต้องเรียกเอง — run_phase1a.py เรียกให้ (และ Task Scheduler เรียก run_phase1a อีกที)

โหมด (เลือกอัตโนมัติจาก manifest + meta.load_state · ดู choose_mode)
  full      ครั้งแรก: ล้างตาราง raw แล้วอ่านตามคีย์ทีละ batch จนครบ
  incr      คืนถัดไปของตารางที่มี watermark: อ่านเฉพาะแถวที่ updated_at ≥ ค่าล่าสุด − OVERLAP_DAYS
            → ลบแถวคีย์เดิมใน raw แล้วใส่ใหม่ (ไม่มีแถวซ้ำ)
  append    คืนถัดไปของตารางที่มีแต่แถวใหม่: อ่านเฉพาะ id ที่มากกว่าตัวล่าสุด
  snapshot  ตารางเล็ก / ไม่มีคอลัมน์เวลาแก้ไข: โหลดทั้งตารางเข้า stg ก่อน แล้วสลับเข้า raw ทีเดียว

บันทึกผล
  meta.load_state    1 แถว/ตาราง   สถานะตอนนี้ · คีย์สุดท้าย (จุดทำต่อ) · watermark
  meta.load_history  1 แถว/รอบ/ตาราง  รอบนี้กี่แถว · อ่าน/เขียนกี่วินาที · done / partial / failed · error
  _out/logs/         log ทุก batch

ข้อจำกัด
  - ITEC Customer2 / Cus2Address ถูกข้ามจนกว่าจะได้สิทธิ์ UNMASK (manifest: wait) · ใส่ --include-waiting เมื่อได้สิทธิ์แล้ว
  - incr ไม่เห็นแถวที่ถูกลบที่ต้นทาง → ควร --restart เป็นระยะ (เช่น เดือนละครั้ง)
"""
import argparse
import json
import socket
import time
from datetime import datetime, timedelta

from lib import (columns_of, from_json, jsonable, key_of, load_schema, log, page_of, q, select_sql, src_connect, start_log,
                 target_connect)
from manifest import BATCH, OVERLAP_DAYS, pick

OVERLAP = timedelta(days=OVERLAP_DAYS)                  # incr ย้อนอ่านกี่วัน (ตั้งที่ manifest.py)
NOW = "SYSDATETIME()"                                    # ค่าพิเศษใน put_state / hist_end = ให้เครื่อง 250 ใส่เวลาปัจจุบันเอง
HOST = socket.gethostname()                              # ชื่อเครื่องที่รัน → บันทึกใน load_history (รู้ว่ารันจากเครื่องไหน)


def new_run_id():
    """สร้างเลขรอบ = เวลาเริ่ม yyyymmddhhmmss เช่น 20261118134554

    อ่านแล้วรู้ทันทีว่ารอบไหน · run_phase1a ส่ง --run-id เดียวกันให้ทุก BU ในคืนเดียวกัน
    เลขนี้ถูกเขียนลงคอลัมน์ _run_id ของทุกแถวใน raw ด้วย (รู้ว่าแถวไหนมาจากรอบไหน)
    """
    return int(datetime.now().strftime("%Y%m%d%H%M%S"))


# ══ ส่วนบันทึกสถานะ (meta.load_state / meta.load_history) ═══════════════════════════════
def get_state(tc, t):
    """อ่านสถานะล่าสุดของตาราง t จาก meta.load_state

    คืน dict: stage · mode · status (running/done/failed) · last_key (คีย์สุดท้ายที่โหลด) ·
              watermark (เวลาแก้ไขล่าสุดที่เห็น) · rows · batches
    คืน None = ยังไม่เคยโหลดตารางนี้เลย → choose_mode จะเลือก full
    """
    r = tc.cursor().execute("SELECT stage, mode, status, last_key, watermark, rows_loaded, batches FROM meta.load_state "
                            "WHERE bu = ? AND tbl = ?", t.bu, t.name).fetchone()
    return None if r is None else dict(zip(["stage", "mode", "status", "last_key", "watermark", "rows", "batches"], r))


def _sets(kv):
    """แปลง dict {คอลัมน์: ค่า} เป็นส่วน SET ของ UPDATE

    {"status": "done", "updated_at": NOW} → ("status = ?, updated_at = SYSDATETIME()", ["done"])
    ค่า NOW = ให้ SQL Server ใส่เวลาเอง (ไม่ส่งเป็นพารามิเตอร์)
    """
    sets = ", ".join(f"{k} = SYSDATETIME()" if v == NOW else f"{k} = ?" for k, v in kv.items())
    return sets, [v for v in kv.values() if v != NOW]


def put_state(cur, t, **kv):
    """อัปเดตแถวสถานะของตาราง t ใน meta.load_state (มีแถวเดียวต่อตาราง)

    เช่น put_state(cur, t, status="done", last_key="[104861]")
    ยังไม่มีแถว → สร้างใหม่ก่อน แล้วค่อยอัปเดต
    ไม่ commit เอง — คนเรียก commit พร้อมกับแถวข้อมูล (สถานะกับข้อมูลจึงตรงกันเสมอ)
    """
    kv["updated_at"] = NOW
    sets, vals = _sets(kv)
    cur.execute(f"UPDATE meta.load_state SET {sets} WHERE bu = ? AND tbl = ?", *vals, t.bu, t.name)
    if cur.rowcount == 0:
        cur.execute("INSERT INTO meta.load_state (bu, tbl, stage, mode, status) VALUES (?, ?, 'raw', 'full', 'running')", t.bu, t.name)
        cur.execute(f"UPDATE meta.load_state SET {sets} WHERE bu = ? AND tbl = ?", *vals, t.bu, t.name)


def hist_start(tc, run_id, t, mode, since=None):
    """เปิดแถวประวัติของ (รอบนี้ × ตาราง t) ใน meta.load_history ด้วยสถานะ running

    รันซ้ำด้วย run_id เดิม → ลบแถวเดิมแล้วเริ่มใหม่ (ไม่มีแถวซ้ำ)
    since = โหมด incr เริ่มอ่านจากเวลาไหน (บันทึกไว้ดูย้อนหลัง)
    """
    cur = tc.cursor()
    cur.execute("DELETE FROM meta.load_history WHERE run_id = ? AND bu = ? AND tbl = ?", run_id, t.bu, t.name)
    cur.execute("INSERT INTO meta.load_history (run_id, bu, tbl, mode, status, since, host) VALUES (?, ?, ?, ?, 'running', ?, ?)",
                run_id, t.bu, t.name, mode, since, HOST[:64])
    tc.commit()


def hist_end(tc, run_id, t, h, status, error=None):
    """ปิดแถวประวัติของรอบนี้: สถานะสุดท้าย + ตัวเลขของรอบ

    status  done (ครบตาราง) · partial (หยุดตาม --max-batches) · failed (พัง)
    h       ตัวนับที่ copy_batches สะสมไว้: rows · batches · read (วินาที) · write (วินาที) · last_key
    raw_rows = จำนวนแถวในตาราง raw หลังโหลด (นับเร็วจาก sys.partitions ไม่ต้อง COUNT ทั้งตาราง)
    """
    raw_rows = tc.cursor().execute("SELECT SUM(rows) FROM sys.partitions WHERE object_id = OBJECT_ID(?) AND index_id IN (0, 1)",
                                   f"raw_{t.bu}.{q(t.name)}").fetchone()[0]
    kv = dict(status=status, ended_at=NOW, rows_loaded=h.get("rows", 0), batches=h.get("batches", 0),
              read_sec=round(h.get("read", 0), 1), write_sec=round(h.get("write", 0), 1), last_key=h.get("last_key"),
              watermark=h.get("watermark"), raw_rows=raw_rows, error=error[:2000] if error else None)
    sets, vals = _sets(kv)
    tc.cursor().execute(f"UPDATE meta.load_history SET {sets} WHERE run_id = ? AND bu = ? AND tbl = ?", *vals, run_id, t.bu, t.name)
    tc.commit()


# ══ ส่วนโหลดข้อมูล ══════════════════════════════════════════════════════════════════════
def choose_mode(t, st, forced):
    """เลือกโหมดโหลดของตาราง t

    ลำดับการตัดสิน:
      1. สั่งเองด้วย --mode            → ใช้ตามนั้น
      2. manifest ตั้ง mode=snapshot    → snapshot ทุกครั้ง
      3. ยังไม่เคยโหลด (ไม่มีสถานะ)       → full
      4. รอบก่อนยังไม่จบ (running/failed) → โหมดเดิม (ทำต่อจากจุดค้าง)
      5. เคยโหลดครบแล้ว (done)          → incr ถ้ามี watermark · append ถ้า manifest ตั้ง append
    """
    if forced != "auto":
        return forced
    if t.mode == "snapshot":
        return "snapshot"
    if st is None:
        return "full"                                     # ยังไม่เคยโหลด
    if st["status"] != "done":
        return st["mode"]                                 # รอบก่อนค้าง → ทำโหมดเดิมต่อ
    return "incr" if t.watermark and t.mode != "append" else "append"


def copy_batches(t, sc_cols, page, src, tc, dest, mode, run_id, since, after, max_batches, h, rows0=0, b0=0, upsert_key=None):
    """หัวใจของการโหลด: วนอ่านต้นทางทีละ BATCH แถว แล้วเขียนลงปลายทาง

    ทุกรอบของ loop:
      1. สร้าง SELECT ... WHERE คีย์ > คีย์สุดท้าย ORDER BY คีย์ LIMIT/TOP BATCH   (select_sql ใน lib.py)
      2. อ่านจากต้นทาง (จับเวลา read)
      3. เขียนลงปลายทางด้วย fast_executemany (จับเวลา write)
         โหมด incr: เขียนลง #batch (ตารางชั่วคราว) → ลบแถวคีย์เดียวกันใน raw → ใส่จาก #batch (กันแถวซ้ำ)
      4. บันทึกคีย์สุดท้ายลง meta.load_state แล้ว commit พร้อมแถวข้อมูล
      5. หยุดเมื่อ: อ่านได้น้อยกว่า BATCH (ตารางหมดแล้ว) หรือครบ max_batches

    พารามิเตอร์
      sc_cols     คอลัมน์ที่จะดึง           page      คอลัมน์คีย์ที่ใช้เดินหน้า
      src / tc    connection ต้นทาง / ปลายทาง   dest      ตารางปลายทาง (raw_… หรือ stg.…)
      since       incr: อ่านแถวที่ watermark ≥ ค่านี้     after     คีย์สุดท้ายของรอบก่อน (None = เริ่มต้น)
      max_batches หยุดหลังกี่ batch (0 = ไม่จำกัด)     h         ตัวนับของรอบนี้ (ส่งต่อให้ hist_end)
      rows0 / b0  ยอดสะสมเดิม (กรณีทำต่อ)            upsert_key คีย์สำหรับลบ-แล้ว-ใส่ (เฉพาะ incr)
    คืนค่า (แถวสะสม, batch สะสม, ครบตารางแล้วหรือยัง)
    """
    names = [c["name"] for c in sc_cols]
    pidx = [names.index(k) for k in page]                 # ตำแหน่งคอลัมน์คีย์ในแถว → ใช้หยิบคีย์สุดท้าย
    cl = ", ".join(q(n) for n in names) + ", [_run_id]"
    target = "#batch" if upsert_key else dest
    ins = f"INSERT INTO {target} ({cl}) VALUES ({', '.join('?' * len(names))}, ?)"
    if upsert_key:                                        # incr: เตรียมตารางชั่วคราวโครงเดียวกับ raw
        c0 = tc.cursor()
        c0.execute("IF OBJECT_ID('tempdb..#batch') IS NOT NULL DROP TABLE #batch")
        c0.execute(f"SELECT TOP 0 {cl} INTO #batch FROM {dest}"); tc.commit()
        on = " AND ".join(f"r.{q(k)} = s.{q(k)}" for k in upsert_key)
    rows, b = rows0, b0
    while True:
        # ① อ่านต้นทาง 1 batch
        sql, params = select_sql(t, sc_cols, page, after, BATCH, since)
        t0 = time.time()
        sc_cur = src.cursor(); sc_cur.execute(sql, params); data = sc_cur.fetchall()
        rt = time.time() - t0
        if not data:                                      # ไม่มีแถวเหลือแล้ว
            break
        # ② เขียนปลายทาง
        t1 = time.time()
        cur = tc.cursor(); cur.fast_executemany = True    # ส่งทั้ง batch ในครั้งเดียว (เร็วกว่าทีละแถวมาก)
        if upsert_key:
            cur.execute("TRUNCATE TABLE #batch")
        cur.executemany(ins, [tuple(r) + (run_id,) for r in data])
        if upsert_key:                                    # แถวที่เปลี่ยน: ลบของเดิมใน raw แล้วใส่ใหม่ (commit เดียวกับสถานะ)
            cur.execute(f"DELETE r FROM {dest} r WHERE EXISTS (SELECT 1 FROM #batch s WHERE {on})")
            cur.execute(f"INSERT INTO {dest} ({cl}) SELECT {cl} FROM #batch")
        # ③ จำคีย์สุดท้าย + commit พร้อมข้อมูล
        after = [data[-1][i] for i in pidx]
        rows += len(data); b += 1
        lk = json.dumps([jsonable(v) for v in after], ensure_ascii=False)
        put_state(cur, t, last_key=lk, rows_loaded=rows, batches=b, mode=mode, status="running", run_id=run_id)
        tc.commit()                                       # แถว + สถานะ commit พร้อมกัน → ต่อจากตรงนี้ได้เสมอ
        wt = time.time() - t1
        h.update(rows=h.get("rows", 0) + len(data), batches=h.get("batches", 0) + 1,
                 read=h.get("read", 0) + rt, write=h.get("write", 0) + wt, last_key=lk)
        log(f"  {t.fq} batch {b:,} · {len(data):,} rows (total {rows:,}) · read {rt:.1f}s · write {wt:.1f}s · last key {lk}")
        # ④ หยุด? (ได้น้อยกว่า batch = หมดตาราง · หรือครบจำนวน batch ที่สั่ง)
        if len(data) < BATCH - 2000 or (max_batches and b - b0 >= max_batches):
            return rows, b, len(data) < BATCH - 2000
    return rows, b, True


def max_watermark(cur, t, raw):
    """ค่า watermark สูงสุดใน raw (เช่น updated_at ล่าสุด) → เก็บไว้เป็นจุดเริ่มของ incr คืนถัดไป"""
    if not t.watermark:
        return None
    return cur.execute(f"SELECT CONVERT(nvarchar(40), MAX({q(t.watermark)}), 126) FROM {raw}").fetchone()[0]


def load_table(t, args, tc, run_id, h):
    """โหลด 1 ตาราง ตั้งแต่ต้นจนจบ

    1. อ่านโครงสร้าง (_out/schema) + สถานะเดิม → เลือกโหมด
    2. ตัดสินว่า "ทำต่อ" (resume) หรือ "เริ่มใหม่":
         ทำต่อ  = สถานะเดิม running/failed และโหมดเดิม → อ่านต่อจาก last_key ไม่ล้างตาราง
         เริ่มใหม่ = full ครั้งแรก → TRUNCATE ตาราง raw ก่อน
    3. เรียก copy_batches ตามโหมด
    4. ครบตาราง → จำ watermark สูงสุด + สถานะ done (คืนถัดไปจะเป็น incr/append)
    คืน "done" (ครบ) หรือ "partial" (หยุดตาม --max-batches · รอบหน้าทำต่อ)
    """
    sc = load_schema(t)
    cols, page = columns_of(t, sc), page_of(t, sc)
    key = key_of(t, sc)
    st = get_state(tc, t)
    mode = choose_mode(t, st, args.mode)
    raw, stg = f"raw_{t.bu}.{q(t.name)}", f"stg.{q(t.bu + '__' + t.name)}"
    colmap = {c["name"]: c for c in cols}

    if args.restart:                                       # --restart: ลืมสถานะเดิม เริ่มจากศูนย์
        st, mode = None, ("snapshot" if t.mode == "snapshot" else "full")
    resume = st is not None and st["status"] in ("running", "failed") and st["mode"] == mode
    # คีย์สุดท้ายที่บันทึกไว้ (เป็นข้อความ JSON) → แปลงกลับเป็นชนิดเดิมเพื่อใช้ใน WHERE
    after = [from_json(v, colmap[k]) for v, k in zip(json.loads(st["last_key"]), page)] if resume and st["last_key"] else None
    since = None
    if mode == "incr" and st and st["watermark"]:          # incr: อ่านตั้งแต่ watermark ล่าสุด − OVERLAP
        since = from_json(st["watermark"], colmap[t.watermark]) - OVERLAP
    if mode == "append":                                   # append: อ่านต่อจากคีย์ล่าสุดเสมอ
        after = [from_json(v, colmap[k]) for v, k in zip(json.loads(st["last_key"]), page)]
    h["mode"] = mode
    hist_start(tc, run_id, t, mode, since.isoformat() if since else None)
    log(f"{t.fq} · {mode}{' · ต่อจาก ' + st['last_key'] if after else ''}{f' · since {since}' if since else ''}")
    src = src_connect(t)
    cur = tc.cursor()
    rows0, b0 = (st["rows"], st["batches"]) if (resume or mode == "append") else (0, 0)

    if mode == "full":                                     # ครั้งแรก: ล้างแล้วโหลดตามคีย์ (ทำต่อ = ไม่ล้าง)
        if not resume:
            cur.execute(f"TRUNCATE TABLE {raw}")
        put_state(cur, t, stage="raw", mode="full", status="running", run_id=run_id,
                  **({} if resume else dict(last_key=None, rows_loaded=0, batches=0))); tc.commit()
        _, _, done = copy_batches(t, cols, page, src, tc, raw, "full", run_id, None, after, args.max_batches, h, rows0, b0)

    elif mode == "append":                                 # คืนต่อไปก็ append ต่อจากคีย์ล่าสุด
        put_state(cur, t, mode="append", status="running", run_id=run_id); tc.commit()
        _, _, done = copy_batches(t, cols, page, src, tc, raw, "append", run_id, None, after, args.max_batches, h, rows0, b0)

    elif mode == "incr":                                   # เขียนลง raw ตรงทีละ batch (ลบคีย์เดิม + ใส่ใหม่) · ไม่ใช้ stg
        put_state(cur, t, stage="raw", mode="incr", status="running", run_id=run_id,
                  **({} if resume else dict(last_key=None, rows_loaded=0, batches=0))); tc.commit()
        _, _, done = copy_batches(t, cols, page, src, tc, raw, "incr", run_id, since, after, args.max_batches, h, rows0, b0,
                                  upsert_key=key)

    else:                                                  # snapshot → stg ก่อน แล้วสลับเข้า raw ใน transaction เดียว
        if not resume:
            cur.execute(f"TRUNCATE TABLE {stg}")
            put_state(cur, t, stage="stg", mode=mode, status="running", run_id=run_id,
                      last_key=None, rows_loaded=0, batches=0); tc.commit()
        rows, _, done = copy_batches(t, cols, page, src, tc, stg, mode, run_id, None, after, args.max_batches, h, rows0, b0)
        if done:                                           # ครบแล้วค่อยสลับ → raw ไม่ว่างระหว่างโหลด
            names = ", ".join(q(c["name"]) for c in cols) + ", [_run_id]"
            cur.execute("SET XACT_ABORT ON")
            cur.execute(f"TRUNCATE TABLE {raw}")
            cur.execute(f"INSERT INTO {raw} ({names}) SELECT {names} FROM {stg}")
            put_state(cur, t, stage="raw")
            tc.commit()
            log(f"  {t.fq} สลับเข้า raw แล้ว ({rows:,} แถว)")

    if not done:
        return "partial"
    h["watermark"] = max_watermark(cur, t, raw)
    put_state(cur, t, status="done", watermark=h["watermark"], last_ok_at=NOW); tc.commit()
    return "done"


# ══ probe / dry-run (ไม่แตะปลายทาง) ═══════════════════════════════════════════════════
def probe(t, args):
    """ทดสอบโดยไม่เขียนอะไร

    --dry-run : พิมพ์ SQL ของ batch แรกออกมาดู (ไม่ต่อฐานเลย)
    --probe   : อ่าน batch แรกจากต้นทางจริง แล้วบอกว่าได้กี่แถว ใช้กี่วินาที
    """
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
    """อ่าน argument → เลือกตาราง → โหลดทีละตาราง → สรุป

    ตารางหนึ่งพัง ตารางถัดไปยังทำต่อ (บันทึก failed + ข้อความ error ไว้)
    จบแล้ว exit 1 ถ้ามีตารางพัง (Task Scheduler / run_phase1a เห็นว่ามีปัญหา) · exit 0 ถ้าไม่พัง
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--bu"); ap.add_argument("--table")
    ap.add_argument("--mode", default="auto", choices=["auto", "full", "incr", "append", "snapshot"])
    ap.add_argument("--max-batches", type=int, default=0, help="หยุดหลัง N batch (ทดสอบ) · รันใหม่ทำต่อ")
    ap.add_argument("--restart", action="store_true", help="ล้างตารางแล้วเริ่มใหม่")
    ap.add_argument("--include-waiting", action="store_true", help="รวมตารางที่ manifest ติด wait (เช่น ได้สิทธิ์ UNMASK แล้ว)")
    ap.add_argument("--run-id", type=int, default=0, help="เลขรอบ (run_phase1a ส่งให้ · ไม่ใส่ = เวลาตอนนี้ yyyymmddhhmmss)")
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
    run_id = a.run_id or new_run_id()
    tc = target_connect()                                 # ต่อเครื่อง 250 (ฐาน _db1_ เท่านั้น — lib กันเขียนผิดฐาน)
    log(f"run_id {run_id} · host {HOST} · args {vars(a)} · log file {lf}")
    failed = []
    for t in tables:
        if t.wait and not a.include_waiting:
            log(f"{t.fq} ข้าม — {t.wait}"); continue
        h = {}                                            # ตัวนับของตารางนี้ในรอบนี้
        t0 = time.time()
        try:
            status = load_table(t, a, tc, run_id, h)
            hist_end(tc, run_id, t, h, status)
            log(f"{t.fq} {status} · {h.get('rows', 0):,} แถวในรอบนี้ · {time.time() - t0:.0f}s")
        except Exception as e:                            # พัง: ยกเลิก batch ที่ค้าง · บันทึก failed · ไปตารางถัดไป
            failed.append(t.fq)
            err = f"{type(e).__name__}: {e}"
            try:
                tc.rollback()
            except Exception:
                pass
            try:
                cur = tc.cursor(); put_state(cur, t, status="failed"); tc.commit()
            except Exception:
                tc = target_connect()                     # connection หลุด → เปิดใหม่ ทำตารางถัดไปต่อ
                cur = tc.cursor(); put_state(cur, t, status="failed"); tc.commit()
            if "mode" in h:                               # เปิดแถวประวัติไปแล้ว → ปิดเป็น failed พร้อมข้อความ
                hist_end(tc, run_id, t, h, "failed", err)
            log(f"{t.fq} FAILED {err[:200]} → รันคำสั่งเดิมอีกครั้งเพื่อทำต่อ")
    log(f"จบรอบ {run_id}" + (f" · พัง {len(failed)} ตาราง: {failed}" if failed else " · ไม่มีตารางพัง"))
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
