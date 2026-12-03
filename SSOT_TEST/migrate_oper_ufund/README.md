# migrate_oper_ufund · ใบสมัคร UFUND (ITOS) → `[Public-Zone].Operation.Ufund_App`

เริ่ม 26 พ.ย. 2026 · งานแยกจาก SSOT customer (ไม่เกี่ยวกับ silver / gold)

**เป้าหมาย:** นำผล query ใบสมัคร UFUND ของทีม ขึ้นเครื่อง 250 ฐาน `[Public-Zone]` เป็นตาราง `Operation.Ufund_App` โดยให้ 1 แถวต่อ 1 `application_id`

## ไฟล์ในโฟลเดอร์

| ไฟล์ | คืออะไร |
|---|---|
| `ufund_app_original.sql` | query ต้นฉบับของทีม (ห่อด้วย `having count(*) <> 1` ไว้หาใบที่เบิ้ล) |
| `pipeline_ufund.py` · `run_pipeline.bat` | **อัปเดตข้อมูลทั้งสองตารางในคำสั่งเดียว** (ข้อ 7) |
| `schedule_pipeline.ps1` | ตั้ง Task Scheduler ให้รัน pipeline ทุกวัน (ยังไม่ได้ตั้ง) |
| `ufund_app.sql` | **query ที่แก้แล้ว** สไตล์เดิม ทุกจุดที่แก้มีป้าย `-- [แก้ n]` · สคริปต์ใช้ไฟล์นี้ตรง ๆ |
| `load_ufund_app.py` | ดึงทีละเดือน → `_out\ufund_app.csv` + `_out\ufund_app_import.sql` · `--load` ส่ง CSV ขึ้น 250 |
| `diag\01_dup_keys.py` | นับคีย์ซ้ำในแต่ละตารางที่ join |
| `diag\02_dup_apps.py` | นับใบสมัครที่เบิ้ลแยกตามสาเหตุ + ประเภทเบอร์ |
| `diag\03_probe_slow.py` | จับเวลาแต่ละส่วนของ query (หาว่าตัวไหนช้า) |
| `diag\04_probe_hash.py` | ทดสอบ hash join กับตารางใบเสนอราคา + ดู index |
| `diag\05_model_dup.py` | ตัวอย่างรหัสรุ่นที่ซ้ำใน `M_Model` |
| `_out\` | ผลลัพธ์ (CSV · log) — **ไม่ commit** |

ทุกสคริปต์อ่าน ITOS อย่างเดียว ผ่าน K2 (profile `k2` ใน `D:\SSOT_TEST\02_code\db.py`) → linked server `ILOAN_DATASOURCE` · ห้าม `NOLOCK`

## 1. ทำไม query เดิมเบิ้ล (สำรวจ 26 พ.ย. 2026)

ใบสมัคร 1,251,314 ใบ แต่ query คืน 1,313,467 แถว · เบิ้ล **59,336 ใบ** · ตาราง join 4 ตัวมีหลายแถวต่อคีย์

| ป้าย | join | ต้นเหตุ | ใบที่เบิ้ล | แก้ |
|---|---|---|---:|---|
| [แก้ 1] | `M_CUST_PHONE_NO` | ลูกค้า 28,678 คนมีหลายเบอร์ (สูงสุด 7): มือถือ P02 · ที่ทำงาน P03 · เบอร์เก่า `ACTIVE=0` · join ยังอยู่แม้ comment `mobile.number` ออกแล้ว | 28,604 | CTE `mobile1`: P02 + active=1 + เบอร์ล่าสุด 1 เบอร์ |
| [แก้ 2] | `INTERFACE_QUOTATIONS` | ใบเสนอราคา 5 ใบมีแถว `is_active=1` สองแถว | 5 | CTE `quotation1`: group by → `product_series` ของแถวที่อัปเดตล่าสุด |
| [แก้ 3] | `M_Model` | `MODEL_CODE` (บาร์โค้ด) 90 รหัสมี 2 แถว เหมือนกันทุกช่อง ต่างแค่ `MODEL_ID` / วันที่สร้าง (ระบบ sync master import ซ้ำ · เช่น iPad Mini 6th Gen) | 31,025 | CTE `model1`: 1 แถวต่อรหัส (active ก่อน → อัปเดตล่าสุด → model_id) |
| [แก้ 4] | `CM_M_COMPANY_BRANCH` | สาขา `0000` มี 2 ภาษา (THA / EN) | 0 | `and brn.LANGUAGE_TYPE = 'THA'` |
| [แก้ 6] | `CM_M_COMPANY_BRANCH` | **`R_APPLICATION.COMP_BRANCH_CODE` เก็บ `BRANCH_ID` ไม่ใช่รหัสสาขา** · ต่อด้วยรหัส → ชื่อว่าง 747k ใบ และ 505k ใบได้ชื่อ**ผิดสาขา** (ค่าตรงทั้งรหัสและ ID ของคนละสาขา) · ยืนยัน: อ่านเป็น BRANCH_ID แล้วบริษัทตรงกับ `COMP_CODE` ของใบสมัคร (2 → BaNANA · 3 → Studio7) · อ่านเป็นรหัสปนกันหลายบริษัท | ทั้งหมด | join `CAST(BRANCH_ID AS varchar) = COMP_BRANCH_CODE` → มีชื่อ 1,252,080 / 1,252,137 (57 ใบ BRANCH_ID ไม่มีใน master) |
| [แก้ 5] | reason ×3 | `a + b` → NULL ทั้งค่าถ้าช่องใดว่าง (ไม่เกี่ยวกับเบิ้ล) | – | `concat(...)` |

- 298 ใบโดนทั้งเบอร์และรุ่น (59,604 − 59,336)
- join อื่นเป็น 1 ต่อ 1 อยู่แล้ว: คำนำหน้า · `M_CUST_CUSTOMER` · AppSubStatus · วันที่ reject / cancel (group by แล้ว)
- **ยังไม่แก้ รอเจ้าของ query:** `reject_reason` ใช้ `APPROVE_REASON_DESC` น่าจะผิดคอลัมน์
- **ควรแจ้งทีม ITOS:** ลบแถวซ้ำใน `M_Model` (query อื่นที่ join ตรง ๆ ก็เบิ้ล)

## 2. ทำไมดึงช้า / timeout

- linked server ตัด query ที่เกิน 600 วินาที (`Query timeout expired` · error 7399 / 7412)
- join 10 ตารางผ่านชื่อ 4 ส่วน → K2 ลากตารางมา join เอง → เกิน 600s
- ใช้ `OPENQUERY` ให้รันบน ITOS แล้ว + แบ่งทีละเดือน · แต่ยังช้าที่ **`INTERFACE_QUOTATIONS` ไม่มี index เลย** (180+ คอลัมน์)

| ทดสอบ (เดือน ต.ค. 2026) | เวลา |
|---|---|
| `R_APPLICATION` เดือนเดียว (129,552 ใบ) | 2.3 วิ |
| `R_APPLICATION_TRACK` status R เดือนเดียว | 0.8 วิ |
| ใบเสนอราคา กรองด้วย `in (...)` | > 600 วิ (ถูกตัด) |
| ใบเสนอราคา บังคับ `option (hash join)` | 111 วิ |
| ใบเสนอราคา `row_number` ทั้งตาราง | > 580 วิ (ถูกตัด) |
| ใบเสนอราคา ดึง 3 คอลัมน์ทุกแถวมาเลือกในสคริปต์ | > 20 นาที (ถูกตัด · ส่งข้อมูลผ่าน linked server ช้า) |
| ใบเสนอราคา `group by` ทั้งตาราง (ตอนสำรวจ) | 53–91 วิ |

→ [แก้ 2] จึงใช้ `group by quotation_id` + `max(วันที่อัปเดต|product_series)` แทน `row_number`

**ขอทีม ITOS (แก้ถาวร · query อื่นเร็วขึ้นด้วย):**
```sql
CREATE INDEX IX_INTERFACE_QUOTATIONS_QUOTATION_ID
ON dbo.INTERFACE_QUOTATIONS (QUOTATION_ID) INCLUDE (IS_ACTIVE, PRODUCT_SERIES, UPDATE_DATE);
```

## 3. ขั้นตอนนำเข้า (ใช้จริง: ELT · ดึงตารางดิบมา join บน 250)

join บนเครื่อง ITOS ไม่ทันเพดาน 600 วิ ทุกแบบ → ดึง **ตารางดิบเฉพาะคอลัมน์ที่ใช้** มาไว้ใน schema ของเรา `raw_itos` (ฐาน `_db1_` บน 250) แล้ว join บน 250
(ไอเดียผู้ใช้ 26 พ.ย. 2026) · ตรรกะเดียวกับ `ufund_app.sql` ทุกข้อ [แก้ 1–5]

```bash
cd D:\SSOT_TEST\migrate_oper_ufund
python elt_ufund_app.py --step fast     # ใบสมัคร + track + ตารางเล็ก → build ตาราง (~8 นาที)
python elt_ufund_app.py --step quot     # ใบเสนอราคา active ทั้งตาราง (อ่านไหลยาว ไม่มีเพดานเวลา · ช้า)
python elt_ufund_app.py --step build    # join ใหม่หลังได้ใบเสนอราคา → 3 คอลัมน์รุ่นเต็ม (~15 วิ)
```

| ตารางดิบบน 250 (`_db1_`.raw_itos) | มาจาก ITOS | วิธีดึง |
|---|---|---|
| `ufund_application` | `R_APPLICATION` 17 คอลัมน์ที่ใช้ | ทีละเดือนตาม `DOCUMENT_DATE` (~20 วิ/เดือน ช่วงหลัง) |
| `ufund_track` | `R_APPLICATION_TRACK` → `max(create_date)` ของ R / C1,C2 ต่อใบ | ทีละเดือน · group by บน ITOS |
| `ufund_model` · `ufund_branch` · `ufund_master` | `M_Model` · `CM_M_COMPANY_BRANCH` (THA) · `HP_COMMON_MASTER` (CustomerTitle, AppSubStatus) | ทั้งตาราง (เล็ก) |
| `ufund_quotation` | `INTERFACE_QUOTATIONS` (`QUOTATION_ID`, `PRODUCT_SERIES`, `UPDATE_DATE` · active) | อ่านไหลยาวรอบเดียว · ไม่ sort / group บน ITOS |

- `build`: join บน 250 → `[Public-Zone].Operation.Ufund_App_load` → ตรวจ (แถว = ใบไม่ซ้ำ = ใบดิบ · สาขา / master / track ไม่มีคีย์ซ้ำ) → PK `application_id` → สลับชื่อเป็น `Ufund_App` (ตารางเดิมไม่หายระหว่างสร้าง)
- ไม่ join `M_CUST_PHONE_NO` / `M_CUST_CUSTOMER`: ไม่มีคอลัมน์ไหนถูก select (ต้นฉบับ comment ไว้หมด) → ผลเหมือนกัน (สองตารางนี้ทำให้เบิ้ลอย่างเดียว)
- เพิ่มคอลัมน์ `loaded_at` (เวลาที่ build)
- ปลายทาง: ฐาน `[Public-Zone]` · schema `Operation` (สร้างใหม่ ผู้ใช้อนุมัติ 26 พ.ย. 2026)
- คอลัมน์ข้อมูลส่วนตัวเป็น `'xx'` ตามต้นฉบับ → ไม่มีชื่อ / เลขบัตร / เบอร์จริง
- **ยังไม่ได้ทำ:** ให้สิทธิ์อ่านตารางกับคนอื่น · รันอัตโนมัติรายคืน (รีเฟรช = รัน `fast` → `quot` → `build`)

ทางเลือกเดิม (ไม่ใช้แล้ว เก็บไว้อ้างอิง): `load_ufund_app.py` ดึงทั้ง query ทีละเดือนเป็น CSV แล้ว `--load` / SSMS Import Flat File / `BULK INSERT` (ต้องก๊อป CSV ไปไว้บน 250) — ช้าเพราะ join ใบเสนอราคาบน ITOS

### ผลตรวจข้อมูล (26 พ.ย. 2026 · ตรวจกับต้นทาง ITOS แล้ว)

| คอลัมน์ | มีค่า | หมายเหตุ |
|---|---:|---|
| ทั้งหมด | 1,252,137 ใบ | ไม่ซ้ำ · 28 ส.ค. 2020 → 26 พ.ย. 2026 |
| `application_branch_name` | 1,252,080 | หลัง [แก้ 6] (เดิม 505,094 และบางส่วนผิดสาขา) · 57 ใบ BRANCH_ID ไม่มีใน master |
| `application_status_description` | 736,758 | สถานะ `O` (515k ใบ) ไม่มี sub_status → ไม่มีคำอธิบาย (เหมือน query เดิม) |
| `credit_score` · `approve_date` · `approve_reason` · `reject_reason` | 0 | **ว่างทั้งคอลัมน์ที่ ITOS** (`SCORING_TOTAL` · `APPROVE_CREATEDATE` · `APPROVE_REASON_DESC` · `ANALYST_REASON_DESC` · `CANCEL_CODE` = 0 จาก 1,252,146 · `R_CONTRACT` ก็ว่าง) |

**ค้นแหล่งอื่นใน ITOS (26 พ.ย. 2026):**
- คะแนน: `R_APP_SCORING` / `R_CONT_SCORING` มีโครงสร้างแต่ **0 แถว** · `SCORING_GRADE` ว่าง → **ไม่มีคะแนนเครดิตใน ITOS** (`ITOS_STAGE_CONTRACT_BASE.CREDIT_SCORING` เคยสำรวจแล้วเป็นวงเงินบาท ไม่ใช่คะแนน)
- วันอนุมัติ: `R_APP_APPROVEL` (ผลพิจารณาเครดิต) `CA_STATUS_CODE` = DV 571,899 ใบ · RJ 571,551 · RW 52,049 · PA 162 · มี `CREATE_DATE` · DV ≈ ใบที่ track ผ่าน AW "รอเปิดสัญญา" (572,050) และ RJ ≈ R "ไม่อนุมัติ" (571,546) → **น่าจะ** DV = อนุมัติ (ยังไม่ยืนยันกับทีม) → เติม `approve_date` ได้ถ้าทีมยืนยัน
- เหตุผล: `R_APP_APPROVEL.MEMO` ของ DV / RJ เกือบทั้งหมดว่าง · RW เป็นข้อความอิสระขอเอกสารเพิ่ม (เช่น ขอ Bank Statement) อาจมีข้อมูลส่วนตัว → **ไม่ดึงขึ้น Public-Zone** · `R_APPLICATION_TRACK.REASON_DESC` มีเฉพาะสถานะ O (417k)
| `reject_date` · `cancle_date` · `cancle_reason` | 571,531 · 28,521 · 28,840 | |
| `product_series` · `application_model` · `application_model_brand` | 1,153,766 | ที่เหลือ 98,371 ใบไม่มีใบเสนอราคา active ใน `INTERFACE_QUOTATIONS` · ยี่ห้อหลัก Apple 691,733 · OPPO 146,398 · Vivo 136,734 |

## 4. บันทึกการรัน

| วันที่ | ขั้น | ผล |
|---|---|---|
| 26 พ.ย. 2026 | สำรวจสาเหตุเบิ้ล | ดูข้อ 1 |
| 26 พ.ย. 2026 | dry-run แบบ join ตรง / `in (...)` / hash join / ดึงทุกแถว | timeout ทุกแบบ (ข้อ 2) |
| 26 พ.ย. 2026 20:08–20:16 | ELT `fast` (ใบสมัคร 274 วิ · track 160 วิ) | ✓ ดึงครบ · build ครั้งแรกพังเพราะตารางใบเสนอราคาชั่วคราวชนิดผิด (bigint) → แก้แล้ว |
| 26 พ.ย. 2026 20:16 | `build` | ✓ `[Public-Zone].Operation.Ufund_App` 1,252,137 ใบ ไม่ซ้ำ · 13 วิ · 3 คอลัมน์รุ่นยังว่าง (รอ `quot`) |
| 26 พ.ย. 2026 20:09–21:29 | `quot` | ✓ 1,154,220 แถว (ใบเสนอราคา active) · 80.8 นาที |
| 26 พ.ย. 2026 21:30 | `build` (อัตโนมัติหลัง quot) | ✓ 1,252,137 ใบ ไม่ซ้ำ · มีรุ่นสินค้า 1,153,766 ใบ (ทุก product_series เจอรุ่น) · 98,371 ใบไม่มีใบเสนอราคา active · 17 วิ · แจ้งอีเมลอัตโนมัติ |
| 26 พ.ย. 2026 21:59 | [แก้ 6] สาขาด้วย BRANCH_ID + `build` | ✓ มีชื่อสาขา 1,252,080 ใบ (เดิม 505,094 · บางส่วนผิดสาขา) |

## 5. Ufund_Portfolio (โฟลเดอร์ `portfolio\`)

query ต้นฉบับของทีม: `portfolio\ufund_portfolio_original.sql` → `[Public-Zone].Operation.Ufund_Portfolio` · 1 แถวต่อ 1 `contract_id`

- ตรวจ join ทุกตัวเป็น 1 ต่อ 1: `R_CONTRACT` 515,184 สัญญา = `R_CONT_ASSET` · `M_ASSET_OTHER` / `M_MODEL` / `M_BRAND` / `CASH_RECEIVE_T_Contract` / `CASH_RECEIVE_Installment` ไม่มีคีย์ซ้ำ → **query นี้ไม่เบิ้ล**
- `CASH_RECEIVE_Installment_Detail` 11,991,749 แถว (515,559 สัญญา) · OUTER APPLY ต่อสัญญา = group by `InsD_ContractId` (ลองบน ITOS ก่อน · ไม่ทัน 600 วิ → อ่านไหลแถวดิบแล้วสรุปบน 250)
- `@Today` = วันที่ build บน 250 → อายุหนี้ / สถานะ OD เป็นภาพ ณ วันโหลด · เพิ่มคอลัมน์ `as_of_date` + `loaded_at`
- ตารางดิบ: `_db1_`.`raw_itos.ufund_pf_*`

```bash
python portfolio\elt_ufund_portfolio.py --step all     # raw + build
python portfolio\elt_ufund_portfolio.py --step build   # join ใหม่อย่างเดียว (เช่น อัปเดต as_of_date)
```
แจ้งผลทางอีเมล: `_out\run_portfolio_notify.sh` → `send_mail.ps1` (Outlook → saponsarub@gmail.com)

**ผลรันครั้งแรก (26 พ.ย. 2026 22:02–22:44):** ✓ `[Public-Zone].Operation.Ufund_Portfolio` 515,184 สัญญา ไม่ซ้ำ
- ดึงดิบ 41 นาที (รายละเอียดงวด: group by บน ITOS ไม่ทัน 580 วิ → อ่านไหล 11,991,773 แถว 25 นาที → สรุปบน 250) · build 8 วิ · แจ้งอีเมลแล้ว
- สถานะ ณ 26 พ.ย. 2026: Current 472,899 · Close 21,532 · Write Off 12,628 · OD1 2,244 · Terminate 1,720 · OD2 1,405 · OD3 1,159 · OD4 990 · OD5 497 · OD6 110
- มีรุ่น / ยี่ห้อ 515,182 · วันครบกำหนดงวดถัดไป 493,616 (ที่เหลือปิด / ไม่มีงวดค้าง) · วันปิดสัญญา 21,532

## 6. Data dictionary และ login สำหรับรายงาน

- `Ufund_Data_Dictionary.xlsx` (สร้างด้วย `make_data_dictionary.py`): ฉบับแก้ไขของ `ufund portfilio table design.xlsx` ของทีม
  - คอลัมน์ A–H เดิมคงไว้ทุกแถว · เพิ่ม I–Q: ตารางบน 250 · คอลัมน์ · ชนิดจริง · มีค่ากี่แถว / ทั้งหมด / % · ที่มาใน ITOS · สถานะ · หมายเหตุ
  - สถานะ 70 ฟิลด์: มีข้อมูล 46 · ซ่อน ('xx') 14 · ไม่อยู่ใน query 4 · ว่างที่ต้นทาง 3 · ไม่มีใน ITOS 2 · มีบางส่วน 2 (รวมแถวใหม่ product_series · application_sub_status_id · loaded_at · as_of_date)
  - จำนวนแถวอ่านจาก `_out\dict_profile.json` (profile ตาราง 26 พ.ย. 2026)
- `create_login_oper_report.sql`: สร้าง login `oper-report-31199` อ่านอย่างเดียวเฉพาะ `[Public-Zone]` (db_datareader) · รหัสผ่านไม่อยู่ในไฟล์ (แทน `<<PASSWORD>>` ตอนรัน)
- `Ufund_Data_Dictionary_simple.xlsx` (`make_data_dict_simple.py`): **data dictionary ฉบับใช้งาน** ฟอร์มเดียวกับที่ทีมส่งมา (8 คอลัมน์) · sheet ละตาราง (Ufund_App 35 · Ufund_Portfolio 31 ฟิลด์) + sheet `tables` · อธิบายสั้น ๆ มีเฉพาะคอลัมน์ที่อยู่ในตารางจริง
- `add_remarks.py`: เติมสรุป มี / ไม่มี / แก้ความเข้าใจ ลงคอลัมน์ remark ของไฟล์เดิมของทีม (สำรองไว้ `_out\backup_ufund_portfilio_table_design.xlsx`)

## 7. Pipeline อัปเดตข้อมูล (27 พ.ย. 2026)

รันทั้งสองตารางในคำสั่งเดียว เรียงขั้นให้เอง · ตรวจก่อนสลับตาราง · ส่งอีเมลสรุปถึง saponsarub@gmail.com (สถานะ + ตัวเลข ไม่มีข้อมูลลูกค้า)

```
cd D:\SSOT_TEST\migrate_oper_ufund
python pipeline_ufund.py                 เต็ม ≈ 2 ชม. 15 นาที (ใบสมัคร 8 น. → ใบเสนอราคา 81 น. → build → portfolio 42 น.)
python pipeline_ufund.py --quick         ข้ามใบเสนอราคา ≈ 50 นาที (ใบสมัครใหม่หลังรอบใบเสนอราคาล่าสุดจะไม่มีรุ่น)
python pipeline_ufund.py --only portfolio   เฉพาะ Ufund_Portfolio (--only app = เฉพาะ Ufund_App)
python pipeline_ufund.py --dry-run       ดูขั้นตอนอย่างเดียว · --no-mail = ไม่ส่งอีเมล
run_pipeline.bat [ตัวเลือกเดียวกัน]       ดับเบิลคลิก / ให้ Task Scheduler เรียก
```

- ขั้นไหนล้ม: ตารางเดิมบน Public-Zone ยังอยู่ครบ (build สร้าง `_load` → ตรวจยอด / คีย์ไม่ซ้ำ → ค่อยสลับ) · ใบสมัครล้มไม่หยุด portfolio · exit code 1 + อีเมลหัว "มีปัญหา ✗" พร้อมบรรทัดท้ายของขั้นที่ล้ม
- กันรันซ้อน: `_out\pipeline.lock` (ถ้าเครื่องดับกลางรอบ ลบไฟล์นี้ก่อนรันใหม่)
- log: `_out\logs\pipeline_*.log` (รวม output ทุกขั้น) · อีเมลล่าสุด `_out\mail_pipeline.txt`
- Ufund_Portfolio คำนวณวันค้าง / OD ณ วันที่รัน (`as_of_date`) → รันวันไหนได้สถานะของวันนั้น
- ตั้งรันอัตโนมัติ: `powershell -File schedule_pipeline.ps1 -At "01:00"` (เพิ่ม `-Quick` ถ้าไม่อยากรอใบเสนอราคา) · รันเฉพาะตอน user login อยู่ เพราะใช้ env `SSOT_TEST_*` และ Outlook ของ user นี้ · **ยังไม่ได้ตั้ง**
- ทดสอบ 27 พ.ย. 2026: `--dry-run` ✓ · สรุปตัวเลขจากตารางจริง ✓ · ตัวรันขั้นย่อย (ขั้น small) ✓ · ยังไม่ได้รันเต็มรอบผ่าน pipeline

