# silver — แต่ละ BU จบในนี้: clean + หาคนซ้ำภายในตาราง (รันหลัง bronze)

ชั้นที่ 2 ของ SSOT (bronze → **silver** → gold · ภาพรวม `02_code\README.md`) · gold รวมทุก BU เป็น `gold.customer_master` ตารางเดียว

```
raw_<bu>.<ตาราง> ─① run_clean─► silver.<bu>_<ตาราง> ┐
                                                    ├─ view silver.v_<bu>_record ─② run_silver─► gold.customer_xref.silver_id
                                       (แยกตามตาราง) ┘                             ─③ gold\run_gold.py (ทุก BU) ─► master_id → gold.customer_master
① clean แยกตามตารางต้นทาง (ตามแผนในสไลด์) · โครงคอลัมน์เดียวกันทุกตาราง ทุก BU (ssot/silver_record.py)
```

| BU | โฟลเดอร์ | ตาราง silver (key = เลขเดิม `src_id`) | view | สถานะ (26 พ.ย. 2026) |
|---|---|---|---|---|
| CRM | `crm\` | `silver.crm_customer_master` · `crm_members` · `crm_member_auth` | `silver.v_crm_record` | ครบ · ทุกคืน |
| GI Core | `gicore\` | `silver.gicore_customers` · `gicore_taxi` | `silver.v_gicore_record` | โค้ดพร้อม · dry-run ผ่าน · ยังไม่สร้างตารางบน 250 |

- **อ่านจาก raw บน 250 เท่านั้น** ไม่แตะระบบต้นทาง · เขียนเฉพาะ schema `silver` · `gold` · `stg` · `meta`
- **ไม่ลบ/แก้ record ต้นทาง** — รวมคนซ้ำด้วยการให้เลขกลุ่ม (silver_id) เท่านั้น
- **ตารางอ้างอิงเลขเดิม**: `gold.customer_xref` (src_bu + src_table + เลขเดิม → silver_id → master_id · ตารางเดียวทุก BU) · `gold.id_merge_log`
- **เลขคงที่ข้ามรอบ**: คนเดิมได้เลขเดิมทุกคืน · 2 กลุ่มรวมกัน → เก็บเลขเล็กสุด + จด merge · กลุ่มแตก → ส่วนใหญ่เก็บเลขเดิม + จด split
- **กฎ** (`02_code\ssot\identity.py` · ชุดเดียวกันทุก BU):

  | กฎ | คีย์ | layer |
  |---|---|---|
  | R0 | ลิงก์ที่ระบบต้นทางผูกไว้ (CRM `members.customer_master_id` · `member_auth.member_id` · GI `taxi.id_cus_2`) **+ หลักฐานอีก 1 อย่าง**: ชื่อ · เลขบัตร · ชื่อไทย↔อังกฤษ (เบอร์/อีเมลอย่างเดียวไม่นับ) (ตารางที่ไม่มีช่องชื่อ เช่น member_auth เชื่อลิงก์ · ชื่อขยะไม่ได้ข้อยกเว้น) | L0 |
  | R1 | เลขบัตร 13 หลัก ผ่าน checksum | L1 |
  | R2 / R4 | ชื่อไทย / อังกฤษ + เบอร์ | L3 |
  | R3 / R5 | ชื่อไทย / อังกฤษ + อีเมล | L4 |
  | R6 | ข้ามภาษา TH↔EN: เบอร์/อีเมลเดียวกัน + อักษรต้นเสียงตรง + คีย์นั้นมีชื่อไทย 1 · อังกฤษ 1 | L3 |
  | R7 | ชื่อ + วันเกิด (ไม่นับ 1 ม.ค.) | L2 |
  | ไม่ใช้ | ชื่ออย่างเดียว · อีเมล/เบอร์อย่างเดียว · ลิงก์ต้นทางอย่างเดียว · เบอร์/อีเมลที่ ≥ 5 ชื่อ · อีเมลบริษัทที่ ≥ 2 ชื่อ | |

  R0 เดิมเชื่อลิงก์ของ CRM ตรง ๆ → รวมผิด: CRM ผูก members ชื่อต่างกัน (ถึง 128 ชื่อ) เข้า customer_master ตัวเดียวเพราะใช้อีเมลเดียวกัน · แก้ 26 พ.ย. 2026

## ไฟล์ต่อ BU (`crm\` · `gicore\` โครงเดียวกัน)

| ไฟล์ | ทำอะไร |
|---|---|
| `<bu>_config.py` | ตารางต้นทาง · คอลัมน์ที่อ่าน (ตั้งชื่อมาตรฐานด้วย AS) · รหัสตาราง · ลิงก์ R0 · ความน่าเชื่อถือ |
| `<bu>_transform.py` | ① เตรียมคอลัมน์ของ BU แล้วเรียกตัวแปลงกลาง `ssot/silver_record.py` (คำนำหน้าเก็บไว้ · วันเกิดไม่ clean) |
| `<bu>_keys.py` | คีย์จับคู่ — เรียก `ssot/keys.py` (hash ชื่อ/อีเมลบน 250 · ไม่ส่งชื่อ/อีเมลลงเครื่อง) · gold ใช้ไฟล์นี้ด้วย |
| `step1_create_tables.py` | สร้างตาราง clean + view ของ BU (ค่าเริ่มต้นแสดง SQL · `--apply` สร้างจริง) |
| `run_clean.py` | ① raw → `silver.<bu>_<ตาราง>` (incremental ตาม `_run_id` · `--dry-run` ลองโดยไม่เขียน) |
| `run_silver.py` | ② ซ้ำภายในตาราง → `silver_id` · `silver_rule` ใน `gold.customer_xref` · อ่านทุกตารางของ BU เป็นบริบท (นับเบอร์/อีเมลกลาง + เงื่อนไข R6 ทั้ง BU แบบเดียวกับ gold) แต่รวมคนเฉพาะในตารางเดียวกัน → gold ไม่แยกกลุ่ม silver |

เฉพาะ CRM: `step0_check.py` ดูสถานะ (อ่านอย่างเดียว) · `simulate.py` ทดสอบ ①②③ ในหน่วยความจำ · `crm_clean_explore.ipynb` · `pipeline.py` (CRM อย่างเดียว · รอบหลักใช้ `02_code\pipeline.py`) · `register_task.ps1` ⚠ Windows Defender บล็อก (ตั้ง task ด้วย Register-ScheduledTask ตรง ๆ แทน)

**ข้อมูลเฉพาะ GI Core** (`gicore\gicore_config.py`)
- วันเกิดเก็บเป็น UTC (ทุกแถวเป็น 17:00 ของวันก่อน) → แปลง +7 ชม. ตั้งแต่ตอนอ่าน
- `taxi.customer_name` ชื่อเต็มช่องเดียว → `clean_names` ตัดคำนำหน้าแล้วแยกชื่อ/นามสกุลเอง · ใบสมัครไม่มีอีเมล/วันเกิด
- dry-run 26 พ.ย.: customers 88,620 (บุคคล 86,914 · เบอร์ใช้ได้ 87,019 · เลขบัตรใช้ได้ 23,169) · taxi 20,479 (เบอร์ใช้ได้ 19,151)

โค้ดกลางอยู่ที่ `02_code\ssot\`: `cleanse.py` (กฎ clean) · `silver_record.py` (แปลง record + โครงตาราง) · `keys.py` (คีย์จับคู่) · `identity.py` (จับคู่ + เลขคงที่) · `survivor.py` (เลือกค่าที่ดีที่สุด) · `layer_common.py` (ต่อ 250 · log · upsert)
notebook ที่รันแล้ว (มี output) อยู่ใน `_out\` — **ห้าม commit**

## รัน

```
cd /d D:\SSOT_TEST\02_code
python pipeline.py                          :: ทุก BU: bronze → clean → silver → gold → mapping
python pipeline.py --bu gicore              :: BU เดียว (+ gold + mapping)

