# -*- coding: utf-8 -*-
"""
ขั้น clean ของ CRM: อ่าน raw_crm บนเครื่อง 250 แล้วเขียนค่าที่ clean แล้วลง silver.crm_<ตาราง>

    raw_crm.customer_master -> silver.crm_customer_master
    raw_crm.members         -> silver.crm_members
    raw_crm.member_auth     -> silver.crm_member_auth

วิธีใช้:
    python run_clean.py                          ทุกตาราง เฉพาะแถวที่เข้ามาใหม่ตั้งแต่รอบก่อน
    python run_clean.py --table members          ตารางเดียว
    python run_clean.py --full                   ทำใหม่ทั้งตาราง (เขียนทับ ไม่ลบของเดิม)
    python run_clean.py --dry-run --limit 50000  ลองแปลงโดยไม่เขียนอะไร

ครั้งแรกต้องสร้างตารางก่อน: python step1_create_tables.py --apply
ขั้นต่อไป: run_silver.py
"""
import argparse
import collections
import os
import sys
import time
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
CODE_DIR = os.path.dirname(os.path.dirname(HERE))  # 02_code
sys.path[:0] = [HERE, CODE_DIR]
warnings.filterwarnings("ignore", message="This pattern is interpreted as a regular expression")

import pandas as pd  # noqa: E402

import crm_config as C  # noqa: E402
from crm_transform import RECORD_TYPE, transform  # noqa: E402
from ssot.layer_common import (get_state, history_end, history_start, log, new_run_id, save_state, start_log,  # noqa: E402
                               target_connect, upsert)


def add_counts(counts, out):
    """นับสรุปของก้อนนี้ (ใช้ดูคุณภาพข้อมูลใน log)"""
    counts["rows"] += len(out)
    for record_type, n in out.record_type.value_counts().items():
        counts[f"type_{RECORD_TYPE[int(record_type)]}"] += int(n)
    counts["title"] += int(out.title_std.notna().sum())
    counts["gender_conflict"] += int(out.gender_conflict.astype(int).sum())
    counts["phone_ok"] += int(out.phone.notna().sum())
    counts["email_ok"] += int(out.email.notna().sum())
    counts["birth"] += int(out.birth_date.notna().sum())
    counts["birth_jan1"] += int(pd.to_numeric(out.birth_jan1, errors="coerce").fillna(0).sum())
    counts["idno_ok"] += int(out.idno.notna().sum())


RETRIES = 5                     # เน็ตหลุดกลางก้อน → ต่อใหม่แล้วทำก้อนนั้นซ้ำ ได้กี่ครั้ง
NET_STATES = ("08S01", "08001", "08S02", "HYT00", "HYT01")   # SQLSTATE ที่แปลว่าการเชื่อมต่อมีปัญหา


class Conns:
    """connection อ่าน + เขียนไปเครื่อง 250 · reset() = ทิ้งของเก่าแล้วต่อใหม่ทั้งคู่"""

    def __init__(self):
        self.read = self.write = None
        self.reset()

    def reset(self):
        for c in (self.read, self.write):
            try:
                if c is not None:
                    c.close()
            except Exception:
                pass
        self.read, self.write = target_connect(), target_connect()


def is_network_error(e):
    import pyodbc
    return isinstance(e, pyodbc.Error) and bool(e.args) and str(e.args[0]) in NET_STATES


def with_retry(conns, what, fn):
    """เรียก fn() · ถ้าเน็ตหลุด ต่อใหม่แล้วเรียกซ้ำ (รอ 10 · 30 · 60 · 120 วินาที) · error อื่นโยนต่อทันที"""
    for attempt in range(1, RETRIES + 1):
        try:
            return fn()
        except Exception as e:
            if not is_network_error(e) or attempt == RETRIES:
                raise
            wait = (10, 30, 60, 120, 120)[attempt - 1]
            log(f"  {what}: การเชื่อมต่อหลุด ({str(e.args[0])}) → รอ {wait}s แล้วต่อใหม่ ครั้งที่ {attempt}/{RETRIES - 1}")
            time.sleep(wait)
            conns.reset()


