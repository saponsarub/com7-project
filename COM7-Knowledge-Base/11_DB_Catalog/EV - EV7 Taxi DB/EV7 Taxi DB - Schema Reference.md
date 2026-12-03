# EV7 Taxi DB - Schema Reference

> **สร้างอัตโนมัติ** จาก `_data/` ในโฟลเดอร์นี้ · snapshot 2026-11-18 · profile 2026-11-18
> สร้างใหม่: `python scripts/dbdoc/catalog.py --db ev7` → `profile.py --db ev7` → `render_md.py` · **วิธี query / join / ข้อควรระวัง → [[EV7 Taxi DB - Query Guide]]**

| | |
|---|---|
| ฐาน | EV7 Taxi DB (LOB_DB_PROD) |
| Engine | mssql · Microsoft SQL Server 2019 (RTM-GDR) (KB4517790) - 15.0.2070.41 (X64)  |
| เข้าถึง | `scripts/db.py` profile `ev7` · database `EV7` |
| ขนาด | 50 ตาราง · 11 view · 731 คอลัมน์ · 2 FK · แถวรวม ~48,377,262 |
| Profile | 15 ตารางสำคัญ (ตัวอย่างแถวล่าสุด ≤ 20,000) · lookup 5 ตาราง → [[EV7 Taxi DB - Lookups]] |

**อ่านตารางคอลัมน์**: `null%` = % แถวในตัวอย่างที่ว่าง (NULL / '') · `distinct` = ค่าไม่ซ้ำในตัวอย่าง · ค่า = ค่าที่พบบ่อย (รหัส/สถานะ) หรือช่วง min → max หรือรูปแบบ (mobile / id13 / email / thai / masked = % ของค่าที่ไม่ว่าง) · 🔒 = ข้อมูลส่วนบุคคล (ไม่เก็บค่า)

## ตารางสำคัญ

### `dbo.EV7_CUSTOMER_OPERATION`

