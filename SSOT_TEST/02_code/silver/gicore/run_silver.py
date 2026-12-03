# -*- coding: utf-8 -*-
"""
SILVER ② · GI Core · หาคนซ้ำ "ภายในตารางเดียวกัน" (customers · taxi แยกกัน) → silver_id · ตรรกะเดียวกับ silver/crm/run_silver.py

    python run_silver.py                    ทุกตาราง
    python run_silver.py --table taxi       เขียนผลเฉพาะตารางนี้ (ยังอ่านทุกตารางเพื่อใช้เป็นบริบท)

ลำดับ: run_clean.py → **run_silver.py** → 02_code\\gold\\run_gold.py   (02_code\\pipeline.py รันทุกขั้นต่อกัน)

ทำอะไร
  1. อ่านคีย์ทุกตารางของ BU จาก silver.v_gicore_record (ชื่อ/อีเมลถูก hash ฝั่ง 250 · ส่งมาแค่ตัวเลข) + silver_id เดิมจาก gold.customer_xref
  2. identity.match(scope = ตาราง): รวมคนได้เฉพาะภายในตารางเดียวกัน
     แต่นับเบอร์/อีเมลกลาง (≥ 5 ชื่อ) และเงื่อนไข R6 จาก "ทั้ง BU" แบบเดียวกับ gold
     → silver ไม่หลวมกว่า gold · คนที่ silver รวมไว้ gold ไม่แยก (แก้ 26 พ.ย. 2026 · เดิมนับทีละตาราง แล้วขัดกับ gold 1,834 กลุ่ม)
  3. identity.stable_ids(): คนเดิมได้ silver_id เดิม · กลุ่มรวม → เลขเล็กสุด · กลุ่มแตก → ส่วนใหญ่เก็บเลขเดิม · จด gold.id_merge_log (level = silver)
  4. เขียนเฉพาะแถวที่เปลี่ยน → gold.customer_xref คอลัมน์ silver_id · silver_rule  (master_id ไม่แตะ · gold เป็นคนเขียน)
"""
import argparse
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(os.path.dirname(HERE))]   # silver\gicore · 02_code (ssot)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import gicore_config as C  # noqa: E402
from gicore_keys import DTYPES, SRC_BU, keys_sql  # noqa: E402
from ssot.identity import match, rule_codes, stable_ids  # noqa: E402
from ssot.layer_common import (history_end, history_start, log, new_run_id, read_arrays, start_log, target_connect,  # noqa: E402
                               update_cols, write_log)

BU = "silver_gicore"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", choices=list(C.SOURCES))
    o = ap.parse_args()
    start_log(HERE, BU)
    run_id = new_run_id()
    tc = target_connect()
    tables = [o.table] if o.table else list(C.SOURCES)
    log(f"silver {SRC_BU} · run_id {run_id} · เขียน: {', '.join(tables)}")
    for t in tables:
        history_start(tc, run_id, BU, t, 0)
    try:
        t0 = time.time()
        a = read_arrays(tc, keys_sql("silver"), DTYPES)                  # ทุกตารางของ BU (บริบท)
        a.pop("link_t")                                                   # silver = ภายในตาราง (ไม่ต่อข้ามตาราง)
        t1 = time.time()
        lab, rr, st = match(a, scope=a["t"])
        next_id = tc.cursor().execute("SELECT ISNULL(MAX(silver_id), 0) + 1 FROM gold.customer_xref").fetchone()[0]
        new_id, logdf, _ = stable_ids(lab, a["old_id"], int(next_id))
        t2 = time.time()
        code = {C.SOURCES[t]["code"]: t for t in C.SOURCES}
        tbl = np.array([code.get(int(x)) for x in range(256)], dtype=object)[a["t"]]
        write = np.isin(tbl, tables)
        idx = np.flatnonzero(write & ((new_id != a["old_id"]) | (rr != a["old_rule"])))   # เขียนเฉพาะแถวที่เปลี่ยน
        df = pd.DataFrame({"src_bu": SRC_BU, "src_table": tbl[idx], "src_id": a["src_id"][idx], "silver_id": new_id[idx],
                           "silver_rule": rule_codes(rr[idx]), "run_id": run_id})
        update_cols(tc, "customer_xref", ["src_bu", "src_table", "src_id"], df, schema="gold")
        old_tbl = pd.Series(tbl, index=a["old_id"]).groupby(level=0).first()          # เลข silver เดิม → ตาราง
        logdf = logdf.assign(tbl=logdf.old_id.map(old_tbl))
        for t in tables:
            write_log(tc, logdf[logdf.tbl == t].drop(columns="tbl"), "silver", t, run_id)
        tc.commit()
        t3 = time.time()
        log(f"อ่าน {t1 - t0:.0f}s · จับคู่ {t2 - t1:.0f}s · เขียน {t3 - t2:.0f}s · เบอร์กลาง {st['shared_phone_rows']:,} แถว · อีเมลกลาง {st['shared_email_rows']:,} แถว (นับทั้ง BU)")
        for t in tables:
            m = tbl == t
            lg = logdf[logdf.tbl == t]
            s = dict(records=int(m.sum()), unique=int(len(np.unique(new_id[m]))), written=int((tbl[idx] == t).sum()),
                     merges=int((lg.reason == "merge").sum()), splits=int((lg.reason == "split").sum()))
            rules = {k: int(v) for k, v in pd.Series(rule_codes(rr[m])).value_counts().items()}
            log(f"{t}: {s['records']:,} record → {s['unique']:,} คน (ซ้ำ {s['records'] - s['unique']:,}) · เขียน {s['written']:,} แถว · "
                f"รวมเลขเดิม {s['merges']:,} · แยก {s['splits']:,}")
            log("   กฎ: " + " · ".join(f"{k} {v:,}" for k, v in sorted(rules.items())))
            history_end(tc, run_id, BU, t, "done", dict(rows=s["records"], read=t1 - t0, write=t3 - t2, checks={**s, "rules": rules}))
    except Exception as e:
        tc.rollback()
        log(f"พัง ✗ {type(e).__name__}: {str(e)[:300]}")
        for t in tables:
            try:
                history_end(tc, run_id, BU, t, "failed", {}, f"{type(e).__name__}: {e}")
            except Exception:
                pass
        sys.exit(1)
    log("จบ")


if __name__ == "__main__":
    main()
