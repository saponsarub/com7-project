# EV7 Taxi DB Overview

**ฐานหลังส่งมอบของแท็กซี่ EV7** — สัญญาเช่าซื้อ · ตารางงวด · การชำระเงิน / ธนาคาร · ติดตามหนี้ · GPS และการตัด-คืนการชาร์จไฟ
ต้นน้ำ (lead → ส่งมอบรถ) อยู่ที่ [[GI Core Overview|GI Core]] · ระบบรอบข้าง → [[EV System Landscape]] · ใช้กับโปรเจกต์ [[EV7 Taxi Tracking Map]] · [[EV7 Taxi Monitor - App Guide]]
probe ครั้งแรก 2026-11-16 · **ตรวจซ้ำ 2026-11-18** (`scripts/evgi/verify_ev7db.py` · อ่านอย่างเดียว)

| | |
|---|---|
| Server | SQL Server **2019** · `43.254.133.143\LOB_DB_PROD,1433` |
| ฐาน | **`EV7`** · schema `dbo` · **50 ตาราง** · 48.3M แถว · **~21 GB** · ว่าง 9 ตาราง · สร้าง มี.ค.–พ.ย. 2026 |
| ต่อจากโค้ด | `scripts/db.py` profile **`ev7`** · env **`EV7DB_USER` / `EV7DB_PWD`** (ไม่ใช่ `EV7_USER` — ชื่อนั้นเป็นรหัสเข้าเว็บ dashboard) |
| ⚠️ กติกา | นับแถวด้วย `sys.partitions` แทน `COUNT(*)` · `WITH (NOLOCK)` + `TOP` / ช่วงเวลาเสมอ · **ห้ามสแกน** `EV7_SMARTTAXI_TRACKING` (42M แถว) และ `EV7_DOCUMENT_OPERATION` (6.8 GB) |
| ไม่ใช่ | **ไม่ใช่ GI Core** · ไม่ใช่แหล่งลูกค้าหลักของ SSOT (ลูกค้าชุดนี้มีครบใน GI Core แล้ว — ดูการตรวจข้ามฐานด้านล่าง) |

---

## ตารางแบ่งตามเรื่อง

| เรื่อง | ตาราง | แถว | เก็บอะไร |
|---|---|--:|---|
| **GPS / รถ** | `EV7_SMARTTAXI_TRACKING` | 42.4M (13.2 GB) | ตำแหน่งราย record: รถ (`SMARTTAXI_ID_CAR` · ทะเบียน · เลขตัวถัง) · วัน/เวลา · มิเตอร์ · เครื่อง · แบตเตอรี่ · สัญญาณ GPS · lat/long · ความเร็ว · ทิศ — **ไม่มีข้อมูลลูกค้า** |
| | `EV7_SMARTTAXI_HISTORY_STATUS_CHARGE` | 2,514 | สั่ง **ตัด / คืนการชาร์จไฟ** ผ่าน API (`CUT_CHARGE` · `RESTORE_CHARGE`) ราย `CONTRACT_NO` — เริ่ม 2026-11-11 |
| **ลูกค้า / สัญญา** | `EV7_CUSTOMER_OPERATION` | 2,844 | ลูกค้าที่รับรถ: ชื่อ · `identitycard` · ที่อยู่ (ตำบล/อำเภอ/จังหวัด) · รุ่น · VIN · ทะเบียน · วันทำสัญญา · ประเภทสัญญา · แคมเปญ · **`id_taxi` = GI Core `taxi.id_taxi`** |
| | `EV7_ContractInformation` | 2,661 | สัญญา: `CONTRACT_NO` · วันเริ่ม · งวด · ค่างวด · `CUSTOMER_NAME` (ชื่อเต็มช่องเดียว) · `CITIZEN_ID` · `PHONE` · ทะเบียน |
| | `EV7_DOCUMENT_OPERATION` · `EV7_Document_File` | 2,943 · 313 | เอกสารสัญญา — **6.8 GB + 165 MB** (เก็บตัวไฟล์ไว้ในตาราง `[อนุมาน]`) |
| | `EV7_CONTRACT_RTO` · `EV7_CONTRACT_STR` · `TEMP_TERMINATE_CONTRACT` | 1,983 · 38 · 1,792 | งานเกี่ยวกับสัญญา (RTO · ยกเลิกสัญญา) |
| | `EV7_INSURANCE_OPERATION` | 204 | ประกันรถ |
| **งวด / ยอดที่ต้องจ่าย** | `EV7_CUSTOMER_CARD` | 2.60M | **ตารางงวดรายวัน** ราย `CONTRACT_NO` + `INSTALL_NO`: `DUE_DATE` · ค่างวด · ค่าอื่น · ค่าธรรมเนียม · M-Flow · ส่วนลด · ยอดรวม · สถานะ — งวด 2025-04 → 2029-11 · 2,765 สัญญา |
| | `EV7TobePaid` | 1.62M | ปฏิทินยอดที่ต้องจ่ายรายวันต่อสัญญา (วัน · สัปดาห์ · `InvoiceAmount`) |
| **รับเงิน / ธนาคาร** | `EV7_BANK_IMPORT` · `EV7_BANK_IMPORT_SCB` · `EV7_SCB_INTRADAY_PAYMENT` | 521k · 5,189 · 26k | ไฟล์ธนาคาร / รายการรับเงินระหว่างวัน (SCB) |
| | `EV7_KBANK_BILLPAYMENT` · `EV7_KBANK_BILLER_TRANSACTION` · `EV7_mflow_Payments` | 2,641 · 1,875 · 2,016 | ช่องทาง KBank · M-Flow |
| | `EV7_HISTORY_PAID` | 542k | ตัดชำระ: จับคู่ยอดรับกับงวด |
| | `EV7_SUSPENSE` · `EV7_HISTORY_SUSPENSE` · `EV7_HISTORY_MOVE_BANK_UNKNOWN` | 1,403 · 18,551 · 541 | เงินรอตรวจสอบ / ไม่รู้ที่มา |
| | `EV7_HISTORY_WAIVE` · `EV7_HISTORY_EXPENSE` | 6,860 · 201 | ยกเว้นยอด · ค่าใช้จ่าย |
| **ติดตามหนี้** | `EV7_COLLECTION_HIST` · `EV7_HISTORY_COLLECTION` | 350k · 118k | ประวัติติดตาม |
| | `EV7_NOTIFY` | 15,275 | งานแจ้งเตือนราย `contractNo` (สถานะ · retry · error) |
| **master** | `MAS_STATUS` · `MAS_BANK_GROUP` · `MAS_BANK_REF` · `MAS_SearchType` · `MAS_USE_SUSPENSE` | 34 · 19 · 6 · 4 · 3 | รหัสสถานะ · ธนาคาร |
| **สำรอง / ทดสอบ / log** | `BACKUP_*` (5) · `TEMP_*` · `TEST_SMART_TAXI` · `LOG_*` | — | ไม่ใช่ข้อมูลจริง — ข้ามตอนดึง |
| **ว่าง** | `EV7_PERSON` · `EV7_RECEIPT` · `EV7_CREDIT_NOTE` · `EV7_PAYMENT_EXPENSE` · `EV7_ContractOtherExpense` · `EV7_KBANK_ODD_REGISTERINIT` · `EV7_BANK_IMPORT_SCB_HISTORICAL_KEY` · `LOG_EV7_*` | 0 | ยังไม่ใช้ |