แถว ~2,847 · PK `id_taxi` · ตัวอย่าง 2,847 แถว (whole table)
ถูกอ้างโดย: `EV7_DOCUMENT_OPERATION.id_taxi`

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_taxi` 🔑 | bigint | 0 | 2,847 | 39 → 20508 |
| `prefix` 🔒 | nvarchar(300) | 0 | 3 | thai 100% · len ~3 |
| `first_name` 🔒 | nvarchar(300) | 0 | 1,900 | thai 100% · len ~6 |
| `last_name` 🔒 | nvarchar(300) | 0 | 2,727 | thai 100% · len ~8 |
| `address` 🔒 | nvarchar(300) | 0 | 2,753 | thai 100% · len ~106 |
| `district` | nvarchar(300) | 0 | 1,248 | thai 100% · len ~8 |
| `amphure` | nvarchar(300) | 0 | 593 | thai 100% · len ~9 |
| `province` | nvarchar(300) | 0 | 76 | thai 100% · len ~8 |
| `zipcode` 🔒 | nvarchar(300) | 0 | 578 | digits_only 100% · len ~5 |
| `car_model` | nvarchar(300) | 0 | 2 | AION Y PLUS (77%) / AION ES (23%) |
| `car_series` | nvarchar(300) | 0 | 4 | 490 TAXI (42%) / 410 TAXI (35%) / TAXI (23%) / Taxi (0%) |
| `vin_no` 🔒 | nvarchar(300) | 0 | 2,636 | len ~17 |
| `register_no` 🔒 | nvarchar(300) | 0 | 2,635 | thai 100% · len ~7 |
| `motor_no` 🔒 | nvarchar(300) | 28 | 1,895 | len ~26 |
| `status` | nvarchar(300) | 0 | 4 | delivery (72%) / cancel (23%) / check_slip_delivery (5%) / wait_contract (0%) |
| `contract_docs` | nvarchar(300) | 0 | 2,847 | digits_only 100% · len ~7 |
| `contract_date` | datetime2 | 29 | 2,032 | 2025-05-06 04:28:28 → 2026-11-18 11:11:11 |
| `identitycard` 🔒 | nvarchar(20) | 0 | 2,844 | id13 100% · digits_only 100% · len ~13 |
| `price_contract` | nvarchar(20) | 0 | 6 | 777 (47%) / 888 (41%) / 799 (9%) / 850 (2%) / 950 (1%) / 830 (1%) |
| `start_date_contract` | datetime2 | 0 | 740 | 2025-01-23 06:00:00 → 2026-11-20 09:00:00 |
| `end_date_contract` | datetime2 | 0 | 741 | 2028-01-22 06:00:00 → 2029-11-19 09:00:00 |
| `get_car_location` | nvarchar(300) | 28 | 7 | Yard - Phra Pradaeng (95%) / AION GI Minburi (5%) / AION GI Mahachai (0%) / AION GI VIBHAVADI (0%) / Smart TA… |
| `campaign_name` 🔒 | nvarchar(300) | 94 | 4 | thai 100% · len ~34 |
| `campaign_price` | nchar(20) | 94 | 3 | 5001 (48%) / 3000 (45%) / 5000 (6%) |
| `type_contract` | nvarchar(300) | 85 | 2 | สัญญาระยะยาว (80%) / สัญญาระยะสั้น (20%) |
| `day_contract` | int | 85 | 1 | 972.0 (100%) |
| `createdAt` | datetime2 | 85 | 419 | 2026-08-19 10:02:13 → 2026-11-18 03:33:38 |
| `updatedAt` | datetime2 | 85 | 435 | 2026-08-20 03:03:24 → 2026-11-18 04:11:13 |

### `dbo.EV7_ContractInformation`

แถว ~2,661 · PK `CONTRACT_ID` · ตัวอย่าง 2,661 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `CONTRACT_ID` 🔑 | int | 0 | 2,661 | 1 → 2684 |
| `CONTRACT_NO` | nvarchar(50) | 0 | 2,659 | digits_only 100% · len ~7 |
| `CONTRACT_STRART` | date | 0 | 380 | len ~10 |
| `CONTRACT_PERIOD` | int | 0 | 1 | 972 (100%) |
| `CONTRACT_TYPE` | nvarchar(10) | 0 | 1 | EV7 (100%) |
| `INSTALL_AMT_TEMP` | decimal | 52 | 6 | 888.0 (49%) / 777.0 (25%) / 799.0 (19%) / 850.0 (3%) / 950.0 (2%) / 830.0 (2%) |
| `STATUS_ID` | int | 0 | 3 | 14 (81%) / 15 (18%) / 2 (0%) |
| `CUSTOMER_NAME` 🔒 | nvarchar(300) | 0 | 2,657 | thai 100% · len ~20 |
| `CITIZEN_ID` 🔒 | nvarchar(13) | 74 | 702 | id13 100% · digits_only 100% · len ~13 |
| `LICEND_PLATE` 🔒 | nvarchar(15) | 0 | 2,568 | thai 100% · len ~7 |
| `LINE_ID` 🔒 | nvarchar(150) | 100 | 1 | len ~6 |
| `PHONE` 🔒 | nvarchar(15) | 26 | 681 | mobile 35% · digits_only 35% · len ~4 |
| `EMP_OWNER` | nvarchar(100) | 100 | 1 | APiRaK.K (100%) |
| `CREATE_DATE` | datetime | 0 | 2,078 | 2025-04-19 00:00:00 → 2026-11-17 23:30:00 |
| `CREATE_BY` | nvarchar(50) | 0 | 4 | RPA (73%) / Data_OperSTD (26%) / Import Manual (0%) / APiRaK.K (0%) |
| `UPDATE_DATE` | datetime | 88 | 4 | 2026-03-26 15:49:12 → 2026-07-09 17:05:53 |
| `UPDATE_BY` | nvarchar(50) | 88 | 3 | Script Terminate (90%) / Rati.U (9%) / k2admin (0%) |

### `dbo.EV7_CUSTOMER_CARD`

แถว ~2,595,868 · PK `CUST_ID` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `CUST_ID` 🔑 | bigint | 0 | 20,000 | 165 → 2493670 |
| `CONTRACT_ID` | int | 0 | 386 | 2.0 → 2582.0 |
| `CONTRACT_NO` | nvarchar(20) | 0 | 387 | digits_only 100% · len ~7 |
| `INSTALL_NO` | int | 0 | 972 | 1 → 972 |
| `DUE_DATE` | date | 0 | 1,397 | len ~10 |
| `INSTALL_AMT` | decimal | 0 | 8 | 888.0 (44%) / 777.0 (39%) / 799.0 (8%) / 666.0 (7%) / 850.0 (1%) / 950.0 (1%) / 1013.0 (0%) / 0.0 (0%) |
| `OTHER_AMT` | decimal | 0 | 2 | 0.0 (96%) / 100.0 (4%) |
| `UP_FRONT_FEE` | decimal | 0 | 1 | 0.0 (100%) |
| `M_FLOW` | decimal | 0 | 1 | 0.0 (100%) |
| `DISCOUNT_AMT` | decimal | 0 | 1 | 0.0 (100%) |
| `TOTAL_AMT` | decimal | 0 | 10 | 888.0 (44%) / 777.0 (35%) / 799.0 (8%) / 666.0 (7%) / 877.0 (4%) / 850.0 (1%) / 950.0 (1%) / 1013.0 (0%) |
| `STATUS_ID` | int | 0 | 4 | 4 (73%) / 5 (26%) / 6 (0%) / 16 (0%) |
| `CREATE_DATE` | datetime | 0 | 143 | 2026-04-03 00:00:00 → 2026-10-20 23:30:00 |
| `CREATE_BY` | nvarchar(100) | 0 | 2 | Import (65%) / SP_CREATE_EV7_CUSTOMER_CARD (35%) |
| `UPDATE_DATE` | datetime | 70 | 4,994 | 2026-04-04 12:52:00 → 2026-11-18 08:45:03 |
| `UPDATE_BY` | nvarchar(100) | 31 | 12 |  (56%) / SYSTEM : SP_PAID_AND_SUSPENSE (37%) / SP : SP_UPDATE_INSURE (4%) / Manual 125 (1%) / pheeranat.c (1%… |

### `dbo.EV7TobePaid`

แถว ~1,619,786 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `Date` | date | 0 | 317 | len ~10 |
| `DayName` | nvarchar(30) | 0 | 7 | Monday (18%) / Saturday (16%) / Tuesday (15%) / Wednesday (14%) / Friday (13%) / Sunday (12%) / Thursday (12%) |
| `WeekNo` | int | 0 | 52 | 1 → 52 |
| `DayDigits` | int | 0 | 2 | 2 (66%) / 1 (34%) |
| `ContractNo` | nvarchar(20) | 0 | 1,551 | digits_only 100% · len ~7 |
| `InvoiceAmount` | decimal | 0 | 6 | 777.0 (48%) / 888.0 (30%) / 666.0 (12%) / 0.0 (10%) / 1013.0 (1%) / 902.0 (0%) |
| `Remark` 🔒 | nvarchar(200) | 0 | 8 | thai 10% · len ~2 |

### `dbo.EV7_HISTORY_PAID`

แถว ~542,500 · PK `PAID_ID` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `PAID_ID` 🔑 | int | 0 | 20,000 | 160 → 492839 |
| `REF_REPAY_TYPE` | nvarchar(50) | 0 | 2 | BANK_IMPORT (99%) / SUSPENSE (1%) |
| `REF_REPAY_ID` | int | 0 | 18,552 | 6 → 475941 |
| `REF_PAY_TYPE` | nvarchar(50) | 0 | 1 | CUST_CARD (100%) |
| `REF_PAY_ID` | int | 0 | 19,999 | 22 → 2390885 |
| `REMARK` 🔒 | nvarchar(500) | 100 | 0 |  |
| `STATUS_ID` | int | 0 | 2 | 1 (100%) / 2 (0%) |
| `CREATE_DATE` | datetime | 0 | 16,349 | 2025-05-04 17:30:00 → 2026-10-18 08:11:29 |
| `CREATE_BY` | nvarchar(100) | 0 | 9 | SYSTEM : SP_PAID_AND_SUSPENSE (99%) / pheeranat.c (0%) / Treenicha.K (0%) / siliruk.p (0%) / Yanika.T (0%) / … |
| `UPDATE_DATE` | datetime | 100 | 11 | 2026-04-28 17:16:41 → 2026-08-13 10:15:36 |
| `UPDATE_BY` | nvarchar(100) | 100 | 5 | SP : SP_UPDATE_INSURE (43%) / MIS MOS (32%) / SP : SP_WAIVE_INSTALL (11%) / SP : MANUAL_CANCEL_PAID (9%) / Ma… |

### `dbo.EV7_BANK_IMPORT`

แถว ~521,493 · PK `SEQ_ID` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `SEQ_ID` 🔑 | int | 0 | 20,000 | 66 → 390847 |
| `BANK_CUSTOMER_NAME` 🔒 | nvarchar(300) | 82 | 1,642 | thai 85% · len ~18 |
| `BANK_REF1` | nvarchar(20) | 0 | 1,785 | digits_only 99% · len ~7 |
| `BANK_REF2` | nvarchar(20) | 0 | 1,392 | digits_only 75% · len ~6 |
| `BANK_AMOUNT` | decimal | 0 | 128 | 0.1 → 20000.0 |
| `BANK_BM` | nvarchar(50) | 100 | 0 |  |
| `BANK_CODE` | nvarchar(50) | 100 | 0 |  |
| `BANK_NAME` 🔒 | nvarchar(20) | 0 | 1 | len ~3 |
| `BANK_ACCOUNT` 🔒 | nvarchar(50) | 100 | 0 |  |
| `BANK_DATETIME` | datetime | 0 | 15,971 | 2025-04-12 19:50:00 → 2026-08-19 01:37:34 |
| `IMPORT_DATETIME` | datetime | 0 | 37 | 2026-04-01 00:00:00 → 2026-08-20 07:30:23 |
| `IMPORT_BY` | nvarchar(100) | 0 | 3 | IMPORT_DATA (82%) / BOT (18%) / MANUAL (0%) |
| `STATUS_ID` | int | 0 | 3 | 9 (97%) / 10 (3%) / 33 (0%) |
| `UPDATE_DATE` | datetime | 0 | 77 | 2026-04-04 12:48:46 → 2026-08-20 08:45:22 |
| `UPDATE_BY` | nvarchar(100) | 0 | 2 | SP_AUTO_BILL_BANK_IMPORT (100%) / MANUAL เข้าไปแล้ว (0%) |

### `dbo.EV7_SCB_INTRADAY_PAYMENT`

แถว ~26,548 · PK `id` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id` 🔑 | bigint | 0 | 20,000 | 421 → 20420 |
| `event_time` | nvarchar(40) | 0 | 19,666 | len ~19 |
| `customer_ref1` | nvarchar(255) | 0 | 1,902 | digits_only 100% · len ~7 |
| `customer_name` 🔒 | nvarchar(500) | 0 | 2,435 | thai 82% · len ~18 |
| `customer_ref2` | nvarchar(255) | 0 | 2 | TAXI (100%) / AION (0%) |
| `customer_ref3` | nvarchar(255) | 0 | 1 |  (100%) |
| `amount` | nvarchar(100) | 0 | 144 | len ~6 |
| `account_number` | nvarchar(100) | 0 | 1 | 1653013204 (100%) |
| `status` | nvarchar(100) | 0 | 1 | S (100%) |
| `biller_id` | nvarchar(255) | – | – | (ไม่ได้ profile) |
| `channel` | nvarchar(255) | 0 | 2 | CBBP (85%) / ENET (15%) |
| `service_bank` | nvarchar(255) | 0 | 12 | KBANK (62%) / SCB (15%) / KTB (9%) / BBL (4%) / BAY (4%) / GSB (2%) / TTB (2%) /  (0%) |
| `branch` | nvarchar(255) | 0 | 188 | digits_only 100% · len ~4 |
| `code` | nvarchar(255) | 0 | 1 | NET (100%) |
| `cheque_type` | nvarchar(255) | 0 | 1 |  (100%) |
| `cheque_number` | nvarchar(255) | 0 | 1 | 00000000 (100%) |
| `first_download_id` | bigint | 0 | 661 | 1 → 665 |
| `first_seen_at` | nvarchar(40) | 0 | 10,103 | len ~32 |
| `raw_json` | nvarchar | 0 | 20,000 | thai 82% · len ~100 |
| `IMPORT_DATETIME` | nvarchar(40) | 0 | 9,989 | len ~23 |
| `IMPORT_BY` | nvarchar(100) | 0 | 1 | BOT (100%) |
| `SOURCE_PAYMENT_ID` | bigint | 0 | 20,000 | 1 → 20000 |
| `notify_at` | datetime | 0 | 34 | 2026-11-10 15:32:56 → 2026-11-12 19:07:47 |

