# -*- coding: utf-8 -*-
"""
ขั้น silver ของ CRM: หาคนซ้ำภายในตารางเดียวกัน (customer_master, members, member_auth แยกกัน) แล้วให้เลข silver_id

วิธีใช้:
    python run_silver.py                    ทุกตาราง
    python run_silver.py --table members    เขียนผลเฉพาะตารางนี้ (ยังอ่านทุกตารางเพื่อนับเบอร์/อีเมลกลาง)

ขั้นตอน:
1. อ่านคีย์ของทุกตารางจาก silver.v_crm_record และ silver_id เดิมจาก gold.customer_xref
2. จับคู่โดยให้รวมได้เฉพาะในตารางเดียวกัน แต่นับเบอร์/อีเมลกลางจากข้อมูลทั้ง CRM (แบบเดียวกับ gold)
3. คนเดิมได้ silver_id เดิม กลุ่มที่รวมหรือแยกจดไว้ใน gold.id_merge_log
4. เขียนเฉพาะแถวที่เปลี่ยนลง gold.customer_xref (คอลัมน์ silver_id, silver_rule)

ขั้นก่อนหน้า: run_clean.py  ขั้นต่อไป: 02_code/gold/run_gold.py
"""
import argparse
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CODE_DIR = os.path.dirname(os.path.dirname(HERE))  # 02_code
sys.path[:0] = [HERE, CODE_DIR]

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import crm_config as C  # noqa: E402
from crm_keys import DTYPES, SRC_BU, keys_sql  # noqa: E402
from ssot.identity import match, rule_codes, stable_ids  # noqa: E402
from ssot.layer_common import (history_end, history_start, log, new_run_id, read_arrays, start_log, target_connect,  # noqa: E402
                               update_cols, write_log)

BU = "silver_crm"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--table", choices=list(C.SOURCES))
    args = parser.parse_args()

    start_log(HERE, BU)
    run_id = new_run_id()
    tc = target_connect()
    tables = [args.table] if args.table else list(C.SOURCES)
    log(f"silver {SRC_BU} · run_id {run_id} · เขียน: {', '.join(tables)}")
    for table in tables:
        history_start(tc, run_id, BU, table, 0)

    try:
        # 1. อ่านคีย์ของทุกตาราง
        t0 = time.time()
        keys = read_arrays(tc, keys_sql("silver"), DTYPES)
        keys.pop("link_t")  # silver รวมได้แค่ในตารางเดียวกัน ไม่ต่อข้ามตาราง
        t1 = time.time()

        # 2. จับคู่ (รวมได้เฉพาะแถวที่ตารางเดียวกัน)
        labels, rule_rank, match_stats = match(keys, scope=keys["t"])

        # 3. ให้เลข silver_id ที่คงที่ข้ามรอบ
        next_id = tc.cursor().execute("SELECT ISNULL(MAX(silver_id), 0) + 1 FROM gold.customer_xref").fetchone()[0]
        new_id, merge_log, _ = stable_ids(labels, keys["old_id"], int(next_id))
        t2 = time.time()

        # 4. เขียนเฉพาะแถวที่เปลี่ยน
        table_of_code = {C.SOURCES[t]["code"]: t for t in C.SOURCES}
        code_lookup = np.array([table_of_code.get(int(x)) for x in range(256)], dtype=object)
        row_table = code_lookup[keys["t"]]
        in_scope = np.isin(row_table, tables)
        changed = (new_id != keys["old_id"]) | (rule_rank != keys["old_rule"])
        idx = np.flatnonzero(in_scope & changed)

        df = pd.DataFrame({
            "src_bu": SRC_BU,
            "src_table": row_table[idx],
            "src_id": keys["src_id"][idx],
            "silver_id": new_id[idx],
            "silver_rule": rule_codes(rule_rank[idx]),
            "run_id": run_id,
        })
        update_cols(tc, "customer_xref", ["src_bu", "src_table", "src_id"], df, schema="gold")

        # จดเลขที่ถูกรวม/แยก แยกตามตาราง (หาตารางจาก silver_id เดิม)
        table_of_old_id = pd.Series(row_table, index=keys["old_id"]).groupby(level=0).first()
        merge_log = merge_log.assign(tbl=merge_log.old_id.map(table_of_old_id))
        for table in tables:
            write_log(tc, merge_log[merge_log.tbl == table].drop(columns="tbl"), "silver", table, run_id)
        tc.commit()
        t3 = time.time()

        log(f"อ่าน {t1 - t0:.0f}s · จับคู่ {t2 - t1:.0f}s · เขียน {t3 - t2:.0f}s · "
            f"เบอร์กลาง {match_stats['shared_phone_rows']:,} แถว · อีเมลกลาง {match_stats['shared_email_rows']:,} แถว (นับทั้ง BU)")

        # สรุปรายตาราง
        for table in tables:
            mask = row_table == table
            table_log = merge_log[merge_log.tbl == table]
            summary = dict(
                records=int(mask.sum()),
                unique=int(len(np.unique(new_id[mask]))),
                written=int((row_table[idx] == table).sum()),
                merges=int((table_log.reason == "merge").sum()),
                splits=int((table_log.reason == "split").sum()),
            )
            rules = {k: int(v) for k, v in pd.Series(rule_codes(rule_rank[mask])).value_counts().items()}
            log(f"{table}: {summary['records']:,} record → {summary['unique']:,} คน "
                f"(ซ้ำ {summary['records'] - summary['unique']:,}) · เขียน {summary['written']:,} แถว · "
                f"รวมเลขเดิม {summary['merges']:,} · แยก {summary['splits']:,}")
            log("   กฎ: " + " · ".join(f"{k} {v:,}" for k, v in sorted(rules.items())))
            history_end(tc, run_id, BU, table, "done",
                        dict(rows=summary["records"], read=t1 - t0, write=t3 - t2, checks={**summary, "rules": rules}))

    except Exception as e:
        tc.rollback()
        log(f"ล้ม {type(e).__name__}: {str(e)[:300]}")
        for table in tables:
            try:
                history_end(tc, run_id, BU, table, "failed", {}, f"{type(e).__name__}: {e}")
            except Exception:
                pass
        sys.exit(1)

    log("จบ")


if __name__ == "__main__":
    main()