def clean_table(conns, table, run_id, full, dry_run, limit):
    """clean 1 ตาราง คืน True ถ้าสำเร็จ
    อ่านทีละก้อนตาม id (query สั้นทีละก้อน ไม่ถือ query ยาวค้างไว้) · เน็ตหลุด → ต่อใหม่แล้วทำก้อนนั้นซ้ำ
    เขียนแบบ upsert ตาม src_id จึงทำก้อนซ้ำได้โดยไม่เกิดแถวซ้ำ"""
    cfg = C.SOURCES[table]
    stats = dict(rows=0, batches=0, read=0.0, write=0.0, last_run=0)
    counts = collections.Counter()
    try:
        state = None if dry_run else with_retry(conns, table, lambda: get_state(conns.write, C.BU, table))
        since = 0 if (full or state is None) else state["last_run"]
        stats["last_run"] = since
        if not dry_run:
            with_retry(conns, table, lambda: history_start(conns.write, run_id, C.BU, table, since))
        note = " (dry-run · ไม่เขียน)" if dry_run else ""
        log(f"{table}: อ่าน raw_crm.{table} ที่ _run_id >= {since}{note}")

        last_id = -1
        while True:
            n = C.BATCH_ROWS if not limit else min(C.BATCH_ROWS, int(limit) - stats["rows"])
            if n <= 0:
                break
            sql = (f"SELECT TOP ({n}) {cfg['cols']} FROM raw_crm.[{table}] WITH (NOLOCK) "
                   f"WHERE _run_id >= ? AND id > ? ORDER BY id")
            t0 = time.time()

            def read_batch():
                cur = conns.read.cursor()
                cur.execute(sql, since, last_id)
                return [d[0] for d in cur.description], cur.fetchall()

            col_names, records = with_retry(conns, f"{table} อ่านต่อจาก id {last_id}", read_batch)
            if not records:
                break
            df = pd.DataFrame.from_records(records, columns=col_names)
            out = transform(df, table, cfg, run_id, C.REF_YEAR)
            t1 = time.time()
            if not dry_run:
                def write_batch():
                    try:
                        upsert(conns.write, C.TARGET[table], ["src_id"], out.drop(columns="src_table"), schema="silver")
                        conns.write.commit()
                    except Exception:
                        try:
                            conns.write.rollback()
                        except Exception:
                            pass
                        raise
                with_retry(conns, f"{table} เขียนก้อน id ≤ {int(df.id.max())}", write_batch)
            t2 = time.time()

            last_id = int(df.id.max())
            add_counts(counts, out)
            stats["rows"] += len(out)
            stats["batches"] += 1
            stats["read"] += t1 - t0
            stats["write"] += t2 - t1
            stats["last_run"] = max(stats["last_run"], int(df._run_id.max()))
            if stats["batches"] % 20 == 0:
                log(f"  {table} {stats['rows']:,} แถว · แปลง {stats['read']:.0f}s · เขียน {stats['write']:.0f}s")
            if len(records) < n:
                break

        stats["checks"] = dict(counts)
        if not dry_run:
            old = state or {}

            def finish():
                save_state(conns.write, C.BU, table, "done", stats["last_run"],
                           old.get("rows", 0) + stats["rows"], old.get("batches", 0) + stats["batches"], run_id)
                conns.write.commit()
                history_end(conns.write, run_id, C.BU, table, "done", stats)
            with_retry(conns, f"{table} บันทึกสถานะ", finish)
        summary = " · ".join(f"{k} {v:,}" for k, v in counts.items() if k != "rows")
        log(f"{table}: เสร็จ {stats['rows']:,} แถว · {summary}")
        return True

    except Exception as e:
        log(f"{table}: ล้ม {type(e).__name__}: {e}")
        try:                                   # connection อาจตายไปแล้ว → ต่อใหม่ก่อนบันทึกว่าล้ม
            conns.reset()
            if not dry_run:
                history_end(conns.write, run_id, C.BU, table, "failed", stats, error=f"{type(e).__name__}: {e}")
        except Exception as e2:
            log(f"{table}: บันทึกสถานะล้มไม่ได้ ({type(e2).__name__}) — ตารางถัดไปจะลองต่อใหม่")
        return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--table", choices=list(C.SOURCES))
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    start_log(HERE, "clean_crm" + ("_dryrun" if args.dry_run else ""))
    run_id = new_run_id()
    mode = "full" if args.full else "incremental"
    limit_note = f" · limit {args.limit:,}" if args.limit else ""
    log(f"clean crm · run_id {run_id} · {mode}{limit_note}")

    # 2 connection แยกอ่านกับเขียน · หลุดเมื่อไหร่ต่อใหม่ทั้งคู่ (Conns.reset)
    conns = Conns()

    tables = [args.table] if args.table else list(C.SOURCES)
    failed = []
    for table in tables:
        ok = clean_table(conns, table, run_id, args.full, args.dry_run, args.limit)
        if not ok:
            failed.append(table)

    if failed:
        log(f"จบ · ตารางที่ล้ม: {failed}")
        sys.exit(1)
    log("จบ · ครบทุกตาราง")
    sys.exit(0)


if __name__ == "__main__":
    main()