:: GI Core ครั้งแรก
cd /d D:\SSOT_TEST\02_code\silver\gicore
python run_clean.py --dry-run               :: ลองแปลง ไม่เขียน
python step1_create_tables.py --apply       :: สร้าง silver.gicore_* + view
python run_clean.py                         :: ① ทั้งตาราง (~110k แถว)
python run_silver.py                        :: ② silver_id
python ..\..\gold\run_gold.py               :: ③ รวมกับ CRM ใน gold
```

## ทดสอบแล้ว
- 24 พ.ย. `simulate.py` CRM ตารางละ 200k: กลุ่ม silver ที่ gold แยก = 0 · รันซ้ำได้เลขเดิม 100% · SQL ผ่าน parse บน 250
- 24–26 พ.ย. CRM รันจริงครบ (ดูหน้า pipeline flow) · รอบ CDC ปกติ silver ~10 นาที
- 26 พ.ย. ย้ายตัวแปลง/คีย์ไป `ssot\` แล้ว `simulate.py` CRM ยังผ่าน · gold 2 BU ในหน่วยความจำ (CRM 450k + GI Core ทั้งหมด): R0 taxi→customers ตรง 100% · เจอคนที่อยู่ทั้ง CRM และ GI Core

## เพิ่ม BU ถัดไป (K2 · ITOS · ITEC · D365)
1. `bronze\<bu>\` ดึง raw → `raw_<bu>`
2. `silver\<bu>\`: คัดลอกโครง `gicore\` → แก้ `<bu>_config.py` (ตาราง · คอลัมน์ `AS` ชื่อมาตรฐาน · รหัสตาราง: K2 21– · ITOS 31– · ITEC 41– · D365 51–) · `<bu>_transform.py` (เตรียมคอลัมน์พิเศษ)
3. `gold\run_gold.py`: เพิ่ม BU ใน `BUS` + `PRIORITY` · `02_code\pipeline.py`: เพิ่มใน `BUS`
4. อัปเดต README ทุกชั้น + หน้า pipeline flow

## ⏳ งานค้าง: ที่อยู่ → master พื้นที่กลาง (ตัดสิน 20 พ.ย. 2026 · ทำตอนสร้าง silver ของแต่ละ BU)

มี master พื้นที่กลางของทุก BU อยู่แล้วบน 250 ฐานเดียวกัน — **อ่านอย่างเดียว ไม่แก้**:
`dbo.dim_province_master` (77 · `province_code` 2 หลัก · มีภาค/พิกัด) · `dbo.dim_district_master` (928 · `district_code` 4 หลัก) ·
`dbo.dim_subdistrict_master` (7,441 · `subdistrict_code` 6 หลัก · `postcode`)
→ **silver ทุก BU เก็บ `subdistrict_id` · `district_id` · `province_id` ของ master กลาง** แทนรหัส/ชื่อพื้นที่ของระบบต้นทาง

**GI Core** (วัด 20 พ.ย.)
- `raw_gicore.districts.id_district` = รหัสตำบล 6 หลัก = `subdistrict_code` → ตรง **7,409 / 7,484 (99%)**
- `amphures.id_amphure` · `provinces.id_province` = เลขรันของ GI **ห้ามใช้** → อำเภอ = `LEFT(รหัสตำบล, 4)` · จังหวัด = `LEFT(รหัสตำบล, 2)` (ตรง 100%)
- รหัสเก่า 75 ตัว (แขวง กทม. ที่เปลี่ยนรหัส) ใช้ใน customers **1,906 คน** → ชื่อตำบล + รหัสไปรษณีย์ได้ 57 ตัว · ที่เหลือ ~18 แม็ปเอง
- ยังไม่ได้ทำใน silver GI Core รอบแรก (26 พ.ย.) · ทำต่อ: `silver.gicore_area_xwalk` (`gi_id_district → subdistrict_id / district_id / province_id` + `match_method`)

**CRM**: `members` เก็บชื่อจังหวัด/อำเภอ/ตำบลเป็นข้อความ → จับด้วยชื่อ · **K2** `ADDRESS` จังหวัดเป็นรหัสในช่องข้อความ · **ITOS** `HP_COMMON_*`
