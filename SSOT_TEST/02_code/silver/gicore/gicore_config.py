# -*- coding: utf-8 -*-
"""ตั้งค่า GI Core ชั้น SILVER / GOLD — อ่านจาก raw_gicore.* บน 250 (ไม่แตะ GI Core ต้นทาง)

GI Core = ระบบขายของ Gold Integrate (รถ Aion + แท็กซี่ EV7) · bronze ทุกคืน = CDC (แถวใหม่ + แถวที่ updatedAt เปลี่ยน)
→ clean ทำเฉพาะแถวที่ bronze เขียนใหม่ (_run_id) · ขนาด customers 88,620 · taxi 20,479 แถว (20 พ.ย. 2026)

ตารางบน 250 (สร้างด้วย step1_create_tables.py) — โครงคอลัมน์เดียวกับ CRM (ssot/silver_record.py)
  silver.gicore_customers   ← raw_gicore.customers   ลูกค้าที่ทีมขายบันทึก (ซื้อรถ · จองรถ · ผู้สมัครแท็กซี่ที่ผูกลูกค้า)
  silver.gicore_taxi        ← raw_gicore.taxi        ใบสมัครแท็กซี่ EV7 · 72% ไม่ผูก customers → ชื่อ/เบอร์อยู่ในใบสมัครเอง
  silver.v_gicore_record    view รวม 2 ตาราง (+ src_table) ให้ขั้นจับคู่/gold อ่าน

ข้อควรรู้ของข้อมูล (วัด 26 พ.ย. 2026)
  วันเกิด  เก็บเป็น UTC → ทุกแถวเป็น 17:00 ของวันก่อน · แปลงเป็นเวลาไทย (+7 ชม.) ตั้งแต่ตอนอ่าน
  ชื่อคอลัมน์ต้นทางสะกดผิด `fisrt_name` · คำนำหน้า (prefix) ว่าง 93%
  อีเมลใช้ไม่ค่อยได้ (พนักงานกรอกอีเมลบริษัท · ค่าเดียวซ้ำ 2,660 แถว) → ขั้นจับคู่ตัดอีเมลที่ใช้ร่วมหลายชื่อออกเอง
  เลขบัตรผ่าน checksum แค่ ~27% · เบอร์ใช้ได้ ~98% → คีย์หลักคือ ชื่อ + เบอร์
  taxi.customer_name เป็นชื่อเต็มช่องเดียว → แยกชื่อ/นามสกุลด้วยช่องว่างแรก (gicore_transform.py)
"""
BU = "clean_gicore"               # ชื่อใน meta.load_state / meta.load_history (bronze ใช้ bu = gicore)
SRC_BU = "gicore"                 # ค่าใน gold.customer_xref.src_bu
RAW_SCHEMA = "raw_gicore"
RECORD_VIEW = "silver.v_gicore_record"
BATCH_ROWS = 50_000
REF_YEAR = 2026

# code = รหัสตารางใน identity (ไม่ซ้ำข้าม BU: CRM 1–3 · GI Core 11–12) · key = PK ในตาราง raw (ใช้เรียง)
# cols = คอลัมน์ที่อ่าน (ไม่มี SELECT *) ตั้งชื่อมาตรฐานด้วย AS · full_name = ชื่อเต็มช่องเดียว (แยกใน gicore_transform)
SOURCES = {
    "customers": dict(code=11, key="id_customer",
                      cols="id_customer AS id, prefix, fisrt_name AS first_name, last_name, email, tel AS phone, IdentityCard, "
                           "CAST(DATEADD(hour, 7, birthday) AS date) AS birth_date, _run_id",
                      title="prefix", link=None, idno="IdentityCard", mtype=None, link_to=None),
    "taxi":      dict(code=12, key="id_taxi",
                      cols="id_taxi AS id, id_cus_2, customer_name, new_tel AS phone, _run_id",
                      title=None, link="id_cus_2", idno=None, mtype=None, link_to="customers", full_name="customer_name"),
}
TABLE_BY_CODE = {v["code"]: k for k, v in SOURCES.items()}
TARGET = {t: f"gicore_{t}" for t in SOURCES}       # silver.gicore_customers · silver.gicore_taxi

# survivorship ภายใน GI Core: customers (ทีมขายบันทึก · มีเลขบัตร) เชื่อก่อนใบสมัครแท็กซี่
SOURCE_PRIORITY = {"customers": 1, "taxi": 2}
