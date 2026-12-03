# -*- coding: utf-8 -*-
"""
ค่าตั้งของ CRM ชั้น silver และ gold (อ่านจาก raw_crm บนเครื่อง 250 ไม่แตะ CRM ต้นทาง)

ตารางที่เกี่ยวข้อง:
- silver.crm_customer_master, silver.crm_members, silver.crm_member_auth
  1 แถว = 1 record ต้นทางที่ clean แล้ว (key = src_id = เลขเดิม)
- silver.v_crm_record  view รวม 3 ตารางข้างบน ให้ขั้นจับคู่อ่านทีเดียว
- gold.customer_xref   1 แถว = 1 record ต้นทาง -> silver_id -> master_id
- gold.customer_master 1 แถว = 1 คน
"""
BU = "clean_crm"                     # ชื่อใน meta.load_state / load_history (bronze ใช้ "crm")
RECORD_VIEW = "silver.v_crm_record"
BATCH_ROWS = 50_000                  # อ่าน/เขียนครั้งละกี่แถว
REF_YEAR = 2026                      # ปีที่ใช้คำนวณช่วงอายุ

# ตารางต้นทาง
#   code     รหัสตารางที่ใช้ตอนจับคู่
#   cols     คอลัมน์ที่อ่าน
#   title, link, idno, mtype  ชื่อคอลัมน์ในตารางนั้น (None = ไม่มี)
#   link_to  ตารางที่ link ชี้ไป (ใช้กับกฎ R0)
SOURCES = {
    "customer_master": dict(
        code=1,
        cols="id, first_name, last_name, email, phone, birth_date, gender, is_staff, _run_id",
        title=None, link=None, idno=None, mtype=None, link_to=None,
    ),
    "members": dict(
        code=2,
        cols="id, customer_master_id, type, title, first_name, last_name, email, phone, birth_date, gender, _run_id",
        title="title", link="customer_master_id", idno=None, mtype="type", link_to="customer_master",
    ),
    # member_auth ไม่มีชื่อและวันเกิด ชื่ออยู่ที่ members (โยงด้วย member_id)
    "member_auth": dict(
        code=3,
        cols="id, member_id, identity_no, email, phone, _run_id",
        title=None, link="member_id", idno="identity_no", mtype=None, link_to="members",
    ),
}
TABLE_BY_CODE = {v["code"]: k for k, v in SOURCES.items()}
TARGET = {t: f"crm_{t}" for t in SOURCES}  # ชื่อตาราง silver ของแต่ละต้นทาง

# ลำดับความน่าเชื่อถือเวลาเลือกค่าตัวแทนของคน (เลขน้อยเชื่อก่อน)
SOURCE_PRIORITY = {"member_auth": 1, "members": 2, "customer_master": 3}