### `dbo.EV7_COLLECTION_HIST`

แถว ~349,511 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `DATA_AS_OF` | nvarchar(20) | 0 | 82 | len ~10 |
| `CONTRACT_ID` | int | 0 | 2,417 | 2 → 2463 |
| `STATUS_ID` | int | 0 | 2 | 14 (89%) / 15 (11%) |
| `CONTRACT_TYPE` | nvarchar(10) | 0 | 1 | EV7 (100%) |
| `CUSTOMER_NAME` 🔒 | nvarchar(300) | 0 | 2,416 | thai 100% · len ~19 |
| `CONTRACT_NO` | nvarchar(50) | 0 | 2,417 | digits_only 100% · len ~7 |
| `LICEND_PLATE` 🔒 | nvarchar(15) | 0 | 2,372 | thai 100% · len ~7 |
| `PHONE` 🔒 | nvarchar(15) | 8 | 671 | mobile 21% · digits_only 21% · len ~2 |
| `CurrentPay_AMT` | decimal | 0 | 12 | 888.0 (43%) / 777.0 (40%) / 877.0 (7%) / 666.0 (5%) / 799.0 (5%) / 1013.0 (0%) / 850.0 (0%) / 902.0 (0%) |
| `Install_Target_AMT` | decimal | 0 | 2,013 | 0.0 → 349088.0 |
| `Install_Paid_AMT` | decimal | 0 | 1,853 | 0.0 → 348211.0 |
| `Install_OSTD_AMT` | decimal | 0 | 1,076 | -216672.0 → 10878.0 |
| `Other_Target_AMT` | decimal | 0 | 1 | 0.0 (100%) |
| `Other_Paid_AMT` | decimal | 0 | 1 | 0.0 (100%) |
| `Other_OSTD_AMT` | decimal | 0 | 1 | 0.0 (100%) |
| `OD_Count` | decimal | 0 | 252 | -271.0 → 0.0 |
| `Suspense_AMT` | decimal | 0 | 425 | 0.0 → 55251.0 |
| `Last_Action_By` | nvarchar(100) | 29 | 11 | Jannisa.Yu (24%) / siliruk.p (19%) / Artittaya.C (14%) / Yanika.T (13%) / Sirirat.W (9%) / Tapanee (6%) / Hat… |
| `Last_Action_date` | datetime | 29 | 6,556 | 2026-04-08 10:24:06 → 2026-09-28 18:00:40 |
| `Last_Action_Status` | nvarchar(150) | 29 | 10 | ติดตามปกติ (60%) / EV7 ได้รับรถคืนแล้ว (26%) / สุ่มเสี่ยง NPL - TP (5%) / EV7 ต่อไฟแล้ว (5%) / EV7 ตัดไฟแล้ว … |

