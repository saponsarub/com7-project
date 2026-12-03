# -*- coding: utf-8 -*-
"""
ขั้น ① CLEAN ของ GI Core — รัน**หลัง bronze** (อ่าน raw_gicore บน 250 → เขียน silver.gicore_<ตาราง>) · ไม่แตะ GI Core ต้นทาง
  raw_gicore.customers → silver.gicore_customers · raw_gicore.taxi → silver.gicore_taxi
  bronze GI Core ทุกคืน = CDC → clean เฉพาะแถวที่ bronze เขียนใหม่ (_run_id) · ครั้งแรกทั้งตาราง ~110k แถว (~5 วินาที)
  ตรรกะเดียวกับ silver/crm/run_clean.py · ตัวแปลงชุดเดียวกัน (ssot/silver_record.py)
ขั้นต่อไป: run_silver.py (ซ้ำภายในตาราง) → gold/run_gold.py (ซ้ำข้ามตาราง + ข้าม BU) · 02_code/pipeline.py รันทุกขั้นต่อกัน

    python run_clean.py                         ทุกตาราง · เฉพาะแถว raw ที่เขียนใหม่ตั้งแต่รอบ clean ก่อน (incremental)
    python run_clean.py --table taxi            ตารางเดียว
    python run_clean.py --full                  ทำใหม่ทั้งตาราง (ไม่ลบของเดิม · upsert ทับ)
    python run_clean.py --dry-run --limit 50000 ลองแปลงโดยไม่เขียนอะไร (พิมพ์สรุป) · ใช้ก่อนรันจริง

ต้องสร้างตารางก่อนครั้งแรก: python step1_create_tables.py --apply
log: logs\\ · สถานะ: meta.load_state (bu = clean_gicore) · ประวัติ: meta.load_history
"""
import argparse
import collections
import os
import sys
import time
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(os.path.dirname(HERE))]   # silver\gicore · 02_code (ssot)
warnings.filterwarnings("ignore", message="This pattern is interpreted as a regular expression")

import pandas as pd  # noqa: E402

import gicore_config as C  # noqa: E402
from ssot.layer_common import (get_state, history_end, history_start, log, new_run_id, save_state, start_log,  # noqa: E402
                          target_connect, upsert)
from gicore_transform import RECORD_TYPE, transform  # noqa: E402


def summarize(c, out):
    c["rows"] += len(out)
    for k, v in out.record_type.value_counts().items():
        c[f"type_{RECORD_TYPE[int(k)]}"] += int(v)
    c["title"] += int(out.title_std.notna().sum())
    c["gender_conflict"] += int(out.gender_conflict.astype(int).sum())
    c["phone_ok"] += int(out.phone.notna().sum())
    c["email_ok"] += int(out.email.notna().sum())
    c["birth"] += int(out.birth_date.notna().sum())
    c["birth_jan1"] += int(pd.to_numeric(out.birth_jan1, errors="coerce").fillna(0).sum())
    c["idno_ok"] += int(out.idno.notna().sum())


def run_table(tc_read, tc_write, table, run_id, full, dry, limit):
    cfg = C.SOURCES[table]
    st = get_state(tc_write, C.BU, table) if not dry else None
    since = 0 if (full or st is None) else st["last_run"]
    if not dry:
        history_start(tc_write, run_id, C.BU, table, since)
    log(f"{table}: อ่าน {C.RAW_SCHEMA}.{table} ที่ _run_id >= {since}" + (" (dry-run · ไม่เขียน)" if dry else ""))
    cur = tc_read.cursor()
    top = f"TOP ({int(limit)}) " if limit else ""
    cur.execute(f"SELECT {top}{cfg['cols']} FROM {C.RAW_SCHEMA}.[{table}] WITH (NOLOCK) WHERE _run_id >= ? ORDER BY id", since)
    names = [d[0] for d in cur.description]
    h = dict(rows=0, batches=0, read=0.0, write=0.0, last_run=since)
    c = collections.Counter()
    try:
        while True:
            t0 = time.time()
            recs = cur.fetchmany(C.BATCH_ROWS)
            if not recs:
                break
            df = pd.DataFrame.from_records(recs, columns=names)
            out = transform(df, table, cfg, run_id, C.REF_YEAR)
            t1 = time.time()
            if not dry:
                upsert(tc_write, C.TARGET[table], ["src_id"], out.drop(columns="src_table"), schema="silver")   # silver.gicore_<ตาราง>
                tc_write.commit()
            t2 = time.time()
            summarize(c, out)
            h.update(rows=h["rows"] + len(out), batches=h["batches"] + 1, read=h["read"] + t1 - t0, write=h["write"] + t2 - t1,
                     last_run=max(h["last_run"], int(df._run_id.max())))
            if h["batches"] % 20 == 0:
                log(f"  {table} {h['rows']:,} แถว · แปลง {h['read']:.0f}s · เขียน {h['write']:.0f}s")
        h["checks"] = dict(c)
        if not dry:
            save_state(tc_write, C.BU, table, "done", h["last_run"], (st or {}).get("rows", 0) + h["rows"],
                       (st or {}).get("batches", 0) + h["batches"], run_id)
            tc_write.commit()
            history_end(tc_write, run_id, C.BU, table, "done", h)
        log(f"{table}: ✓ {h['rows']:,} แถว · " + " · ".join(f"{k} {v:,}" for k, v in c.items() if k != "rows"))
        return True
    except Exception as e:
        tc_write.rollback()
        if not dry:
            history_end(tc_write, run_id, C.BU, table, "failed", h, error=f"{type(e).__name__}: {e}")
        log(f"{table}: พัง ✗ {type(e).__name__}: {e}")
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", choices=list(C.SOURCES))
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    start_log(HERE, "clean_gicore" + ("_dryrun" if a.dry_run else ""))
    run_id = new_run_id()
    log(f"clean gicore · run_id {run_id} · {'full' if a.full else 'incremental'}" + (f" · limit {a.limit:,}" if a.limit else ""))
    tc_read, tc_write = target_connect(), target_connect()          # อ่าน/เขียนแยก connection (อ่านแบบ stream)
    failed = [t for t in ([a.table] if a.table else list(C.SOURCES))
              if not run_table(tc_read, tc_write, t, run_id, a.full, a.dry_run, a.limit)]
    log("จบ" + (f" · พัง: {failed}" if failed else " · ครบทุกตาราง"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
