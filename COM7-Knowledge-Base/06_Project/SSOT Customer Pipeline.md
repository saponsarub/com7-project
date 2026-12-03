---
tags: [ssot, pipeline, customer, medallion]
updated: 2026-11-26
---

# SSOT Customer Pipeline

ลูกค้าทุก BU เข้าชั้น bronze → silver → gold บนเครื่อง 250 (ฐาน `_db1_…` · schema ของทีม data) · โค้ด `D:\SSOT_TEST\02_code` · แผนภาพ: หน้า "CRM Medallion Flow" (artifact)

## หลักการ
- **แต่ละ BU จบใน silver**: clean ทีละ record + หาคนซ้ำภายในตาราง (`silver_id`)
- **gold มี `customer_master` ตารางเดียวของทุก BU**: หาคนซ้ำข้ามตาราง + ข้าม BU → `master_id` (คงที่ข้ามรอบ)
- ไม่ลบ / แก้ record ต้นทาง · รวมคนด้วยการให้เลขกลุ่ม · ตามเลขเดิมได้เสมอผ่าน `gold.customer_xref`
- กฎ clean และกฎจับคู่ชุดเดียวกันทุก BU → [[Master Customer - Profile & Matching]] · [[Data Standardization & Quality]]

## ชั้นและตาราง

| ชั้น | ตาราง | 1 แถว = |
|---|---|---|
| bronze | `raw_crm.*` · `raw_gicore.*` | แถวต้นทาง (+ `_run_id`) |
| silver | `silver.crm_customer_master` · `crm_members` · `crm_member_auth` · `silver.gicore_customers` · `gicore_taxi` (+ view `v_<bu>_record`) | 1 record ที่ clean แล้ว · key = เลขเดิม |
| gold | `gold.customer_xref` | 1 record ต้นทาง → `silver_id` → `master_id` (ตารางอ้างอิงเดียว) |
| gold | `gold.customer_master` | 1 คน · ค่าที่ดีที่สุดจากทุก BU · `bu_list` · `crm_id` / `cuscode` หลัก + `n_crm_id` / `n_cuscode` (เพิ่ม 27 พ.ย. 2026) |
| gold | `gold.id_merge_log` | เลขเก่าที่ถูกรวม/แยก → เลขใหม่ |
| gold | `gold.match_rule` | 1 รหัสกฎ (R0–R7 · BASE · NONE) → ชื่อกฎ + หลักฐาน · แปลรหัสใน xref และ mapping |
| gold | `gold.mkt_crm_map` | 1 cuscode → `unique_customer_id` (= `customer_master.master_id` เลขเดียวกัน) · `match_by` = รหัสกฎ · แถว `is_main` = cuscode หลักใน master (side project ทีม MKT · ชื่อ/เบอร์/อีเมลซ่อน) |

## กฎจับคู่
R0 ลิงก์ที่ระบบต้นทางผูกไว้ (CRM `members.customer_master_id` · `member_auth.member_id` · GI `taxi.id_cus_2`) **ต้องมีหลักฐานอีก 1 อย่าง** (ชื่อ · เลขบัตร · ชื่อไทย↔อังกฤษ (เบอร์/อีเมลอย่างเดียวไม่นับ) · ตารางไม่มีช่องชื่อ (member_auth) เชื่อลิงก์) — CRM เคยผูกคนชื่อต่างกันถึง 128 ชื่อเข้า customer_master เดียวเพราะอีเมลเดียวกัน (แก้ 26 พ.ย. 2026) · R1 เลขบัตร · R2/R4 ชื่อ+เบอร์ · R3/R5 ชื่อ+อีเมล · R6 ชื่อไทย↔อังกฤษ + เบอร์/อีเมล · R7 ชื่อ+วันเกิด (ไม่นับ 1 ม.ค. ทุกปี รวมค่า default ของ CRM 1980-01-01) · ไม่ใช้ชื่ออย่างเดียว / อีเมลหรือเบอร์อย่างเดียว · ตัดเบอร์/อีเมลที่ ≥ 5 ชื่อ และอีเมลบริษัทที่ ≥ 2 ชื่อ

ลำดับความน่าเชื่อถือตอนเลือกค่าใน `customer_master`: CRM member_auth > CRM members > GI customers > CRM customer_master > GI taxi

## สถานะ BU

| BU | bronze | silver | gold |
|---|---|---|---|
| CRM | ครบ 24 พ.ย. 2026 · CDC ทุกคืน | ครบ · 32.16M record → 29.44M คน (นับแยกตาราง) | **18,985,129 คน** (27 พ.ย. 2026 หลังแก้ R0) · mapping MKT 9.02M cuscode → 8.87M คน (ตรงกับ master 100%) |
| GI Core | ครบ 20 พ.ย. 2026 (137,590 แถว) · CDC | โค้ดพร้อม · dry-run ผ่าน · ยังไม่สร้างตาราง | หลังสร้าง silver |
| ITEC | – | – | รอสิทธิ์ UNMASK `Customer2` (Dynamic Data Masking) หรือ view ค่า hash |
| K2 · ITOS | สำรวจแล้ว | – | – |
| D365 | สำรวจแล้ว | – | – |

## รอบกลางคืน
- Task Scheduler "SSOT pipeline crm" 01:00 · ไฟล์ `02_code\silver\crm\pipeline.py` (CRM อย่างเดียว) · ไฟล์กลาง `02_code\pipeline.py` (ทุก BU + mapping) พร้อมแล้ว ใช้แทนเมื่อ GI Core silver ขึ้นจริง
- ล็อก `pipeline:ssot` บน 250 กันรันซ้อน
- เครื่องที่รันต้องไม่หลับ: 25–26 พ.ย. 2026 ไม่ได้รันเพราะโน้ตบุ๊กอยู่ใน Modern Standby และ wake timer ปิดตอนใช้แบต
- เวลารอบปกติ (CRM): bronze ~2–3 นาที · clean ~1 นาที · silver ~10 นาที · gold ~21 นาที · mapping ~5 นาที
- เอกสารคอลัมน์ทุกตาราง: `D:\SSOT_TEST\03_docs\SSOT_Table_Design.xlsx` (สร้างด้วย `02_code\ssot\make_table_design.py`)

## ข้อมูลเฉพาะ BU ที่มีผลต่อการ clean
- **GI Core**: วันเกิดเก็บเป็น UTC (17:00 ของวันก่อน) → +7 ชม. · `taxi.customer_name` ชื่อเต็มช่องเดียว · อีเมลใช้จับคู่ไม่ได้ → [[GI Core Overview]]
- **CRM**: cuscode 526 ตัวผูกกับ 2 crmid (บัญชีที่สองสมัครผ่าน BNN ปี 2024) · ~74% เป็นคนเดียวกัน → [[Master Customer - Profile & Matching]]

## เชื่อมกับโน้ตอื่น
[[SSOT Roadmap]] · [[Master Customer - Profile & Matching]] · [[GI Core Overview]] · [[Customer Main MVP]] · [[Thai Administrative Dimension]]
