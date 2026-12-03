# -*- coding: utf-8 -*-
"""
นับคำนำหน้า × เพศ และวันเกิด 1 ม.ค. ราย ช่วงอายุ ใน CRM — ตอบ comment ทีม 2026-11-20 (ข้อ 2 · ข้อ 3)
อ่านอย่างเดียว · ทีละ 50,000 แถวตาม id · ไม่มี SELECT * · ผลเป็นตัวเลขสรุปเท่านั้น (ไม่มีชื่อ/เบอร์)

    python crm_title_birth_counts.py                 customer_master + members
    python crm_title_birth_counts.py --max-rows 200000   ลองน้อยๆ

ผล: _out/crm_title_birth_<วันที่>.json
"""
import collections
import json
import os
import sys
import time
import warnings
from datetime import datetime

warnings.filterwarnings("ignore", message="This pattern is interpreted as a regular expression")

import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import db  # noqa: E402
from ssot.cleanse import clean_birth, clean_names, gender_std  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except AttributeError:
    pass

CHUNK = 50_000
MAX_ROWS = int(sys.argv[sys.argv.index("--max-rows") + 1]) if "--max-rows" in sys.argv else 0
SETS = {
    "customer_master": "SELECT id, first_name, last_name, gender, birth_date FROM customer_master WHERE id BETWEEN %s AND %s",
    "members": "SELECT id, title, first_name, last_name, gender, birth_date FROM members WHERE id BETWEEN %s AND %s",
}


def connect():
    return db.connect("crm", database="crm_pool_prod", timeout=600)


cn = connect()
out = {"run_at": datetime.now().isoformat(timespec="seconds"), "ref_year": 2026, "sets": {}}
for tbl, sql in SETS.items():
    cur = cn.cursor()
    cur.execute(f"SELECT MIN(id), MAX(id) FROM {tbl}")
    lo, hi = cur.fetchone()
    c = collections.Counter()
    title_std, raw_gender, xtab, marital = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    band_all, band_jan1, jan1_year = collections.Counter(), collections.Counter(), collections.Counter()
    t0, rows = time.time(), 0
    for start in range(lo, hi + 1, CHUNK):
        for attempt in range(6):
            try:
                cur.execute(sql, (start, start + CHUNK - 1))
                recs = cur.fetchall()
                break
            except Exception as err:                       # เน็ตหลุด → ต่อใหม่แล้วดึง chunk เดิม
                print(f"  retry {attempt + 1} @ {start:,}: {str(err)[:80]}", flush=True)
                time.sleep(20 * (attempt + 1))
                try:
                    cn.close()
                except Exception:
                    pass
                cn = connect()
                cur = cn.cursor()
        else:
            raise RuntimeError(f"ดึง chunk {start:,} ไม่ได้")
        if not recs:
            continue
        df = pd.DataFrame(recs, columns=[d[0] for d in cur.description])
        rows += len(df)
        nm = clean_names(df.first_name, df.last_name, df["title"].fillna("").astype(str) if "title" in df else None)
        g_src = gender_std(df.gender)
        c["rows"] += len(df)
        c["title_in_name"] += int(nm["title_in"].sum())
        c["title_any"] += int((nm["title_std"] != "").sum())
        title_std.update(nm["title_std"][nm["title_std"] != ""].tolist())
        marital.update(nm["title_marital"].replace("", "(บอกไม่ได้)")[nm["title_std"] != ""].tolist())
        raw_gender.update(df.gender.fillna("(null)").astype(str).str.strip().str[:12].tolist())
        xtab.update(f"{a or '-'}|{b or '-'}" for a, b in zip(nm["title_gender"], g_src))
        bd = clean_birth(df.birth_date)
        ok = bd["date"] > 0
        c["birth_valid"] += int(ok.sum())
        c["birth_jan1"] += int(bd["jan1"].sum())
        c["birth_invalid"] += int(bd["invalid"].sum())
        c["birth_be_fixed"] += int(bd["be_fixed"].sum())
        band_all.update(bd["age_band"][ok].tolist())
        band_jan1.update(bd["age_band"][bd["jan1"]].tolist())
        jan1_year.update((pd.Series(bd["date"])[bd["jan1"].to_numpy()] // 10000).astype(int).tolist())
        if rows and rows % 1_000_000 < CHUNK:
            print(f"  {tbl}: {rows:,} แถว · {time.time() - t0:,.0f}s", flush=True)
        if MAX_ROWS and rows >= MAX_ROWS:
            break
    out["sets"][tbl] = dict(
        counts=dict(c), title_std=dict(title_std.most_common(25)), title_marital=dict(marital),
        source_gender_values=dict(raw_gender.most_common(15)),
        title_gender_vs_source_gender=dict(sorted(xtab.items(), key=lambda x: -x[1])),
        age_band_all=dict(band_all), age_band_jan1=dict(band_jan1), jan1_by_birth_year_top=dict(jan1_year.most_common(20)),
        seconds=round(time.time() - t0))
    print(f"{tbl}: {rows:,} แถว · {time.time() - t0:,.0f}s", flush=True)

os.makedirs(os.path.join(os.path.dirname(__file__), "_out"), exist_ok=True)
path = os.path.join(os.path.dirname(__file__), "_out", f"crm_title_birth_{datetime.now():%Y%m%d}.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("บันทึก:", path)
