# -*- coding: utf-8 -*-
"""ขั้น 02 · สร้างตาราง RAW ปลายทางจากโครงสร้างต้นทาง (ผลของ 01_discover)

    python scripts/ssot/ingest/02_create_raw_tables.py                เขียน DDL ลง _out/ddl_phase1a.sql ให้ตรวจก่อน (ไม่แตะเครื่อง 250)
    python scripts/ssot/ingest/02_create_raw_tables.py --apply        สร้างจริง (IF NOT EXISTS · ไม่ลบของเดิม)
    python scripts/ssot/ingest/02_create_raw_tables.py --bu k2 --apply

กติกา
  - ชื่อ/ลำดับคอลัมน์เหมือนต้นทาง · ข้อความทั้งหมดเป็น nvarchar (กันภาษาไทยเพี้ยน) · datetime → datetime2
  - ตัดคอลัมน์ binary/รูป (image · varbinary · timestamp)
  - เพิ่ม 2 คอลัมน์ระบบ: _run_id (รอบที่โหลด) · _ingest_time (เวลาที่ ingest แถวนั้น)
  - clustered index ตามคีย์ (ไม่ unique — ตรวจซ้ำใน 04_validate แทน เพื่อไม่ให้ batch ล้มกลางทาง)
  - ตาราง stg.<bu>__<table> สร้างเฉพาะตารางโหมด snapshot (โหลดทั้งตารางแล้วสลับ) · incr เขียนลง raw ตรง
"""
import argparse

from lib import OUT, columns_of, is_mysql, load_schema, log, page_of, q, start_log, target_connect, target_type
from manifest import pick


def ddl(t, schema_name, table_name):
    sc = load_schema(t)
    cols = columns_of(t, sc)
    lines = [f"    {q(c['name'])} {target_type(c, is_mysql(t))} NULL" for c in cols]
    lines += ["    [_run_id] bigint NULL", "    [_ingest_time] datetime2(3) NOT NULL DEFAULT SYSDATETIME()"]
    fq = f"{schema_name}.{q(table_name)}"
    ix = ", ".join(q(k) for k in page_of(t, sc))
    return (f"IF OBJECT_ID(N'{schema_name}.{table_name}') IS NULL\nBEGIN\n"
            f"CREATE TABLE {fq} (\n" + ",\n".join(lines) + "\n);\n"
            f"CREATE CLUSTERED INDEX CIX_{table_name} ON {fq} ({ix});\nEND")


def statements(tables):
    for t in tables:
        yield t, ddl(t, f"raw_{t.bu}", t.name)
        if t.mode == "snapshot":
            yield t, ddl(t, "stg", f"{t.bu}__{t.name}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bu"); ap.add_argument("--table")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    st = list(statements(pick(a.bu, a.table)))
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / "ddl_phase1a.sql"
    p.write_text("\n\n".join(s + "\nGO" for _, s in st), encoding="utf-8")
    log(f"DDL {len(st)} ตาราง → {p}")
    if not a.apply:
        log("DRY RUN — ใส่ --apply เพื่อสร้างจริงบนเครื่อง 250"); return
    start_log("02_create_raw_tables")
    cn = target_connect(autocommit=True)
    for t, s in st:
        cn.cursor().execute(s)
        log("ok", s.splitlines()[0][18:80])


if __name__ == "__main__":
    main()