---

## ลูกค้าและสัญญา (ตรวจ 2026-11-18)

- `EV7_CUSTOMER_OPERATION` 2,844 แถว — เลขบัตร 13 หลักครบ **100%** · ไม่ซ้ำ 2,841 · สัญญาแรก 2025-05-06 → ล่าสุดวันนี้
  - สถานะ: `delivery` 2,046 · `cancel` 648 · `check_slip_delivery` 149 · `wait_contract` 1
  - ประเภทสัญญา: ระยะยาว 343 · ระยะสั้น 85 · ไม่ระบุ 2,416
- `EV7_ContractInformation` 2,661 แถว (2,659 สัญญา · ประเภท `EV7` ทั้งหมด · เริ่ม 2025-04-10 → 2026-11-17) — `CITIZEN_ID` 704 · `PHONE` 684 → **ใช้ `EV7_CUSTOMER_OPERATION` เป็นแหล่งเลขบัตร**
- หลัง cleansing (2026-11-16 · `scripts/ev7/ev7_customer_cleansing.ipynb`): 5,481 แถวจาก 2 ตาราง → **3,026 คนไม่ซ้ำ** · มีเลขบัตร 94% · มือถือ 23%

**ตรวจข้ามฐานกับ GI Core** — ข้อมูลสอดคล้องกัน ✅
| ตรวจ | ผล |
|---|---|
| `EV7_CUSTOMER_OPERATION.id_taxi` → GI Core `taxi.id_taxi` | **2,843 / 2,844** เจอ · ในนั้น GI สถานะ `delivery` 2,758 |
| เลขบัตรลูกค้า EV7 → GI Core `customers` (hash) | **2,839 / 2,840 (100%)** |
| แท็กซี่ที่ GI บันทึก `delivery` → มีเลขบัตรในฐาน EV7 | **2,752 / 2,754** |
| มือถือใน `EV7_ContractInformation` → GI Core taxi | 668 / 672 |

⇒ **คีย์เชื่อม 2 ฐาน = `id_taxi`** (ตรงกว่าเลขบัตร) · ส่วนต่างเล็กน้อยระหว่างสถานะ 2 ฐาน (GI `delivery` 2,758 vs EV7 `delivery` 2,046 + `cancel` 648) = สัญญาที่ยกเลิกหลังส่งมอบ GI ไม่ได้อัปเดตกลับ `[อนุมาน]`

---

## ตัดการชาร์จไฟเมื่อค้างชำระ (เริ่มจริง 2026-11-11)

`EV7_SMARTTAXI_HISTORY_STATUS_CHARGE` — คำสั่ง `CUT_CHARGE` 2,214 ครั้ง · `RESTORE_CHARGE` 300 ครั้ง (ถึง 18 พ.ย.) · รถที่ถูกตัดอย่างน้อย 355 คัน
ตรงกับนโยบาย "EV7 มีแค่ 4OD (4 วัน) และจะตัดไม่ให้ชาร์จไฟ" ใน [[EV Business]] — ข้อมูลนี้ใช้ทำรายงานความเสี่ยง / ติดตามหนี้ได้ทันที

---

## ข้อควรระวัง

- GPS 42M แถวโตทุกวัน → ดึงแบบ incremental เท่านั้น (`scripts/taxi/ev7_sync.py` ทำอยู่แล้ว)
- `EV7_DOCUMENT_OPERATION` ใหญ่ 6.8 GB จาก 2,943 แถว → **ห้าม `SELECT *`** · เลือกเฉพาะคอลัมน์ที่ไม่ใช่ไฟล์
- ตาราง `BACKUP_*` / `TEMP_*` / `TEST_*` ซ้ำกับตารางจริง → ข้ามทุกครั้ง
- ชื่อ/ที่อยู่/เลขบัตรเป็นข้อมูลส่วนบุคคล → [[Consent & PDPA]]

[[GI Core Overview]] · [[EV System Landscape]] · [[EV Business]] · [[EV7 Taxi Tracking Map]] · [[EV7 Taxi - Spec Requirements & Gap]]
