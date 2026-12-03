# -*- coding: utf-8 -*-
"""
แปลง 1 ก้อนแถว raw_gicore → แถว silver.gicore_<ตาราง> (pandas ล้วน ไม่ต่อฐาน)

เตรียมคอลัมน์ให้เป็นชื่อมาตรฐาน แล้วใช้ตัวแปลงชุดเดียวกับ CRM (ssot/silver_record.py)
  customers  ชื่อคอลัมน์ตั้งด้วย AS ใน gicore_config แล้ว · วันเกิดแปลงเป็นเวลาไทยใน SQL แล้ว
  taxi       ชื่อเต็มช่องเดียว (customer_name) → ส่งเป็น first_name ทั้งช่อง · last_name ว่าง
             ssot/cleanse.clean_names ตัดคำนำหน้าก่อน แล้วแยกชื่อ/นามสกุลที่ช่องว่างแรกเอง ("นาย สมชาย ใจดี" → สมชาย · ใจดี)
             ใบสมัครไม่มีอีเมล / วันเกิด / เพศ
"""
from ssot.silver_record import COLUMNS, RECORD_TYPE, transform as _transform  # noqa: F401


def transform(df, src_table, cfg, clean_run_id, ref_year=2026):
    df = df.copy()
    if cfg.get("full_name"):
        df["first_name"], df["last_name"] = df.pop(cfg["full_name"]), ""
    for c in ("email", "first_name", "last_name"):
        if c not in df:
            df[c] = None
    return _transform(df, src_table, cfg, clean_run_id, ref_year)
