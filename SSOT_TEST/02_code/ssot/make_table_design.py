# -*- coding: utf-8 -*-
"""
สร้างเอกสาร table design ของ SSOT ลูกค้า (รูปแบบเดียวกับ "ufund portfilio table design.xlsx")
→ D:\\SSOT_TEST\\03_docs\\SSOT_Table_Design.xlsx · 1 sheet ต่อตาราง + sheet overview

    python make_table_design.py            จำนวนแถวนับจาก 250 (sys.dm_db_partition_stats · ไม่สแกน)
    python make_table_design.py --offline  ไม่ต่อ 250 (ช่องจำนวนแถวเป็น -)

คอลัมน์: no · group · field_name · data_type · is_pk · description · possible_value (example) · remark
ค่าใน possible_value เป็นตัวอย่างสมมติ (ไม่ใช่ข้อมูลลูกค้าจริง) · แก้คำอธิบายที่ไฟล์นี้ แล้วรันใหม่ (ไฟล์ xlsx ถูกเขียนทับ)
"""
import os
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

OUT = r"D:\SSOT_TEST\03_docs\SSOT_Table_Design.xlsx"
HEAD = ["no", "group", "field_name", "data_type", "is_pk", "description", "possible_value (example)", "remark"]
WIDTH = [7.4, 17.9, 28.6, 16, 7.4, 56.1, 36.9, 49.5]

# (group, field, type, pk, description, example, remark)
MKT_MAP = [
    ("key", "cuscode", "varchar(50)", "y", "รหัสลูกค้า ITEC · ใช้ join กับตารางของทีม MKT", "0000123456789",
     "1 cuscode อาจผูก 2 crmid (526 ตัว) → ใช้ crmid ที่อัปเดตล่าสุด · ดู cuscode_shared"),
    ("key", "crmid", "varchar(20)", "", "รหัสสมาชิก CRM (members.member_id) · ว่าง = ไม่ใช่สมาชิก", "M000000000123",
     "รอบแรกมีเฉพาะสมาชิก · ลูกค้า ITEC ที่ไม่มี crmid เติมรอบถัดไป"),
    ("key", "is_member", "bit", "", "1 = เป็นสมาชิก (มี crmid) · 0 = ไม่ใช่สมาชิก", "1/0",
     "กฎ: มี crmid = สมาชิก · ตรงกับคอลัมน์ is_member ของ CRM 99.97%"),
    ("identity", "unique_customer_id", "bigint", "", "เลขลูกค้าหลัง clean · เลขเดียวกัน = คนเดียวกัน", "4521",
     "= gold.customer_master.master_id (เลขเดียวกัน · JOIN ได้ตรง) · คงที่ข้ามรอบ · นับคนจริง COUNT(DISTINCT unique_customer_id)"),
    ("identity", "is_main", "bit", "", "แถวหลักของคนนั้น (คนละ 1 แถว)", "1/0",
     "แถวหลัก = cuscode ที่อัปเดตล่าสุด = gold.customer_master.cuscode / crm_id ของคนนั้น (ตรวจทุกรอบ) · นับคน COUNT(*) WHERE is_main = 1"),
    ("identity", "cuscode_count", "int", "", "คนนี้มีกี่ cuscode", "1/2/3", ""),
    ("identity", "match_by", "varchar(4)", "", "รหัสกฎที่ทำให้รู้ว่าเป็นคนเดียวกัน", "NONE/R0/R1/R2/R3/R4/R5/R6/R7/BASE",
     "คำอธิบายรหัสอยู่ในตาราง gold.match_rule (JOIN ON code = match_by) · ไม่ใช้ชื่ออย่างเดียว / อีเมลอย่างเดียว"),
    ("identity", "cuscode_shared", "bit", "", "1 = cuscode นี้ผูกกับมากกว่า 1 crmid", "1/0",
     "เกิดตอนสมัครสมาชิก BNN ปี 2024 · ~74% เป็นคนเดียวกัน · ควรระวังเวลา join ด้วย cuscode"),
    ("masked", "first_name", "nvarchar(10)", "", "ชื่อ (ซ่อน)", "สมชxxxxx",
     "3 ตัวแรก + xxxxx · ยาว ≤ 3 ตัว → ตัวแรก + xxxxx · ค่าที่ clean แล้วจาก gold.customer_master · ตารางไม่มีค่าเต็ม"),
    ("masked", "last_name", "nvarchar(10)", "", "นามสกุล (ซ่อน)", "ใจดxxxxx", "นับรวมสระ/วรรณยุกต์"),
    ("masked", "email", "nvarchar(10)", "", "อีเมล (ซ่อน)", "somxxxxx", "อีเมลส่วนตัวก่อนอีเมลบริษัท (comseven / studio7)"),
    ("masked", "phone", "varchar(10)", "", "เบอร์โทร (ซ่อน)", "081xxxxx", "เบอร์ที่พบบ่อยสุดของคนนั้น"),
    ("meta", "updated_at", "datetime2(0)", "", "เวลาที่สร้างตาราง", "YYYY-MM-DD HH:MM:SS", "สร้างใหม่ทั้งตารางทุกรอบ"),
]

