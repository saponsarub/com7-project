# -*- coding: utf-8 -*-
"""คีย์สำหรับจับคู่ของ GI Core — ตัวจริงอยู่ที่ ssot/keys.py (ชุดเดียวกับ CRM) · ไฟล์นี้แค่ใส่ค่าของ GI Core"""
import gicore_config as C
from ssot import keys as K
from ssot.keys import DTYPES, subset  # noqa: F401

SRC_BU = C.SRC_BU


def keys_sql(level, table=None):
    return K.keys_sql(level, C.SOURCES, C.RECORD_VIEW, SRC_BU, table)


def keys_from_frame(df):
    return K.keys_from_frame(df, C.SOURCES)
