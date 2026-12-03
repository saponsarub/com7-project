# -*- coding: utf-8 -*-
"""
ดึง log การ query บนเครื่อง 250 ลงตาราง meta.query_log (เรียก proc meta.usp_collect_query_log)

    python collect_query_log.py              แหล่ง ring (XE Monitor_MCP_Conn ที่มีอยู่แล้ว · ต้องรันถี่ ทุก 5 นาที)
    python collect_query_log.py --file       แหล่ง file (หลังสร้าง XE ssot_query_log ลงไฟล์แล้ว · รันชั่วโมงละครั้งพอ)

ใช้ env เดียวกับงาน migrate: SSOT_TEST_USER / SSOT_TEST_PWD
ตั้งเวลา (Windows Task Scheduler บนเครื่องที่เปิดอยู่ตลอด) ทุก 5 นาที:
    schtasks /Create /TN "SSOT collect query log" /SC MINUTE /MO 5 ^
             /TR "python D:\\SSOT_TEST\\02_code\\admin\\collect_query_log.py"
ปิด:  schtasks /Change /TN "SSOT collect query log" /DISABLE
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "migrate", "crm"))
from common import target_connect  # noqa: E402  ใช้ตัวต่อเครื่อง 250 ตัวเดียวกับ migrate

source = "file" if "--file" in sys.argv else "ring"
conn = target_connect()
cur = conn.cursor()
cur.execute("EXEC meta.usp_collect_query_log @source = ?", source)
while cur.description is None and cur.nextset():   # ข้ามผลของคำสั่งย่อยใน proc
    pass
row = cur.fetchone()
conn.commit()
print(f"{row.source}: เพิ่ม {row.rows_added} แถว · ลบเก่า {row.rows_deleted} · เห็น {row.events_seen} event "
      f"({row.oldest_seen_th} → {row.newest_seen_th})")