CUSTOMER_MASTER = [
    ("key", "master_id", "bigint", "y", "เลขคน (คนเดียวกันทุกตาราง ทุก BU)", "4521", "คงที่ข้ามรอบ · เลขที่ถูกรวมดู gold.id_merge_log"),
    ("summary", "record_type", "tinyint", "", "ประเภทของคน", "0 บุคคล/1 ไม่มีข้อมูลระบุตัว/2 นิติบุคคล/3 ชื่อขยะ/4 พนักงาน-ภายใน",
     "0 = มีอย่างน้อย 1 record เป็นบุคคล"),
    ("summary", "n_records", "int", "", "กี่ record ต้นทางรวมเป็นคนนี้", "3", ""),
    ("summary", "n_customer_master", "int", "", "จำนวน record จาก CRM customer_master", "1", ""),
    ("summary", "n_members", "int", "", "จำนวน record จาก CRM members", "1", ""),
    ("summary", "n_member_auth", "int", "", "จำนวน record จาก CRM member_auth", "1", ""),
    ("summary", "bu_list", "varchar(100)", "", "BU ที่คนนี้มีข้อมูล", "crm/crm,gicore", ""),
    ("source_id", "crm_id", "varchar(20)", "", "รหัสสมาชิก CRM หลัก (members.member_id)", "M000000000123",
     "ว่าง = ไม่ใช่สมาชิก · หลายตัว → ตัวของ cuscode หลัก (ไม่มี cuscode → สมาชิกที่อัปเดตล่าสุด) · ทั้งหมดดู gold.mkt_crm_map"),
    ("source_id", "cuscode", "varchar(50)", "", "รหัสลูกค้า ITEC หลัก (members.itec_cuscode)", "0000123456789",
     "หลายตัว → cuscode ที่อัปเดตล่าสุด = แถว is_main ของ gold.mkt_crm_map"),
    ("source_id", "n_crm_id", "int", "", "คนนี้มีกี่ crm_id", "0/1/2", ""),
    ("source_id", "n_cuscode", "int", "", "คนนี้มีกี่ cuscode", "0/1/2", "= gold.mkt_crm_map.cuscode_count"),
    ("name", "title_std", "nvarchar(50)", "", "คำนำหน้ามาตรฐาน", "นาย/นาง/นางสาว/Mr./Ms.", "เก็บไว้ใช้เทียบเพศ / สถานะสมรส"),
    ("name", "title_gender", "char(1)", "", "เพศจากคำนำหน้า", "M/F", ""),
    ("name", "title_marital", "varchar(10)", "", "สถานะสมรสจากคำนำหน้า", "married/single/child", "นาง = married · นางสาว = single · ด.ช./ด.ญ. = child"),
    ("name", "first_name", "nvarchar(400)", "", "ชื่อ (ไม่มีคำนำหน้า)", "สมชาย", "เลือกจากตารางที่น่าเชื่อกว่า · ชื่อไทยก่อนอังกฤษ"),
    ("name", "last_name", "nvarchar(400)", "", "นามสกุล", "ใจดี", ""),
    ("name", "name_lang", "tinyint", "", "ภาษาของชื่อ", "1 ไทย/2 อังกฤษ/3 ปน/0 ไม่มีตัวอักษร", ""),
    ("profile", "gender", "char(1)", "", "เพศ", "M/F", "คอลัมน์เพศของระบบ · ไม่มี → เพศจากคำนำหน้า"),
    ("profile", "gender_conflict", "bit", "", "ในกลุ่มมีแถวที่เพศขัดกับคำนำหน้า", "1/0", ""),
    ("contact", "phone", "varchar(20)", "", "เบอร์โทร", "0891234567", "พบบ่อยสุดในกลุ่ม · ผ่านการตรวจรูปแบบแล้ว"),
    ("contact", "email", "nvarchar(400)", "", "อีเมล", "somchai@example.com", "อีเมลส่วนตัวก่อนอีเมลบริษัท (comseven / studio7)"),
    ("profile", "birth_date", "date", "", "วันเกิดตามที่กรอก", "YYYY-MM-DD", "ไม่ clean · แปลงแค่ พ.ศ. → ค.ศ. · ไม่ใช่ 1 ม.ค. ก่อน"),
    ("profile", "birth_jan1", "bit", "", "วันเกิดเป็น 1 ม.ค.", "1/0", "1 ม.ค. ไม่ใช้เป็นคีย์จับคู่ (มักเป็นค่าที่กรอกแทน)"),
    ("profile", "age_band", "varchar(6)", "", "ช่วงอายุ (ปีอ้างอิง 2026)", "<20/20-39/40-59/60-69/70+", "ว่างเมื่อวันเกิดเป็นค่า default ของระบบ (1980-01-01)"),
    ("id", "idno", "varchar(13)", "", "เลขบัตรประชาชน", "1100000000000", "ผ่าน checksum แล้ว"),
    ("meta", "run_id", "bigint", "", "รอบที่สร้าง", "20261126122018", "YYYYMMDDHHMMSS"),
]

