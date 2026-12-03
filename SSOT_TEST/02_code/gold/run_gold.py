# -*- coding: utf-8 -*-
"""
ขั้น gold: หาคนซ้ำข้ามตารางและข้ามระบบ (BU) ให้ทุก record ของคนเดียวกันได้ master_id เดียวกัน
แล้วสร้าง gold.customer_master (1 แถวต่อ 1 คน รวมทุก BU)

วิธีใช้:
    python run_gold.py                จับคู่ + เขียน gold.customer_xref + สร้าง gold.customer_master ใหม่
    python run_gold.py --no-master    ไม่สร้าง gold.customer_master (ใช้ทดสอบ)
    python run_gold.py --bu crm       เฉพาะ BU เดียว (ใช้ทดสอบ)

BU ที่รวม (ต้องมี view silver.v_<bu>_record บนเครื่อง 250 แล้ว):
    crm     customer_master, members, member_auth
    gicore  customers, taxi

ขั้นตอน:
1. อ่านคีย์ของทุก record ทุก BU และ master_id เดิม
2. จับคู่ด้วยกฎ R0-R7 (ลิงก์ของระบบต้นทางต้องมีชื่อหรือเลขบัตรตรงด้วย เบอร์/อีเมลอย่างเดียวไม่นับ)
3. คนเดิมได้ master_id เดิม กลุ่มที่รวม/แยกจดใน gold.id_merge_log
4. เขียนเฉพาะแถวที่เปลี่ยนลง gold.customer_xref และเขียนตารางอธิบายกฎ gold.match_rule
5. สร้าง gold.customer_master ใหม่ (ค่าที่ดีที่สุดของแต่ละคน + crm_id / cuscode หลัก)

ตามหาเลขคนจากเลขเดิม:
    SELECT master_id FROM gold.customer_xref WHERE src_bu = 'crm' AND src_table = 'members' AND src_id = <เลขเดิม>
    SELECT new_id FROM gold.id_merge_log WHERE old_id = <master_id เก่า>
"""
import argparse
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CODE_DIR = os.path.dirname(HERE)  # 02_code
sys.path[:0] = [os.path.join(CODE_DIR, "silver", "crm"), os.path.join(CODE_DIR, "silver", "gicore"), CODE_DIR]

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import crm_config  # noqa: E402
import crm_keys  # noqa: E402
import gicore_config  # noqa: E402
import gicore_keys  # noqa: E402
from ssot.identity import layer_codes, match, rule_codes, stable_ids, write_rule_ref  # noqa: E402
from ssot.keys import DTYPES, concat  # noqa: E402
from ssot.layer_common import (history_end, history_start, log, new_run_id, read_arrays, start_log, target_connect,  # noqa: E402
                               update_cols, write_log)
from ssot.survivor import ID_COLS_ALTER, gold_ids_sql, gold_master_sql  # noqa: E402

BU = "gold"

# BU ที่รองรับ (เพิ่ม BU ใหม่ที่นี่)
BUS = {
    "crm": (crm_config, crm_keys),
    "gicore": (gicore_config, gicore_keys),
}

# ลำดับความน่าเชื่อถือเวลาเลือกค่าตัวแทนของคน (เลขน้อยเชื่อก่อน)
#   CRM member_auth (ยืนยันด้วยเลขบัตร) > CRM members > GI customers > CRM customer_master (ชื่อในบิล) > GI taxi
PRIORITY = {
    "crm": {"member_auth": 1, "members": 2, "customer_master": 4},
    "gicore": {"customers": 3, "taxi": 5},
}


def active_bus(tc, only=None):
    """BU ที่มีชั้น silver บนเครื่อง 250 แล้ว"""
    cur = tc.cursor()
    result = []
    for bu, (cfg, _) in BUS.items():
        if only is not None and bu != only:
            continue
        if cur.execute("SELECT OBJECT_ID(?)", cfg.RECORD_VIEW).fetchone()[0]:
            result.append(bu)
    return result


def code_maps(bus):
    """แปลงรหัสตาราง (ตัวเลข) เป็นชื่อ BU และชื่อตาราง"""
    bu_of = np.full(256, None, dtype=object)
    table_of = np.full(256, None, dtype=object)
    for bu in bus:
        for table, cfg in BUS[bu][0].SOURCES.items():
            bu_of[cfg["code"]] = bu
            table_of[cfg["code"]] = table
    return bu_of, table_of


def overlap(keys, new_id, bus):
    """นับว่าคนหนึ่งคนมีข้อมูลอยู่ในตารางไหนบ้าง คืน Series: ชุดตาราง -> จำนวนคน"""
    bu_of, table_of = code_maps(bus)
    codes = np.unique(keys["t"]).astype(int)

    # ให้แต่ละตารางเป็น 1 bit แล้ว OR รวมต่อคน
    bit_of_code = np.zeros(256, "i8")
    bit_of_code[codes] = 1 << np.arange(len(codes))
    bits = bit_of_code[keys["t"].astype(int)]
    order = np.argsort(new_id, kind="stable")
    sorted_ids = new_id[order]
    starts = np.flatnonzero(np.r_[True, sorted_ids[1:] != sorted_ids[:-1]])
    bits_per_person = np.bitwise_or.reduceat(bits[order], starts)
    values, counts = np.unique(bits_per_person, return_counts=True)

    def label(value):
        names = [f"{bu_of[c]}.{table_of[c]}" for i, c in enumerate(codes) if value >> i & 1]
        return " + ".join(names)

    labels = [label(int(v)) for v in values]
    return pd.Series(counts, index=labels).sort_values(ascending=False)


