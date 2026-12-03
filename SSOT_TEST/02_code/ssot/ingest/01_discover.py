# -*- coding: utf-8 -*-
"""ขั้น 01 · สำรวจโครงสร้างตารางต้นทาง (อ่าน metadata อย่างเดียว ไม่แตะข้อมูลลูกค้า)

    python scripts/ssot/ingest/01_discover.py                 ทุกตารางใน manifest
    python scripts/ssot/ingest/01_discover.py --bu k2         เฉพาะ K2

ได้อะไร
  _out/schema/<bu>.<table>.json   คอลัมน์ · ชนิด · PK/unique index · จำนวนแถวโดยประมาณ (sys.partitions / information_schema)
  _out/discover_summary.json      ภาพรวม: แถว · batch ละ 50k · คีย์ที่จะใช้ · ปัญหาที่ต้องแก้ใน manifest

ไม่เขียนอะไรลงฐานใดๆ
"""
import argparse
import json
import math

from lib import OUT, SCHEMA_DIR, discover_mssql, discover_mysql, is_mysql, log, schema_path, src_connect
from manifest import BATCH, pick


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bu"); ap.add_argument("--table")
    a = ap.parse_args()
    SCHEMA_DIR.mkdir(parents=True, exist_ok=True)
    conns, summary = {}, []
    for t in pick(a.bu, a.table):
        ck = (t.profile, t.database)
        try:
            if ck not in conns:
                conns[ck] = src_connect(t, timeout=120)
            cur = conns[ck].cursor()
            sc = (discover_mysql if is_mysql(t) else discover_mssql)(t, cur)
        except Exception as e:
            summary.append(dict(table=t.fq, error=str(e)[:200])); log(t.fq, "ERROR", str(e)[:120]); continue
        if sc is None:
            summary.append(dict(table=t.fq, error="ไม่พบตาราง")); log(t.fq, "ไม่พบตาราง"); continue
        sc.update(src=t.src, profile=t.profile, mode=t.mode, watermark=t.watermark, where=t.where)
        schema_path(t).write_text(json.dumps(sc, ensure_ascii=False, indent=1), encoding="utf-8")
        names = {c["name"] for c in sc["columns"]}
        key = list(t.key or sc.get("pk") or [])
        issues = []
        if not key:
            issues.append("ไม่มี PK → ต้องใส่ key ใน manifest")
        elif not set(key) <= names:
            issues.append(f"คีย์ {key} ไม่อยู่ในตาราง")
        if t.watermark and t.watermark not in names:
            issues.append(f"ไม่มีคอลัมน์ {t.watermark}")
        summary.append(dict(table=t.fq, cat=t.cat, rows=sc["rows"], batches=math.ceil(sc["rows"] / BATCH), cols=len(sc["columns"]),
                            key=key, mode=t.mode, watermark=t.watermark, wait=t.wait, issues=issues))
        log(f"{t.fq:38} {sc['rows']:>13,} rows  {len(sc['columns']):>3} cols  key={key}  {'⚠ ' + '; '.join(issues) if issues else ''}")
    p = OUT / "discover_summary.json"
    old = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    keep = {s["table"]: s for s in old}
    keep.update({s["table"]: s for s in summary})
    p.write_text(json.dumps(list(keep.values()), ensure_ascii=False, indent=1), encoding="utf-8")
    log("→", p)


if __name__ == "__main__":
    main()