XREF = [
    ("key", "src_bu", "varchar(20)", "y", "BU ต้นทาง", "crm/gicore/k2/itos/itec/d365", ""),
    ("key", "src_table", "varchar(30)", "y", "ตารางต้นทาง", "customer_master/members/member_auth/customers/taxi", ""),
    ("key", "src_id", "bigint", "y", "เลขลูกค้าเดิมในตารางต้นทาง", "123456", "ใช้ตามรายการค้างที่อ้างเลขเดิม"),
    ("silver", "silver_id", "bigint", "", "คนเดียวกัน \"ภายในตารางเดียวกัน\"", "9876", "คงที่ข้ามรอบ"),
    ("silver", "silver_rule", "varchar(3)", "", "กฎที่ทำให้รวมภายในตาราง", "R0–R7 / ว่าง = ไม่ซ้ำ", "คำอธิบายรหัส: gold.match_rule"),
    ("gold", "master_id", "bigint", "", "คนเดียวกัน \"ข้ามตาราง / ข้าม BU\"", "4521", "= gold.customer_master.master_id"),
    ("gold", "match_rule", "varchar(3)", "", "กฎที่ทำให้รวมข้ามตาราง", "R0 ลิงก์ต้นทาง+หลักฐาน (ชื่อ/เลขบัตร/TH↔EN)/R1 เลขบัตร/R2,R4 ชื่อ+เบอร์/R3,R5 ชื่อ+อีเมล/R6 ไทย↔อังกฤษ/R7 ชื่อ+วันเกิด", "คำอธิบายรหัส: gold.match_rule"),
    ("gold", "match_layer", "varchar(2)", "", "ระดับความแน่นอนของกฎ", "L0 ลิงก์/L1 เลขบัตร/L2 ชื่อ+วันเกิด/L3 เบอร์/L4 อีเมล", ""),
    ("meta", "run_id", "bigint", "", "รอบที่เขียนแถวนี้ล่าสุด", "20261126122018", ""),
    ("meta", "updated_at", "datetime2(0)", "", "เวลาที่แก้ล่าสุด", "YYYY-MM-DD HH:MM:SS", ""),
]

