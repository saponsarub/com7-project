# migrate CRM → เครื่อง POC 250

ย้ายข้อมูล CRM 7 ตาราง (customer_master · members · member_auth · customers_order_ingestion + raw อย่างเดียว: customers_order_mkp · member_line_accounts · member_backup_register)
จาก Aurora MySQL `crm_pool_prod` → เครื่อง 250 ฐาน `_db1_…` schema `raw_crm`

| Phase | ไฟล์ | ทำอะไร | เมื่อไหร่ |
|---|---|---|---|
| **1 · migrate ครั้งแรก** | `phase1_initial.py` | ดึงทั้งตารางเรียงตาม id ทีละ 50,000 แถว · กำหนดได้ว่ารอบนี้เอากี่แถว · ค้างแล้วรอบหน้าทำต่อ | จนกว่าจะครบ (อาจหลายคืน) |
| **2 · CDC รายวัน** | `phase2_cdc.py` | ดึงเฉพาะแถวใหม่ + แถวที่เปลี่ยนตั้งแต่รอบที่แล้ว | ทุกคืน หลัง Phase 1 ครบ |
| ตั้งเวลา | `nightly.py` | เลือกให้เองทีละตาราง: ยังไม่ครบ → Phase 1 ต่อ · ครบแล้ว → Phase 2 | Task Scheduler เรียกทุกคืน |

## ไฟล์

```
migrate\crm\
├── config.py               ⚙ ตั้งค่าทั้งหมด (ตาราง · จำนวนแถว · ที่อยู่ฐาน)
├── common.py               ฟังก์ชันกลาง (ต่อฐาน · อ่าน/เขียน · สถานะ · log)
├── step1_check.py          ขั้น 1 เช็กการเชื่อมต่อ + ดูความคืบหน้า (อ่านอย่างเดียว)
├── step2_create_tables.py  ขั้น 2 สร้างตาราง (ครั้งเดียว · มีแล้วข้าม)
├── phase1_initial.py       Phase 1 migrate ครั้งแรก
├── phase2_cdc.py           Phase 2 CDC รายวัน
├── nightly.py              รอบกลางคืน (Phase 1 ต่อ / Phase 2)
├── register_task.ps1       ตั้งเวลา nightly.py (Windows Task Scheduler)
├── airflow\dag_migrate_crm.py  DAG สำหรับ Airflow (1 task ต่อตาราง)
├── HOW_TO_USE.html         คู่มือวิธีใช้ (เปิดด้วย browser)
└── logs\                   log ทุกครั้งที่รัน (สร้างเอง)
```

## ตั้งค่า (`config.py`)

| ค่า | ความหมาย | ตอนนี้ |
|---|---|---|
| `MAX_ROWS_PER_RUN` | Phase 1: รอบหนึ่งดึงไม่เกินกี่แถว **ต่อตาราง** · 0 = ดึงจนครบ | 0 |
| `BATCH_ROWS` | อ่าน/เขียนครั้งละกี่แถว (CRM กำหนด ≤ 50,000) | 50,000 |
| `TABLES` | ตาราง · คอลัมน์ id · คอลัมน์ที่ใช้หาแถวเปลี่ยน (`cdc_col`) · ย้อนกี่วัน (`overlap_days`) | 7 ตาราง |
| `TARGET_SERVER` | เครื่องปลายทาง (รันบนเครื่อง 250 เองใช้ env `SSOT_TEST_SERVER=localhost,18963`) | 192.168.43.250,18963 |

ไม่อยากแก้ไฟล์: ใส่ `--max-rows` ตอนรันแทน (ใช้เฉพาะครั้งนั้น)

## ก่อนเริ่ม (ครั้งเดียว)
- Python 3.10+ · `pip install pyodbc pymysql cryptography` · ODBC Driver 18 for SQL Server
- env ระดับ User: `CRM_USER` `CRM_PWD` `SSOT_TEST_USER` `SSOT_TEST_PWD` (ไม่มีรหัสในไฟล์ใดๆ) · ตั้งเสร็จเปิดหน้าต่างใหม่
- อยู่ในเครือข่ายออฟฟิศ (CRM รับเฉพาะ IP ออฟฟิศ · ไม่ต้อง VPN)

## ลำดับการรัน

```powershell
cd D:\SSOT_TEST\02_code\bronze\crm

# ขั้น 1 · เช็ก + ดูสถานะ (อ่านอย่างเดียว · รันได้ตลอด)
python step1_check.py

# ขั้น 2 · สร้างตาราง (ดู SQL ก่อน แล้วค่อย --apply · ตารางที่มีแล้วข้าม)
python step2_create_tables.py
python step2_create_tables.py --apply

# Phase 1 · ลองน้อยๆ ก่อน
python phase1_initial.py --table member_auth --max-rows 100000
python step1_check.py

# Phase 1 · โหลดจริง (เลือกอย่างใดอย่างหนึ่ง)
python phase1_initial.py --max-rows 2000000      # ทีละ 2 ล้านแถว/ตาราง แล้วรันซ้ำ
python phase1_initial.py                         # ดึงจนครบ (CRM 44.4 ล้านแถว นับจริง 19 พ.ย. · กลางคืนประมาณ 4–5 ชม.)

# ตั้งเวลา: ทุกคืน 00:00 → Phase 1 ต่อจนครบ แล้วเปลี่ยนเป็น Phase 2 เอง
powershell -ExecutionPolicy Bypass -File register_task.ps1 -MaxHours 8
Start-ScheduledTask "SSOT migrate crm"           # ลองรันเดี๋ยวนี้

# Phase 2 · สั่งเองได้ (ปกติ nightly ทำให้)
python phase2_cdc.py
```

