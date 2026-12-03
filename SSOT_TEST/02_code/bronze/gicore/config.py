# -*- coding: utf-8 -*-
"""
⚙ ตั้งค่า migrate GI Core (EV GI · Aion + EV7 แท็กซี่ของกลุ่ม GI) → เครื่อง POC 250  —  แก้ที่ไฟล์นี้ไฟล์เดียว

ต้นทาง : GI Core (MySQL 8 · DigitalOcean · ฐาน aion · สิทธิ์ SELECT อย่างเดียว)
ปลายทาง: เครื่อง 250 · ฐาน _db1_… · schema raw_gicore (ข้อมูล) + meta (สถานะ/ประวัติ · bu = gicore)
รหัสผ่าน: อ่านจาก env ระดับ User เท่านั้น (EVGI_USER / EVGI_PWD) — ห้ามเขียนรหัสลงไฟล์นี้

รอบกลางคืน (nightly.py) = CDC เหมือน CRM: แถวใหม่ (id) + แถวที่ updatedAt เปลี่ยน (ย้อน overlap_days)
CDC ไม่เห็นแถวที่ถูกลบ → เดือนละครั้ง phase1_initial.py --table <ชื่อ> --restart (ทั้งฐานเล็ก ~137k แถว · ~5 นาที)
ไม่เอา: ตาราง user (พนักงาน · มีรหัสผ่าน / totp) · EV7 Taxi DB / GPS (โปรเจกต์แยก ไม่ใช่ SSOT)
คอลัมน์ที่เก็บ path รูป/เอกสาร ถูกตัดตั้งแต่ตอนสร้างตาราง raw_gicore → โค้ดอ่านเฉพาะคอลัมน์ที่มีใน raw (ไม่มี SELECT *)
เวลาในฐานเป็น UTC
"""
import os

# ── ต้นทาง: GI Core ─────────────────────────────────────────────────────────────────────────
SRC_HOST = os.environ.get("EVGI_SERVER", "db-com7operation-do-user-9428222-0.b.db.ondigitalocean.com")
SRC_PORT = int(os.environ.get("EVGI_PORT", "25060"))
SRC_DATABASE = os.environ.get("EVGI_DB", "aion")
SRC_USER_ENV, SRC_PWD_ENV = "EVGI_USER", "EVGI_PWD"

# ── ปลายทาง: เครื่อง 250 ────────────────────────────────────────────────────────────────────
TARGET_SERVER = os.environ.get("SSOT_TEST_SERVER", "192.168.43.250,18963")
TARGET_DATABASE = os.environ.get("SSOT_TEST_DB", "_db1_3f9c2a7e-8b41-4d6f-9c25-1a7e5c0d2b8f")
TARGET_USER_ENV, TARGET_PWD_ENV = "SSOT_TEST_USER", "SSOT_TEST_PWD"
TARGET_SCHEMA = "raw_gicore"
ODBC_DRIVER = os.environ.get("ODBC_DRIVER", "ODBC Driver 18 for SQL Server")
BU = "gicore"

# ── ปริมาณ ──────────────────────────────────────────────────────────────────────────────────
BATCH_ROWS = 20_000           # ฐาน DigitalOcean ของทีม GI → ดึงทีละน้อย ไม่ให้กระทบระบบขาย
MAX_ROWS_PER_RUN = 0          # 0 = ไม่จำกัด (ทั้งฐานเล็ก)

# ── ตารางที่ migrate ─────────────────────────────────────────────────────────────────────────
# key = PK (int) · โหลดเรียงตามนี้ · cdc_col / overlap_days = Phase 2 CDC (nightly.py)
TABLES = {
    "customers":        dict(key="id_customer", cdc_col="updatedAt", overlap_days=1),
    "taxi":             dict(key="id_taxi", cdc_col="updatedAt", overlap_days=1),
    "booking":          dict(key="id_booking", cdc_col="updatedAt", overlap_days=1),
    "booking_contract": dict(key="id_contract", cdc_col="updatedAt", overlap_days=1),
    "cars_series":      dict(key="id_serie", cdc_col="updatedAt", overlap_days=1),
    "cars_colors":      dict(key="id_color", cdc_col="updatedAt", overlap_days=1),
    "locations":        dict(key="location_id", cdc_col="updatedAt", overlap_days=1),
    "company":          dict(key="company_id", cdc_col="updatedAt", overlap_days=1),
    "provinces":        dict(key="id_province", cdc_col="updatedAt", overlap_days=1),
    "amphures":         dict(key="id_amphure", cdc_col="updatedAt", overlap_days=1),
    "districts":        dict(key="id_district", cdc_col="updatedAt", overlap_days=1),
}

LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