MERGE_LOG = [
    ("key", "log_id", "bigint identity", "y", "เลขรายการ", "1", ""),
    ("log", "level", "varchar(6)", "", "เลขระดับไหน", "silver/gold", "silver = silver_id · gold = master_id"),
    ("log", "src_table", "varchar(30)", "", "ตารางที่จับคู่ (เฉพาะ silver)", "members", "gold = ว่าง"),
    ("log", "old_id", "bigint", "", "เลขเดิม", "4600", ""),
    ("log", "new_id", "bigint", "", "เลขที่ใช้แทน", "4521", "รวมกลุ่ม → เก็บเลขเล็กสุด"),
    ("log", "rows_moved", "int", "", "จำนวน record ที่ย้าย", "2", ""),
    ("log", "reason", "varchar(10)", "", "เหตุผล", "merge/split", "merge = 2 กลุ่มรวมกัน · split = กลุ่มแตก (ส่วนใหญ่เก็บเลขเดิม)"),
    ("meta", "run_id", "bigint", "", "รอบที่เกิด", "20261127010000", ""),
    ("meta", "logged_at", "datetime2(0)", "", "เวลาที่บันทึก", "YYYY-MM-DD HH:MM:SS", ""),
]

SILVER = [
    ("key", "src_id", "bigint", "y", "เลขลูกค้าเดิมในตารางต้นทาง", "123456", "CRM id · GI Core id_customer / id_taxi"),
    ("key", "link_id", "bigint", "", "ลิงก์ไป record อื่น (กฎ R0)", "654321",
     "CRM members → customer_master_id · member_auth → member_id · GI taxi → id_cus_2"),
    ("type", "record_type", "tinyint", "", "ประเภทแถว", "0 บุคคล/1 ไม่มีข้อมูลระบุตัว/2 นิติบุคคล/3 ชื่อขยะ/4 พนักงาน-ภายใน", "ตัดสินจากแถวเดียว"),
    ("type", "junk_reason", "nvarchar(30)", "", "เหตุผลที่ชื่อเป็นขยะ",
     "empty/title-only · placeholder · digit · no-letter · repeat-char · keyboard · no-vowel · too-short", ""),
    ("name", "title_raw", "nvarchar(100)", "", "คำนำหน้าตามที่กรอก", "นาย", ""),
    ("name", "title_std", "nvarchar(50)", "", "คำนำหน้ามาตรฐาน", "นาย/นาง/นางสาว/Mr./Ms.", "เก็บไว้ ไม่ทิ้ง (มติ review 20 พ.ย.)"),
    ("name", "title_gender", "char(1)", "", "เพศจากคำนำหน้า", "M/F", ""),
    ("name", "title_marital", "varchar(10)", "", "สถานะสมรสจากคำนำหน้า", "married/single/child", ""),
    ("name", "first_name", "nvarchar(400)", "", "ชื่อ (ตัดคำนำหน้าแล้ว)", "สมชาย", "ชื่อ+นามสกุลช่องเดียว → แยกที่ช่องว่างแรก"),
    ("name", "last_name", "nvarchar(400)", "", "นามสกุล", "ใจดี", "'.' '-' = ไม่ได้กรอก"),
    ("name", "name_lang", "tinyint", "", "ภาษาของชื่อ", "1 ไทย/2 อังกฤษ/3 ปน/0 ไม่มีตัวอักษร", ""),
    ("name", "name_key", "nvarchar(800)", "", "คีย์ชื่อสำหรับจับคู่", "สมชายใจดี", "ตัวเล็ก ไม่มีช่องว่าง/จุด/ขีด · ชื่อขยะ = ว่าง · hash บน 250 ก่อนจับคู่"),
    ("name", "name_init", "smallint", "", "กลุ่มเสียงอักษรต้นของชื่อ×32 + นามสกุล", "164", "ใช้กับกฎ R6 (ไทย↔อังกฤษ) · rule-based ไม่ใช่ AI"),
    ("profile", "gender_src", "nvarchar(20)", "", "เพศตามระบบต้นทาง", "ค่าตามระบบต้นทาง", "แปลงเป็น M/F ใน gender_std · ค่าที่ไม่รู้จัก = ว่าง"),
    ("profile", "gender_std", "char(1)", "", "เพศมาตรฐาน", "M/F", ""),
    ("profile", "gender_conflict", "bit", "", "เพศขัดกับคำนำหน้า", "1/0", ""),
    ("contact", "phone", "varchar(20)", "", "เบอร์ที่ผ่านการตรวจ", "0891234567", "ไม่ผ่าน → ว่าง + phone_status"),
    ("contact", "phone_status", "varchar(10)", "", "สถานะเบอร์", "ok/empty/dummy/invalid", ""),
    ("contact", "phone_mobile", "bit", "", "เป็นเบอร์มือถือ", "1/0", ""),
    ("contact", "email", "nvarchar(400)", "", "อีเมลที่ผ่านการตรวจ", "somchai@example.com", "ไม่ผ่าน → ว่าง + email_status"),
    ("contact", "email_status", "varchar(10)", "", "สถานะอีเมล", "ok/empty/dummy/invalid", ""),
    ("contact", "email_company", "bit", "", "อีเมลโดเมนบริษัท (comseven.com · studio7thailand.com)", "1/0", "อีเมลบริษัทที่ใช้ ≥ 2 ชื่อ ไม่ใช้จับคู่ · อีเมลอื่นที่ใช้ ≥ 5 ชื่อก็ไม่ใช้"),
    ("birth", "birth_date", "date", "", "วันเกิดตามที่กรอก", "YYYY-MM-DD", "ไม่ clean · แปลง พ.ศ. → ค.ศ. · GI Core แปลง UTC → เวลาไทยก่อน"),
    ("birth", "birth_jan1", "bit", "", "วันเกิดเป็น 1 ม.ค.", "1/0", "ไม่ใช้เป็นคีย์จับคู่"),
    ("birth", "birth_be_fixed", "bit", "", "แปลงปี พ.ศ. → ค.ศ.", "1/0", ""),
    ("birth", "birth_invalid", "bit", "", "วันเกิดผิดรูปแบบ / อนาคต / เกินช่วง", "1/0", ""),
    ("birth", "age_band", "varchar(6)", "", "ช่วงอายุ (ปีอ้างอิง 2026)", "<20/20-39/40-59/60-69/70+", "ว่างเมื่อวันเกิดเป็นค่า default ของระบบ (1980-01-01)"),
    ("id", "idno", "varchar(13)", "", "เลขบัตรที่ผ่าน checksum (บุคคล)", "1100000000000", "CRM member_auth · GI customers"),
    ("id", "idno_status", "varchar(10)", "", "สถานะเลขบัตร", "ok/empty/invalid/juristic", ""),
    ("other", "member_type", "nvarchar(40)", "", "ประเภทสมาชิก (CRM members.type)", "person/corporate", "corporate → นิติบุคคล"),
    ("other", "is_staff", "bit", "", "พนักงาน (CRM customer_master.is_staff)", "1/0", ""),
    ("meta", "src_run_id", "bigint", "", "_run_id ของแถว raw ที่ใช้", "20261126100908", "clean รอบหน้าทำเฉพาะ _run_id ที่ใหม่กว่า"),
    ("meta", "clean_run_id", "bigint", "", "รอบ clean", "20261126101134", ""),
    ("meta", "cleaned_at", "datetime2(0)", "", "เวลาที่ clean", "YYYY-MM-DD HH:MM:SS", ""),
]

