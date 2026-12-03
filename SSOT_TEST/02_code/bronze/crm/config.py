# -*- coding: utf-8 -*-
"""
ค่าตั้งของการดึงข้อมูล CRM ไปเครื่อง 250

ต้นทาง:  CRM (MySQL ฐาน crm_pool_prod) อ่านอย่างเดียว
ปลายทาง: เครื่อง 250 ฐาน _db1_... schema raw_crm (ข้อมูล) และ meta (สถานะ)
รหัสผ่านอ่านจาก environment variable เท่านั้น ห้ามเขียนลงไฟล์นี้
"""
import os

# ต้นทาง CRM
CRM_HOST = os.environ.get("CRM_SERVER", "crm-pool-th.cluster-ro-cx0g8ua8mgxl.ap-southeast-7.rds.amazonaws.com")
CRM_PORT = int(os.environ.get("CRM_PORT", "3306"))
CRM_DATABASE = "crm_pool_prod"
CRM_USER_ENV = "CRM_USER"
CRM_PWD_ENV = "CRM_PWD"

# ปลายทาง เครื่อง 250
TARGET_SERVER = os.environ.get("SSOT_TEST_SERVER", "192.168.43.250,18963")
TARGET_DATABASE = os.environ.get("SSOT_TEST_DB", "_db1_3f9c2a7e-8b41-4d6f-9c25-1a7e5c0d2b8f")
TARGET_USER_ENV = "SSOT_TEST_USER"
TARGET_PWD_ENV = "SSOT_TEST_PWD"
TARGET_SCHEMA = "raw_crm"
ODBC_DRIVER = os.environ.get("ODBC_DRIVER", "ODBC Driver 18 for SQL Server")
BU = "crm"  # ชื่อระบบที่ใช้ในตาราง meta

# ขนาดการดึง
BATCH_ROWS = 50_000     # ครั้งละกี่แถว (CRM ให้ไม่เกิน 50,000)
MAX_ROWS_PER_RUN = 0    # โหลดครั้งแรก: รอบละไม่เกินกี่แถวต่อตาราง (0 = ไม่จำกัด) สั่งเฉพาะครั้งได้ด้วย --max-rows

# ตารางที่ดึง
#   key           คอลัมน์ id ใช้เรียงและจำว่าดึงถึงไหน
#   cdc_col       คอลัมน์เวลา ใช้หาแถวที่แก้ไข (ต้องมี index ที่ CRM)
#   overlap_days  ย้อนอ่านกี่วันจากรอบก่อน กันข้อมูลตกหล่น (แถวที่อ่านซ้ำจะถูกแทนที่ ไม่ซ้ำ)
#   snapshot      True = ไม่มี id / คอลัมน์เวลาให้อ่าน → โหลดใหม่ทั้งตารางทุกคืน (snapshot.py) · index = คอลัมน์ทำ clustered index
TABLES = {
    "customer_master":           dict(key="id", cdc_col="updated_at", overlap_days=1),
    "members":                   dict(key="id", cdc_col="updated_at", overlap_days=1),
    "member_auth":               dict(key="id", cdc_col="created_at", overlap_days=1),  # ไม่มี updated_at จึงเห็นแค่แถวใหม่
    "customers_order_ingestion": dict(key="id", cdc_col="order_date", overlap_days=7),  # updated_at ไม่มี index จึงใช้ order_date
    # เพิ่ม 1 ธ.ค. 2026 · เก็บแค่ขั้น raw (ยังไม่มี silver / gold)
    "customers_order_mkp":       dict(key="id", cdc_col="updated_at", overlap_days=1),  # ~1.8k แถว · updated_at ไม่มี index แต่ตารางเล็ก
    "member_line_accounts":      dict(key="id", cdc_col="updated_at", overlap_days=1),  # ~500k แถว · updated_at ไม่มี index (scan ~1 วิ)
    "member_backup_register":    dict(key=None, index="member_id", snapshot=True),      # สิทธิ์เห็นแค่ 4 คอลัมน์ ไม่มี id/เวลา → โหลดใหม่ทุกคืน
}

LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
