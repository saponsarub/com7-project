# -*- coding: utf-8 -*-
"""
make_sample.py — สร้างชุดไฟล์ตัวอย่างตาม FILE_SPEC.md (ข้อมูลแต่งขึ้น ไม่มีข้อมูลลูกค้าจริง)
ใช้ทดสอบ file_load.py และส่งให้ทีม CRM ดูเป็นตัวอย่างรูปแบบ

    python make_sample.py <โฟลเดอร์ปลายทาง> [--date 2026-12-02]
อ่านรายชื่อ/ชนิดคอลัมน์จาก raw_crm บนเครื่อง 250 (metadata อย่างเดียว)
"""
import argparse
import csv
import hashlib
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config as C                                 # noqa: E402
from common import target_connect                  # noqa: E402
from file_load import target_types                 # noqa: E402

FAKE = {"first_name": "ทดสอบ", "last_name": "ตัวอย่าง", "email": "sample@example.com", "phone": "0000000000",
        "identity_no": "0000000000000", "title": "นาย", "province": "กรุงเทพมหานคร"}


def fake(col: str, t: str, i: int):
    if col in FAKE:
        return FAKE[col]
    t = t.lower()
    if t in ("int", "bigint", "smallint", "tinyint"):
        return 900_000_000 + i if col in ("id", "member_id", "customer_master_id", "member_auth_id") else i
    if t == "bit":
        return 1
    if t in ("decimal", "numeric", "money", "float", "real"):
        return "123.45"
    if t in ("datetime", "datetime2", "smalldatetime"):
        return "2026-12-02 10:15:00"
    if t == "date":
        return "1990-01-01"
    return f"sample-{col}-{i}"


def write_csv(p: Path, header: list[str], rows: list[list]) -> dict:
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return {"name": p.name, "rows": len(rows), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--date", default=(date.today() - timedelta(days=1)).isoformat())
    a = ap.parse_args()
    day = Path(a.out) / a.date
    day.mkdir(parents=True, exist_ok=True)
    tc = target_connect()
    man = {"data_date": a.date, "created_at": datetime.now().isoformat(timespec="seconds"), "source": "crm_pool_prod", "tables": {}}
    for table, cfg in C.TABLES.items():
        types = target_types(tc, C.TARGET_SCHEMA, table)
        cols = list(types)
        rows = [[fake(c, types[c], i) for c in cols] for i in range(1, 4)]
        spec = {"mode": "full" if cfg.get("snapshot") else "delta", "files": [write_csv(day / f"{table}__001.csv", cols, rows)]}
        if cfg.get("key") and table == "members":
            spec["deletes"] = write_csv(day / f"{table}__deletes.csv", [cfg["key"]], [[900_000_999]])
        man["tables"][table] = spec
    (day / "_manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
    (day / "_SUCCESS").write_text("", encoding="utf-8")
    print("เขียนชุดตัวอย่างที่", day)


if __name__ == "__main__":
    main()