MATCH_RULE = [
    ("key", "code", "varchar(4)", "y", "รหัสกฎ", "R0–R7/BASE/NONE", "ใช้แปล mkt_crm_map.match_by · customer_xref.silver_rule / match_rule"),
    ("rule", "sort_order", "tinyint", "", "ลำดับความแรงของกฎ (น้อย = เชื่อมากกว่า)", "0–9", ""),
    ("rule", "layer", "varchar(2)", "", "ชั้นตามมติ 4 ชั้น", "L0 ลิงก์/L1 เลขบัตร/L2 ชื่อ+วันเกิด/L3 เบอร์/L4 อีเมล", ""),
    ("rule", "rule_name", "nvarchar(60)", "", "ชื่อกฎสั้น ๆ", "ชื่อไทย + เบอร์", ""),
    ("rule", "evidence", "nvarchar(400)", "", "หลักฐานที่ใช้ตัดสินว่าเป็นคนเดียวกัน", "ชื่อ-นามสกุลไทยตรงกัน และเบอร์มือถือตรงกัน", ""),
    ("meta", "updated_at", "datetime2(0)", "", "เวลาที่เขียน", "YYYY-MM-DD HH:MM:SS",
     "เขียนใหม่ทุกรอบจาก 02_code\\ssot\\identity.py RULE_REF (แก้คำอธิบายที่นั่น)"),
]