### `dbo.EV7_HISTORY_COLLECTION`

แถว ~118,188 · PK `SEQ_ID` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `SEQ_ID` 🔑 | int | 0 | 20,000 | 7 → 59306 |
| `CONTRACT_ID` | int | 0 | 1,287 | 2 → 2224 |
| `COLLECT_STATUS_ID` | int | 0 | 11 | 17.0 (33%) / 19.0 (23%) / 20.0 (19%) / 21.0 (16%) / 28.0 (7%) / 26.0 (1%) / 22.0 (1%) / 30.0 (0%) |
| `COLLECT_STATUS_NAME` 🔒 | nvarchar(50) | 0 | 11 | thai 100% · len ~21 |
| `DESCRIPTION` | nvarchar | 16 | 1,543 | thai 100% · len ~12 |
| `CREATE_DATE` | datetime | 0 | 19,913 | 2026-04-07 15:45:43 → 2026-08-17 14:08:55 |
| `CREATE_BY` | nvarchar(100) | 0 | 9 | siliruk.p (20%) / Jannisa.Yu (20%) / Yanika.T (17%) / Artittaya.C (17%) / Hathairat.p (13%) / Tapanee (7%) / … |

### `dbo.EV7_SMARTTAXI_TRACKING`

แถว ~42,486,106 · PK `ID` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ID` 🔑 | int | 0 | 20,000 | 13283 → 30007043 |
| `SMARTTAXI_ID_CAR` | nvarchar(10) | 0 | 2,697 | digits_only 100% · len ~6 |
| `SMARTTAXI_BODYCAR_NUMBER` | nvarchar(20) | 0 | 4,224 | len ~17 |
| `SMARTTAXI_REGISTER_ID` | nvarchar(10) | 0 | 4,224 | thai 97% · len ~7 |
| `SMARTTAXI_HEADER_CENTER` | nvarchar(10) | 0 | 3 | 0a (60%) / yF (38%) / ux (2%) |
| `SMARTTAXI_DATE` | date | 0 | 156 | len ~10 |
| `SMARTTAXI_TIME` | time | 0 | 1,876 | len ~8 |
| `SMARTTAXI_CM_METER` | char(1) | 1 | 2 | E (92%) / F (8%) |
| `SMARTTAXI_CM_ENGINE` | char(1) | 1 | 3 | 1 (57%) / 0 (36%) / 2 (7%) |
| `SMARTTAXI_CM_BATTERY` | char(1) | 1 | 2 | 1 (90%) / 0 (10%) |
| `SMARTTAXI_SIGNAL_GPS` | char(1) | 1 | 3 | A (98%) / V (2%) /  (0%) |
| `SMARTTAXI_LA_GOOGLE` 🔒 | nvarchar(10) | 1 | 5,371 | len ~7 |
| `SMARTTAXI_LONG_GOOGLE` 🔒 | nvarchar(10) | 1 | 5,404 | len ~8 |
| `SMARTTAXI_FAST` | nvarchar(10) | 1 | 121 | digits_only 99% · len ~1 |
| `SMARTTAXI_DIRECTION` | decimal | 0 | 11,488 | 0.0 → 359.99 |
| `CREATED_BY` | nvarchar(50) | 0 | 1 | api.service (100%) |
| `CREATED_AT` | datetime | 0 | 1,048 | 2026-09-30 11:50:05 → 2026-10-26 12:15:03 |
| `UPDATED_BY` | nvarchar(50) | 100 | 0 |  |
| `UPDATED_AT` | datetime | 100 | 0 |  |

### `dbo.EV7_SMARTTAXI_HISTORY_STATUS_CHARGE`

แถว ~2,514 · PK `ID` · ตัวอย่าง 2,514 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ID` 🔑 | int | 0 | 2,514 | 3020 → 5998 |
| `API_STATUS` | nvarchar(10) | 2 | 2 | ok (52%) / error (48%) |
| `SMARTTAXI_ID_CAR` | nvarchar(10) | 50 | 364 | digits_only 100% · len ~6 |
| `SMARTTAXI_JOB_ID` | uniqueidentifier | 50 | 1,269 | len ~36 |
| `SMARTTAXI_TYPE` | nvarchar(15) | 0 | 2 | CUT_CHARGE (88%) / RESTORE_CHARGE (12%) |
| `SMARTTAXI_STATUS` | nvarchar(10) | 50 | 1 | p (100%) |
| `SMARTTAXI_STATUS_UPDATE` | nvarchar(10) | 50 | 2 | s (90%) / t (10%) |
| `SMARTTAXI_QUEUED_AT` | datetime | 50 | 246 | 2026-11-11 03:33:01 → 2026-11-18 04:27:01 |
| `SMARTTAXI_REGISTER_ID` | nvarchar(10) | 0 | 473 | thai 100% · len ~7 |
| `SMARTTAXI_BODYCAR_NUMBER` | nvarchar(20) | 0 | 473 | len ~17 |
| `CREATED_BY` | nvarchar(50) | 0 | 2 | api.service (88%) / SP_DAILY_RESTORE_CHARGE (12%) |
| `CREATED_AT` | datetime | 0 | 25 | 2026-11-11 10:27:01 → 2026-11-18 09:03:01 |
| `UPDATED_BY` | nvarchar(50) | 2 | 1 | api.service (100%) |
| `UPDATED_AT` | datetime | 2 | 724 | 2026-11-11 10:27:16 → 2026-11-18 11:27:31 |
| `RETRY` | int | 0 | 11 | 0 (50%) / 2 (19%) / 4 (14%) / 3 (9%) / 6 (4%) / 5 (2%) / 8 (1%) / 7 (1%) |
| `RESEND` | bit | 50 | 2 | False (90%) / True (10%) |
| `SMARTTAXI_ERROR_MESSAGE` 🔒 | nvarchar(200) | 52 | 24 | thai 100% · len ~57 |
| `CONTRACT_NO` | nvarchar(10) | 0 | 465 | digits_only 100% · len ~7 |