def build_customer_master(tc, run_id, bus):
    """สร้าง gold.customer_master ใหม่ทั้งตาราง"""
    t0 = time.time()
    cur = tc.cursor()
    cur.execute(ID_COLS_ALTER)  # ตารางเก่าที่ยังไม่มีคอลัมน์ crm_id / cuscode จะถูกเพิ่มให้
    cur.execute("TRUNCATE TABLE gold.customer_master")
    parts = [(bu, BUS[bu][0].RECORD_VIEW, PRIORITY[bu]) for bu in bus]
    cur.execute(gold_master_sql(run_id, parts))
    if "crm" in bus:
        cur.execute(gold_ids_sql())  # crm_id และ cuscode หลักของแต่ละคน
    tc.commit()

    sql = "SELECT COUNT_BIG(*), COUNT_BIG(crm_id), COUNT_BIG(cuscode) FROM gold.customer_master"
    total, with_crm_id, with_cuscode = cur.execute(sql).fetchall()[0]
    cur.close()  # ต้องปิด ไม่งั้นคำสั่งถัดไปบน connection นี้จะเจอ "Connection is busy"
    log(f"gold.customer_master: {total:,} คน · มี crm_id {with_crm_id:,} · มี cuscode {with_cuscode:,} · {time.time() - t0:.0f}s")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-master", action="store_true")
    parser.add_argument("--bu", choices=list(BUS))
    args = parser.parse_args()

    start_log(HERE, "gold")
    run_id = new_run_id()
    tc = target_connect()
    bus = active_bus(tc, args.bu)
    bu_text = " · ".join(f"{bu} {len(BUS[bu][0].SOURCES)} ตาราง" for bu in bus)
    log(f"gold · run_id {run_id} · BU: {bu_text}")
    history_start(tc, run_id, BU, "customer", 0)

    try:
        # 1. อ่านคีย์ของทุก BU
        t0 = time.time()
        keys = concat([read_arrays(tc, BUS[bu][1].keys_sql("gold"), DTYPES, say=None) for bu in bus])
        t1 = time.time()

        # 2. จับคู่
        labels, rule_rank, stats = match(keys)

        # 3. ให้เลข master_id ที่คงที่ข้ามรอบ
        next_id = tc.cursor().execute("SELECT ISNULL(MAX(master_id), 0) + 1 FROM gold.customer_xref").fetchone()[0]
        new_id, merge_log, _ = stable_ids(labels, keys["old_id"], int(next_id))
        t2 = time.time()

        # 4. เขียนเฉพาะแถวที่เปลี่ยน
        changed = np.flatnonzero((new_id != keys["old_id"]) | (rule_rank != keys["old_rule"]))
        bu_of, table_of = code_maps(bus)
        df = pd.DataFrame({
            "src_bu": bu_of[keys["t"][changed]],
            "src_table": table_of[keys["t"][changed]],
            "src_id": keys["src_id"][changed],
            "master_id": new_id[changed],
            "match_rule": rule_codes(rule_rank[changed]),
            "match_layer": layer_codes(rule_rank[changed]),
            "run_id": run_id,
        })
        update_cols(tc, "customer_xref", ["src_bu", "src_table", "src_id"], df, schema="gold")
        write_log(tc, merge_log, "gold", None, run_id)
        write_rule_ref(tc.cursor())  # ตาราง gold.match_rule อธิบายรหัสกฎ
        tc.commit()
        t3 = time.time()

        unique = int(len(np.unique(new_id)))
        has_log = len(merge_log) > 0
        stats.update(
            written=len(df),
            unique=unique,
            merges=int((merge_log.reason == "merge").sum()) if has_log else 0,
            splits=int((merge_log.reason == "split").sum()) if has_log else 0,
        )
        log(f"{stats['records']:,} record → {unique:,} คน (master_id) · ซ้ำ {stats['records'] - unique:,} · "
            f"เขียน xref {len(df):,} แถว · รวมเลขเดิม {stats['merges']:,} · แยก {stats['splits']:,} · "
            f"อ่าน {t1 - t0:.0f}s · จับคู่ {t2 - t1:.0f}s · เขียน {t3 - t2:.0f}s")
        rule_text = " · ".join(f"{k[5:]} {v:,}" for k, v in stats.items() if k.startswith("rows_") and v)
        log(f"   กฎ: {rule_text}")
        overlap_text = " · ".join(f"{k} {v:,}" for k, v in overlap(keys, new_id, bus).items())
        log(f"   คนหนึ่งมีข้อมูลใน: {overlap_text}")

        # 5. สร้าง gold.customer_master
        if not args.no_master:
            build_customer_master(tc, run_id, bus)

        history_end(tc, run_id, BU, "customer", "done", dict(rows=stats["records"], read=t1 - t0, write=t3 - t2, checks=stats))

    except Exception as e:
        tc.rollback()
        log(f"ล้ม {type(e).__name__}: {str(e)[:300]}")
        history_end(tc, run_id, BU, "customer", "failed", {}, f"{type(e).__name__}: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