SHEETS = [
    ("mkt_crm_map", "gold.mkt_crm_map", "gold", "1 cuscode", MKT_MAP, "ตาราง mapping ให้ทีม MKT · cuscode → unique_customer_id · ไม่แตะตารางเดิมของ MKT"),
    ("customer_master", "gold.customer_master", "gold", "1 คน", CUSTOMER_MASTER, "ลูกค้า 1 คน 1 แถว · ตารางเดียวของทุก BU · ค่าที่ดีที่สุดของคน"),
    ("customer_xref", "gold.customer_xref", "gold", "1 record ต้นทาง", XREF, "ตารางอ้างอิงเดียว: เลขเดิม → silver_id → master_id"),
    ("id_merge_log", "gold.id_merge_log", "gold", "1 การรวม/แยกเลข", MERGE_LOG, "ตามเลขเก่าที่ถูกรวม/แยกข้ามรอบ"),
    ("match_rule", "gold.match_rule", "gold", "1 รหัสกฎ", MATCH_RULE, "คำอธิบายรหัสกฎจับคู่คนซ้ำ (R0–R7 · BASE · NONE)"),
    ("silver_record", "silver.<bu>_<ตาราง>", "silver", "1 record ต้นทาง", SILVER,
     "โครงเดียวกันทุกตาราง ทุก BU: crm_customer_master · crm_members · crm_member_auth · gicore_customers · gicore_taxi"),
]
COUNT_TABLES = {"gold.mkt_crm_map": ["gold.mkt_crm_map"], "gold.customer_master": ["gold.customer_master"],
                "gold.customer_xref": ["gold.customer_xref"], "gold.id_merge_log": ["gold.id_merge_log"], "gold.match_rule": ["gold.match_rule"],
                "silver.<bu>_<ตาราง>": ["silver.crm_customer_master", "silver.crm_members", "silver.crm_member_auth",
                                        "silver.gicore_customers", "silver.gicore_taxi"]}