### `dbo.EV7_NOTIFY`

แถว ~15,410 · PK `id` · ตัวอย่าง 15,390 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id` 🔑 | int | 0 | 15,390 | 5 → 15438 |
| `jobId` | int | 0 | 12,552 | 0 → 12692 |
| `contractNo` | nvarchar(20) | 0 | 2,314 | digits_only 99% · len ~7 |
| `status` | char(10) | 0 | 3 | 200 (58%) / SUCCESS (24%) / 500 (18%) |
| `notify_type` | nvarchar(50) | 22 | 3 | PAYMENT (76%) / OD3 (14%) / CUT_CHARGE (10%) |
| `errorMessage` 🔒 | nvarchar(500) | 82 | 607 | len ~58 |
| `retryCount` | int | 76 | 1 | 0.0 (100%) |
| `requestedAt` | datetime | 76 | 3,672 | 2026-10-08 16:15:52 → 2026-11-17 13:10:32 |
| `processedAt` | datetime | 76 | 3,672 | 2026-10-08 16:15:53 → 2026-11-17 13:10:33 |
| `created_at` | datetime | 0 | 14,206 | 2026-10-08 16:15:50 → 2026-11-18 11:24:58 |
| `updated_at` | datetime | 76 | 2,086 | 2026-10-08 16:20:01 → 2026-11-17 13:12:44 |
| `updated_by` | nvarchar(50) | 76 | 1 | api.service (100%) |
| `created_by` | nvarchar(50) | 20 | 1 | api.service (100%) |

### `dbo.EV7_SUSPENSE`

แถว ~1,403 · PK `SUSPENSE_ID` · ตัวอย่าง 1,403 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `SUSPENSE_ID` 🔑 | int | 0 | 1,403 | 1 → 1405 |
| `CONTRACT_ID` | int | 1 | 1,391 | 2.0 → 2674.0 |
| `SUSPENSE_AMT` | decimal | 0 | 242 | 0.0 → 10878.0 |
| `STATUS_ID` | int | 0 | 1 | 1 (100%) |
| `CREATE_DATE` | datetime | 0 | 1,403 | 2026-04-04 12:49:18 → 2026-11-18 08:43:58 |
| `CREATE_BY` | nvarchar(100) | 0 | 15 | SYSTEM : SP_PAID_AND_SUSPENSE (78%) / SP : SP_WAIVE_INSTALL (12%) / pheeranat.c (5%) / siliruk.p (1%) / Tapan… |
| `UPDATE_DATE` | datetime | 0 | 1,401 | 2026-04-05 00:22:32 → 2026-11-18 11:05:14 |
| `UPDATE_BY` | nvarchar(100) | 0 | 16 | pheeranat.c (62%) / SYSTEM : SP_PAID_AND_SUSPENSE (13%) / Jannisa.Yu (5%) / siliruk.p (3%) / SYSTEM : SP_AUTO… |

### `dbo.EV7_INSURANCE_OPERATION`

แถว ~204 · PK `id_insurance` · ตัวอย่าง 204 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_insurance` 🔑 | bigint | 0 | 204 | 1 → 269 |
| `contract_no` | nvarchar(300) | 0 | 204 | digits_only 100% · len ~7 |
| `insurance_contract_no` | nvarchar(300) | 0 | 204 | len ~15 |
| `start_date` | datetime2 | 0 | 83 | 2026-06-07 16:30:00 → 2027-01-09 00:00:00 |
| `end_date` | datetime2 | 0 | 70 | 2027-06-07 16:30:00 → 2028-01-09 16:30:00 |
| `name_insurance` 🔒 | nvarchar(300) | 0 | 3 | thai 100% · len ~23 |
| `detail` 🔒 | nvarchar(300) | 0 | 1 | thai 100% · len ~21 |
| `price` | bigint | 0 | 1 | 32200 (100%) |
| `price_per_day` | bigint | 0 | 1 | 100 (100%) |
| `status` | nvarchar(300) | 0 | 1 | success (100%) |
| `createdAt` | datetime2 | 0 | 204 | 2026-11-02 09:20:01 → 2026-11-13 03:34:01 |
| `updatedAt` | datetime2 | 0 | 204 | 2026-11-17 09:33:04 → 2026-11-17 09:33:43 |
| `update_cust_at` | datetime | 0 | 3 | 2026-11-17 15:45:46 → 2026-11-17 15:58:09 |
| `cancel_at` | datetime | 95 | 1 | 2026-11-17 15:58:09 → 2026-11-17 15:58:09 |
| `current_status` | nvarchar(50) | 0 | 2 | Complete (95%) / Cancel (5%) |