หยุดกลางทางได้ทุกเมื่อ (Ctrl+C · ปิดเครื่อง · เน็ตหลุด) — ข้อมูลกับ id ล่าสุด commit พร้อมกันทุก 50,000 แถว รันคำสั่งเดิมซ้ำก็ทำต่อ

## สถานะ ณ 19 พ.ย. 2026
บน 250 แล้ว 5.83 ล้านแถว (นับ 19 พ.ย.): customer_master 900k · members 550k · member_auth 2.03M (Phase 1 ครบ → CDC) · orders 2.35M · CRM ทั้งหมด 44.4 ล้านแถว (COUNT จริง)
task เก่า `SSOT ingest crm` ถูกปิดอัตโนมัติเมื่อรัน `register_task.ps1` (ห้ามรันสองชุดพร้อมกัน — ใช้สถานะเดียวกัน)

## ตั้งเวลาด้วย Airflow (แทน Task Scheduler)
DAG `ssot_migrate_crm` · ทุกคืน 00:00 เวลาไทย · `check → load_<ตาราง>` ทีละตาราง · retry 2 ครั้ง · ไม่รันซ้อน
1. วาง `migrate\crm` บนเครื่อง worker แล้วแก้ `MIGRATE_DIR` / `PYTHON` ในไฟล์ DAG
2. worker: `pip install pyodbc pymysql cryptography` + msodbcsql18 · ต่อ CRM / 250 ได้
3. Admin → Connections: `crm_mysql` (host · 3306 · login · password) · `poc250_mssql` (192.168.43.250 · 18963 · schema = ชื่อฐาน _db1_… · login · password)
4. (ไม่บังคับ) Variable `migrate_crm_max_rows`
5. วาง `airflow\dag_migrate_crm.py` ใน `dags/` → เปิด DAG → Trigger
ใช้ Airflow **หรือ** Task Scheduler อย่างใดอย่างหนึ่ง · DAG ยังไม่ได้ทดสอบบน Airflow จริง (ตรวจแค่ syntax + คำสั่งที่เรียก)

## ดูผลบนเครื่อง 250 (SQL)
```sql
SELECT tbl, mode, status, rows_loaded, last_key, watermark, last_ok_at FROM meta.load_state WHERE bu = 'crm';

SELECT TOP 20 run_id, tbl, mode, status, rows_loaded, read_sec, write_sec, raw_rows, error
FROM meta.load_history WHERE bu = 'crm' ORDER BY run_id DESC, tbl;
```
`mode`: full = Phase 1 · incr = Phase 2 · `status`: running = Phase 1 ยังไม่ครบ · done = ครบ/อัปเดตแล้ว · partial = หยุดตาม max rows · failed = พัง (รอบหน้าทำต่อเอง)

## ข้อควรรู้
- **แถวที่ถูกลบใน CRM** ยังค้างใน 250 (CDC เห็นแค่แถวใหม่/แก้) → เดือนละครั้ง: `python phase1_initial.py --table <ชื่อ> --restart`
- **member_auth** ไม่มี `updated_at` → CDC เห็นเฉพาะแถวใหม่
- **เพิ่ม 1 ธ.ค. 2026 — raw อย่างเดียว** (silver/gold ไม่ได้อ่าน): `customers_order_mkp` (1.8k · CDC `updated_at`) · `member_line_accounts` (503k · CDC `updated_at`) · `member_backup_register` (201k)
- **member_backup_register** สิทธิ์ CRM เห็นแค่ 4 คอลัมน์ (customer_master_id · phone · itec_cuscode · member_id) ไม่มี id/เวลา → ทำ CDC ไม่ได้ · `snapshot.py` โหลดใหม่ทั้งตารางทุกคืน (~1–2 นาที) · มีแถวซ้ำทุกคอลัมน์จริงใน CRM เก็บตามต้นทาง
- **orders** ใช้ `order_date` ย้อน 7 วัน (updated_at ไม่มี index ที่ CRM) → order เก่ากว่า 7 วันที่ถูกแก้ทีหลังจะไม่ถูกดึงซ้ำ
- เวลาที่เร็วที่สุดคือกลางคืน (19 พ.ย.: เขียน 50k แถว 3–13 วินาที · กลางวัน 26–104 วินาที)
- **แถวเสียแถวเดียว = ทั้ง batch ไม่เข้า และรอบถัดไปพังซ้ำที่เดิม** (ไม่ข้ามแถวเสีย เพื่อไม่ให้ข้อมูลหายเงียบ ๆ) · ถ้า log ขึ้น `พัง ✗` ซ้ำที่ id เดิมทุกรอบ = ข้อมูลเสีย ไม่ใช่เน็ต
- เจอแล้ว 20 พ.ย. 2026 (แก้แล้ว · รายละเอียดอยู่ใน vault `Data Standardization & Quality`):
  - **วันที่ศูนย์** `0000-00-00` → ODBC 22018 · `crm_connect()` แปลงวันที่ที่ไม่ใช่วันจริงเป็น NULL
  - **ข้อความมีอีโมจิ** ยาวเกิน nvarchar(n) → `String data, right truncation` · ขยายคอลัมน์ `raw_crm` เป็น 2 เท่า
