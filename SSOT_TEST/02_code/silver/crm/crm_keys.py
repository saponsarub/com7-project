# -*- coding: utf-8 -*-
"""
คีย์ที่ใช้จับคู่คนซ้ำของ CRM (ตัวจริงอยู่ใน ssot/keys.py ไฟล์นี้แค่ส่งค่าของ CRM เข้าไป)

- keys_sql()         อ่านจาก silver.v_crm_record ให้เครื่อง 250 แปลงชื่อ/อีเมลเป็นตัวเลขก่อนส่งมา
- keys_from_frame()  ทำจาก DataFrame (ใช้ทดลอง ไม่เขียนอะไรลงฐาน)
"""
import crm_config as C
from ssot import keys as K
from ssot.keys import DTYPES, subset  # noqa: F401

SRC_BU = "crm"


def keys_sql(level, table=None):
    return K.keys_sql(level, C.SOURCES, C.RECORD_VIEW, SRC_BU, table)


def keys_from_frame(df):
    return K.keys_from_frame(df, C.SOURCES)