### `dbo.EV7_CONTRACT_RTO`

แถว ~1,983 · PK `ID` · ตัวอย่าง 1,983 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ID` 🔑 | int | 0 | 1,983 | 1 → 1983 |
| `CONTRACT_NO` | nvarchar(12) | 0 | 1,983 | digits_only 100% · len ~7 |
| `MESSAGES` 🔒 | nvarchar(1024) | 0 | 1,983 | thai 100% · len ~629 |
| `jobId` | int | 0 | 1,481 | 0 → 1608 |
| `UPDATED_AT` | datetime | 0 | 1,946 | 2026-10-08 17:06:05 → 2026-10-12 14:08:04 |
| `UPDATED_BY` | varchar(50) | 0 | 1 | api.service (100%) |
| `CREATED_AT` | datetime | 100 | 2 | 2026-10-12 10:34:15 → 2026-10-12 14:04:48 |
| `CREATED_BY` | varchar(50) | 100 | 1 | Rati.U (100%) |

## ตารางทั้งหมด (เรียงตามจำนวนแถว)

ตารางที่ไม่ได้ profile ดูคอลัมน์ได้ที่ `_data/columns.csv` · index ที่ `_data/indexes.csv` · ชื่อขึ้นต้น backup / tmp / test / log มักเป็นของชั่วคราว

| ตาราง | ชนิด | แถว | คอลัมน์ | PK |
|---|---|--:|--:|---|
| `dbo.EV7_SMARTTAXI_TRACKING` | TABLE | 42,486,106 | 19 | ID |
| `dbo.EV7_CUSTOMER_CARD` | TABLE | 2,595,868 | 16 | CUST_ID |
| `dbo.EV7TobePaid` | TABLE | 1,619,786 | 7 |  |
| `dbo.EV7_HISTORY_PAID` | TABLE | 542,500 | 11 | PAID_ID |
| `dbo.EV7_BANK_IMPORT` | TABLE | 521,493 | 15 | SEQ_ID |
| `dbo.EV7_COLLECTION_HIST` | TABLE | 349,511 | 20 |  |
| `dbo.EV7_HISTORY_COLLECTION` | TABLE | 118,188 | 7 | SEQ_ID |
| `dbo.BACKUP_EV7_CUSTOMER_CARD` | TABLE | 43,131 | 15 |  |
| `dbo.EV7_SCB_INTRADAY_PAYMENT` | TABLE | 26,548 | 23 | id |
| `dbo.EV7_HISTORY_SUSPENSE` | TABLE | 18,578 | 16 | SEQ_ID |
| `dbo.EV7_NOTIFY` | TABLE | 15,410 | 13 | id |
| `dbo.EV7_HISTORY_WAIVE` | TABLE | 6,874 | 10 | WAIVE_ID |
| `dbo.EV7_BANK_IMPORT_SCB` | TABLE | 5,189 | 15 | SEQ_ID |
| `dbo.EV7_DOCUMENT_OPERATION` | TABLE | 2,943 | 5 | id_taxi_doc |
| `dbo.EV7_CUSTOMER_OPERATION` | TABLE | 2,847 | 28 | id_taxi |
| `dbo.BACKUP_EV7_HISTORY_SUSPENSE` | TABLE | 2,693 | 16 |  |
| `dbo.EV7_ContractInformation` | TABLE | 2,661 | 17 | CONTRACT_ID |
| `dbo.EV7_KBANK_BILLPAYMENT` | TABLE | 2,643 | 24 | id |
| `dbo.EV7_SMARTTAXI_HISTORY_STATUS_CHARGE` | TABLE | 2,514 | 18 | ID |
| `dbo.EV7_mflow_Payments` | TABLE | 2,016 | 11 | id |
| `dbo.EV7_CONTRACT_RTO` | TABLE | 1,983 | 8 | ID |
| `dbo.EV7_KBANK_BILLER_TRANSACTION` | TABLE | 1,878 | 10 | ID |
| `dbo.TEMP_TERMINATE_CONTRACT` | TABLE | 1,792 | 12 | SEQ_ID |
| `dbo.EV7_SUSPENSE` | TABLE | 1,403 | 8 | SUSPENSE_ID |
| `dbo.EV7_HISTORY_MOVE_BANK_UNKNOWN` | TABLE | 541 | 11 | SEQ_ID |
| `dbo.LOG_EDIT_EV7_CUSTOMER_OPERATION` | TABLE | 532 | 10 | AuditID |
| `dbo.Temp_Insure_Update_Install` | TABLE | 332 | 7 | CONTRACT_NO |
| `dbo.EV7_Document_File` | TABLE | 313 | 7 | File_ID |
| `dbo.BACKUP_EV7_HISTORY_WAIVE` | TABLE | 267 | 11 |  |
| `dbo.EV7_INSURANCE_OPERATION` | TABLE | 204 | 15 | id_insurance |
| `dbo.EV7_HISTORY_EXPENSE` | TABLE | 201 | 14 | SEQ_ID |
| `dbo.BACKUP_EV7_HISTORY_PAID` | TABLE | 133 | 11 |  |
| `dbo.TEST_SMART_TAXI` | TABLE | 63 | 4 | SEQ |
| `dbo.EV7_CONTRACT_STR` | TABLE | 38 | 8 | ID |
| `dbo.MAS_STATUS` | TABLE | 34 | 9 | STATUS_ID |
| `dbo.MAS_BANK_GROUP` | TABLE | 19 | 6 | Bank_Group_Code |
| `dbo.BACKUP_EV7_SUSPENSE` | TABLE | 16 | 9 |  |
| `dbo.MAS_BANK_REF` | TABLE | 6 | 8 | BANK_REF |
| `dbo.MAS_SearchType` | TABLE | 4 | 4 | ID |
| `dbo.MAS_USE_SUSPENSE` | TABLE | 3 | 3 | USE_SUSPENSE_ID |
| `dbo.EV7_TAX_INVOICE` | TABLE | 1 | 12 | TAX_INV_PREFIX, TAX_INV_RUNNING |
| `dbo.EV7_BANK_IMPORT_SCB_HISTORICAL_KEY` | TABLE | 0 | 5 | REPORT_DATE, ACCOUNT_NUMBER, CSV_NO |
| `dbo.EV7_ContractOtherExpense` | TABLE | 0 | 9 | Seq_ID |
| `dbo.EV7_CREDIT_NOTE` | TABLE | 0 | 10 | CN_ID |
| `dbo.EV7_PAYMENT_EXPENSE` | TABLE | 0 | 14 | SEQ_ID |
| `dbo.EV7_KBANK_ODD_REGISTERINIT` | TABLE | 0 | 25 | REGIS_ID |
| `dbo.EV7_RECEIPT` | TABLE | 0 | 12 | RECEIPT_ID |
| `dbo.EV7_PERSON` | TABLE | 0 | 11 | PERSON_ID |
| `dbo.LOG_EV7_PERSON` | TABLE | 0 | 11 | LOG_ID |
| `dbo.LOG_EV7_PAYMENT_EXPENSE` | TABLE | 0 | 14 | LOG_ID |
| `dbo.EV7_CONTRACT_INFORMATION` | VIEW | – | 4 |  |
| `dbo.EV7_CONTRACT_OST_BALANCE` | VIEW | – | 25 |  |
| `dbo.EV7_PAYMENT_TRANSACTION` | VIEW | – | 3 |  |
| `dbo.EV7_ViewListCustomerCard` | VIEW | – | 13 |  |
| `dbo.EV7_ViewListCustomerInformation` | VIEW | – | 9 |  |
| `dbo.EV7_ViewListHistoryPaid` | VIEW | – | 9 |  |
| `dbo.EV7_ViewListHistorySuspense` | VIEW | – | 15 |  |
| `dbo.EV7_ViewListPaymentExpense` | VIEW | – | 14 |  |
| `dbo.EV7_ViewListSuspenseBillPayment` | VIEW | – | 8 |  |
| `dbo.LOG_EV7_ViewListPaymentExpense` | VIEW | – | 15 |  |
| `dbo.POitemlist` | VIEW | – | 12 |  |

[[DB Catalog]] · [[EV7 Taxi DB - Query Guide]] · [[EV7 Taxi DB - Lookups]]
