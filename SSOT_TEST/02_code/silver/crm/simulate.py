# -*- coding: utf-8 -*-
"""
ทดสอบทั้งสาย clean → silver → gold ในหน่วยความจำ · **ไม่เขียนอะไรลง 250** (อ่าน raw_crm อย่างเดียว)

    python simulate.py                     ตารางละ 200,000 แถวแรก (ตาม id)
    python simulate.py --limit 1000000     มากขึ้น
    python simulate.py --save              เก็บผลสรุป (ไม่มีชื่อ/เบอร์) ลง _out\\simulate_<เวลา>.json

ข้อจำกัดของตัวอย่าง: ดึง "id แรก ๆ" ของแต่ละตาราง → members ที่ชี้ customer_master นอกตัวอย่างจะต่อกันไม่ได้
→ ตัวเลขซ้ำข้ามตารางของ simulate ต่ำกว่าของจริง (ใช้ตรวจว่าโค้ดทำงานถูก ไม่ใช่ประมาณผลจริง)
"""
import argparse
import json
import os
import sys
import time
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(os.path.dirname(HERE))]   # silver\crm · 02_code (ssot)
warnings.filterwarnings("ignore", message="This pattern is interpreted as a regular expression")

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import crm_config as C  # noqa: E402
from ssot.layer_common import target_connect  # noqa: E402
from crm_keys import keys_from_frame, subset  # noqa: E402
from crm_transform import RECORD_TYPE, transform  # noqa: E402
from ssot.identity import match, rule_codes, stable_ids  # noqa: E402


def run(limit, tc=None):
    """คืน (frame ที่ clean แล้ว, keys, silver_id, gold master_id, สรุป) — ใช้ใน notebook ได้"""
    tc = tc or target_connect()
    parts, summary = [], {"limit": limit, "tables": {}}
    t0 = time.time()
    for t, cfg in C.SOURCES.items():
        raw = pd.read_sql(f"SELECT TOP ({int(limit)}) {cfg['cols']} FROM raw_crm.[{t}] WITH (NOLOCK) ORDER BY id", tc)
        parts.append(transform(raw, t, cfg, 0, C.REF_YEAR))
    rec = pd.concat(parts, ignore_index=True)
    a = keys_from_frame(rec)
    summary["clean_sec"] = round(time.time() - t0)

    # SILVER: รวมคนภายในตาราง แต่ใช้บริบททั้ง BU (เบอร์/อีเมลกลาง · R6) แบบเดียวกับ run_silver.py
    s_all = dict(a)
    s_all.pop("link_t")
    lab, rr_s, st = match(s_all, scope=a["t"])
    silver, logdf, _ = stable_ids(lab, a["old_id"], 1)
    for t, cfg in C.SOURCES.items():
        m = a["t"] == cfg["code"]
        s = subset(a, m)
        summary["tables"][t] = dict(records=int(m.sum()), persons=int((s["record_type"] == 0).sum()), unique=int(len(np.unique(silver[m]))),
                                    types={RECORD_TYPE[k]: int(v) for k, v in zip(*np.unique(s["record_type"], return_counts=True))},
                                    rules={k: int(v) for k, v in pd.Series(rule_codes(rr_s[m])).value_counts().items()},
                                    shared_phone_rows=st["shared_phone_rows"], shared_email_rows=st["shared_email_rows"])

    # GOLD: ข้ามตาราง
    lab, rr, st = match(a)
    master, logdf, _ = stable_ids(lab, a["old_id"], 1)
    df = pd.DataFrame({"m": master, "t": a["t"]})
    combo = df.groupby("m").t.agg(lambda s: "+".join(C.TABLE_BY_CODE[i] for i in sorted(s.unique())))
    summary["gold"] = dict(records=int(len(a["t"])), masters=int(len(np.unique(master))),
                           rules={k[5:]: v for k, v in st.items() if k.startswith("rows_") and v},
                           combos={k: int(v) for k, v in combo.value_counts().items()},
                           silver_unique_total=int(len(np.unique(silver))))
    # ตรวจ: คนที่ silver รวมไว้ต้องอยู่ master เดียวกันเสมอ
    chk = pd.DataFrame({"s": silver, "m": master}).groupby("s").m.nunique()
    summary["gold"]["silver_split_by_gold"] = int((chk > 1).sum())

    # ทดสอบ stable id: รันซ้ำโดยใช้ผลรอบแรกเป็นเลขเดิม → ต้องได้เลขเดิมทั้งหมด
    again, log2, _ = stable_ids(lab, master, int(master.max()) + 1)
    summary["gold"]["rerun_same_ids"] = bool((again == master).all() and len(log2) == 0)
    summary["total_sec"] = round(time.time() - t0)
    return rec, a, silver, master, rr, summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=200_000)
    ap.add_argument("--save", action="store_true")
    o = ap.parse_args()
    rec, a, silver, master, rr, s = run(o.limit)
    print(f"ตัวอย่าง {o.limit:,} แถวแรก/ตาราง · ใช้เวลา {s['total_sec']}s (clean {s['clean_sec']}s)\n")
    print("SILVER (ซ้ำภายในตาราง)")
    for t, v in s["tables"].items():
        print(f"  {t:16} {v['records']:>10,} record → {v['unique']:>10,} คน · ซ้ำ {v['records'] - v['unique']:,} · "
              f"กฎ {v['rules']} · เบอร์กลาง {v['shared_phone_rows']:,} แถว")
    g = s["gold"]
    print(f"\nGOLD (ข้ามตาราง) {g['records']:,} record → silver {g['silver_unique_total']:,} → master {g['masters']:,}")
    print(f"  กฎ {g['rules']}")
    print("  คนหนึ่งมีข้อมูลใน: " + " · ".join(f"{k} {v:,}" for k, v in g["combos"].items()))
    print(f"  ตรวจ: กลุ่ม silver ที่ถูก gold แยก = {g['silver_split_by_gold']} (ต้องเป็น 0) · "
          f"รันซ้ำได้เลขเดิม = {g['rerun_same_ids']}")
    if o.save:
        os.makedirs(os.path.join(HERE, "_out"), exist_ok=True)
        p = os.path.join(HERE, "_out", f"simulate_{time.strftime('%Y%m%d_%H%M%S')}.json")
        json.dump(s, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("บันทึก", p)


if __name__ == "__main__":
    main()
