# -*- coding: utf-8 -*-
"""ต่อฐาน EV GI แบบเบา: connection เดียว · session อ่านอย่างเดียว · จำกัดเวลา query · หน่วงระหว่าง query"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import db  # noqa: E402

OUT = Path(__file__).parent / "_out"
OUT.mkdir(exist_ok=True)
PAUSE = 0.5          # วินาที · พักระหว่าง query ไม่ให้ยิงติดกัน
MAX_MS = 30000       # MySQL ตัด SELECT ที่นานเกิน 30 วินาที


def connect(database=None):
    cn = db.connect("evgi", database=database, timeout=60)
    with cn.cursor() as c:
        c.execute("SET SESSION TRANSACTION READ ONLY")
        c.execute(f"SET SESSION MAX_EXECUTION_TIME = {MAX_MS}")
    return cn


def q(cn, sql, params=None):
    """รัน 1 query แล้วพัก · คืน (columns, rows)"""
    t0 = time.time()
    with cn.cursor() as c:
        c.execute(sql, params)
        rows = c.fetchall()
        cols = [d[0] for d in c.description] if c.description else []
    time.sleep(PAUSE)
    q.last_sec = time.time() - t0
    return cols, rows
