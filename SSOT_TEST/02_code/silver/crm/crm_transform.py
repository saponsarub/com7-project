# -*- coding: utf-8 -*-
"""
แปลง 1 ก้อนแถว raw_crm → แถว silver.crm_<ตาราง> — ใช้ทั้งใน run_clean.py · simulate.py · notebook

ตัวแปลงจริงย้ายไป ssot/silver_record.py แล้ว (26 พ.ย. 2026 · ใช้ชุดเดียวกับ GI Core และ BU ถัดไป)
คอลัมน์ raw_crm ใช้ชื่อมาตรฐานอยู่แล้ว (id · first_name · last_name · phone · email · birth_date · gender) → ส่งเข้า transform ได้ตรง ๆ
"""
from ssot.silver_record import COLUMNS, RECORD_TYPE, transform  # noqa: F401