def counts():
    if "--offline" in sys.argv:
        return {}
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from ssot.layer_common import target_connect
    cur = target_connect().cursor()
    cur.execute("SET LOCK_TIMEOUT 15000")
    out = {}
    for k, tabs in COUNT_TABLES.items():
        parts = []
        for t in tabs:
            try:
                n = cur.execute("SELECT SUM(row_count) FROM sys.dm_db_partition_stats WHERE object_id = OBJECT_ID(?) "
                                "AND index_id IN (0, 1)", t).fetchone()[0]
            except Exception:
                n = None
            if n is not None:
                parts.append((t, int(n)))
        out[k] = parts
    return out


def main():
    thin = Side(style="thin", color="999999")
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    head_fill = PatternFill("solid", fgColor="CFE2F3")
    f = Font(name="Arial", size=10)
    fb = Font(name="Arial", size=10, bold=True)
    wrap = Alignment(wrap_text=True, vertical="top")
    cnt = counts()

    wb = Workbook()
    ov = wb.active
    ov.title = "overview"
    oh = ["no", "table", "layer", "1 row =", "rows (250)", "description", "sheet"]
    for j, h in enumerate(oh, 1):
        c = ov.cell(1, j, h); c.font = fb; c.fill = head_fill; c.border = box
    for i, (sheet, table, layer, grain, _, desc) in enumerate(SHEETS, 1):
        parts = cnt.get(table, [])
        rows = "\n".join(f"{t.split('.')[-1]}: {n:,}" for t, n in parts) if len(parts) > 1 else (f"{parts[0][1]:,}" if parts else "-")
        for j, v in enumerate([i, table, layer, grain, rows, desc, sheet], 1):
            c = ov.cell(i + 1, j, v); c.font = f; c.border = box; c.alignment = wrap
    n0 = len(SHEETS) + 3
    notes = ["ลำดับ: raw_<bu> (bronze) → silver.<bu>_<ตาราง> (clean + ซ้ำภายในตาราง) → gold (ซ้ำข้ามตาราง/ข้าม BU · customer_master ตารางเดียว) → mkt_crm_map",
             "ทุกตารางอยู่บนเครื่อง 250 ฐาน _db1_… · ค่าใน possible_value เป็นตัวอย่างสมมติ",
             "สร้างไฟล์นี้ด้วย 02_code\\ssot\\make_table_design.py (แก้คำอธิบายที่สคริปต์ แล้วรันใหม่)"]
    for k, t in enumerate(notes):
        ov.cell(n0 + k, 2, t).font = f
    for j, w in enumerate([6, 26, 9, 18, 26, 70, 18], 1):
        ov.column_dimensions[chr(64 + j)].width = w
    ov.freeze_panes = "A2"

    for sheet, table, layer, grain, rows, desc in SHEETS:
        ws = wb.create_sheet(sheet)
        for j, h in enumerate(HEAD, 1):
            c = ws.cell(1, j, h); c.font = f; c.fill = head_fill; c.border = box
        for i, (grp, fld, typ, pk, d, ex, rm) in enumerate(rows, 1):
            for j, v in enumerate([i, grp, fld, typ, pk, d, ex, rm], 1):
                c = ws.cell(i + 1, j, v if v != "" else None)
                c.font = f; c.border = box
                if j in (6, 7, 8):
                    c.alignment = wrap
        foot = len(rows) + 3
        ws.cell(foot, 2, "table").font = fb; ws.cell(foot, 3, table).font = f
        ws.cell(foot + 1, 2, "1 row =").font = fb; ws.cell(foot + 1, 3, grain).font = f
        ws.cell(foot + 2, 2, "description").font = fb; ws.cell(foot + 2, 3, desc).font = f
        for j, w in enumerate(WIDTH, 1):
            ws.column_dimensions[chr(64 + j)].width = w
        ws.freeze_panes = "A2"
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    print("เขียน", OUT, "·", ", ".join(f"{s[0]} {len(s[4])} field" for s in SHEETS))
    for k, parts in cnt.items():
        print(f"  {k}: " + (", ".join(f"{t} {n:,}" for t, n in parts) if parts else "-"))


if __name__ == "__main__":
    main()
