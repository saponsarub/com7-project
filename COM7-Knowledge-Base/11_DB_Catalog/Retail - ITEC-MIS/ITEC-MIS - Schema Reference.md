# ITEC-MIS - Schema Reference

> **สร้างอัตโนมัติ** จาก `_data/` ในโฟลเดอร์นี้ · snapshot 2026-11-18 · profile 2026-11-18
> สร้างใหม่: `python scripts/dbdoc/catalog.py --db itec_mis` → `profile.py --db itec_mis` → `render_md.py` · **วิธี query / join / ข้อควรระวัง → [[ITEC-MIS - Query Guide]]**

| | |
|---|---|
| ฐาน | ITEC-MIS (เครื่อง 250 · view) |
| Engine | mssql · Microsoft SQL Server 2025 (RTM) - 17.0.1000.7 (X64)  |
| เข้าถึง | `scripts/db.py` profile `itec_mis` |
| ขนาด | 1 ตาราง · 25 view · 372 คอลัมน์ · 0 FK · แถวรวม ~1,519,770 |
| Profile | 19 ตารางสำคัญ (ตัวอย่างแถวล่าสุด ≤ 20,000) · lookup 0 ตาราง → [[ITEC-MIS - Lookups]] |

**อ่านตารางคอลัมน์**: `null%` = % แถวในตัวอย่างที่ว่าง (NULL / '') · `distinct` = ค่าไม่ซ้ำในตัวอย่าง · ค่า = ค่าที่พบบ่อย (รหัส/สถานะ) หรือช่วง min → max หรือรูปแบบ (mobile / id13 / email / thai / masked = % ของค่าที่ไม่ว่าง) · 🔒 = ข้อมูลส่วนบุคคล (ไม่เก็บค่า)

## ตารางสำคัญ

### `rpt.booking_list`

แถว ~1,519,770 · PK `booking_id, booking_branch, product` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `booking_id` 🔑 | int | 0 | 1,735 | 2 → 38658 |
| `booking_branch` 🔑 | int | 0 | 1,159 | 9 → 3135 |
| `CusCode` 🔒 | varchar(20) | 0 | 87 | len ~7 |
| `booking_datetime` | datetime | 0 | 16,521 | 2023-01-01 11:15:18 → 2026-10-26 21:26:06 |
| `category_name` 🔒 | varchar(50) | 0 | 91 | len ~11 |
| `Model` | varchar(100) | 29 | 2,381 | len ~19 |
| `product` 🔑 | varchar(40) | 0 | 4,938 | id13 27% · digits_only 68% · len ~12 |
| `product_name` 🔒 | varchar(200) | 0 | 4,885 | len ~45 |
| `booking_qty` | int | 0 | 28 | 0 → 15990 |
| `booking_amount` | money | 0 | 2,321 | 1.0 → 1820200.0 |
| `PayInfo` | varchar(200) | 18 | 2,730 | len ~44 |
| `srp` | money | 1 | 834 | 0.0 → 1000000.0 |
| `finish` | int | 0 | 2 | 1 (99%) / 0 (1%) |
| `finish_datetime` | datetime | 1 | 16,295 | 2023-01-01 11:39:05 → 2026-10-26 21:39:48 |
| `FinishSalesId` | int | 0 | 15,458 | 0 → 3219764 |
| `FinishSalesBranch` | int | 0 | 1,138 | 0 → 3147 |
| `order_no` | varchar(50) | 73 | 4,346 | len ~16 |
| `lot_date` | datetime | 83 | 42 | 2023-09-22 00:00:00 → 2026-11-30 00:00:00 |
| `MemberCode` | varchar(20) | 9 | 11,773 | mobile 17% · digits_only 6% · len ~11 |

### `ci.clean_branch`

แถว ~– · PK `–` · ตัวอย่าง 3,323 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `OpenedDate` | datetime2 | 17 | 2,685 | 2006-08-01 16:36:03 → 2026-11-13 15:53:24 |
| `ClosedDate` | datetime2 | 62 | 1,253 | 2011-02-28 14:41:05 → 2026-11-01 09:19:53 |
| `Branch_ID` | int | 0 | 3,323 | 1 → 3323 |
| `BranchType` | varchar(50) | 5 | 53 | len ~7 |
| `BranchName` | varchar(300) | 0 | 3,263 | thai 46% · len ~22 |
| `CleanBranchName` | nvarchar(4000) | 0 | 3,241 | len ~21 |
| `Address` 🔒 | varchar(400) | 2 | 2,914 | thai 100% · len ~95 |
| `Province_EN` | varchar(50) | 5 | 120 | thai 6% · len ~9 |
| `SALE_CHANNEL` | varchar(8) | 0 | 2 | Physical (99%) / Online (1%) |
| `SHOP_BRAND` | varchar(50) | 0 | 49 | len ~7 |
| `SHOP_TYPE` | varchar(18) | 0 | 4 | In Mall (54%) / Other & Stan Alone (43%) / NA (2%) / In University (1%) |
| `SHOP_TYPE_BRAND` | varchar(18) | 0 | 20 | Other & Stan Alone (43%) / Lotus (19%) / Big C (10%) / Central (9%) / Robinson (6%) / Others (4%) / NA (2%) /… |
| `CLEAN_PROVINCE` | varchar(24) | 0 | 79 | len ~10 |
| `BRANCH_STATUS` | varchar(8) | 0 | 2 | InActive (98%) / Active (2%) |
| `Region_EN` | varchar(9) | 2 | 4 | Central (54%) / Northeast (19%) / South (14%) / North (13%) |
| `Province_TH` | nvarchar(15) | 2 | 77 | thai 100% · len ~9 |
| `Region_TH` | nvarchar(21) | 2 | 4 | ภาคกลาง (54%) / ภาคตะวันออกเฉียงเหนือ (19%) / ภาคใต้ (14%) / ภาคเหนือ (13%) |

### `ci.clean_category_ITEC`

แถว ~– · PK `–` · ตัวอย่าง 1,966 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ITEC_CategoryName_RAW` | nvarchar(32) | 0 | 150 | len ~12 |
| `ITEC_SubCategoryName_RAW` | nvarchar(46) | 0 | 1,707 | len ~14 |
| `CLEAN_CATEGORY` | nvarchar(32) | 0 | 139 | len ~10 |
| `CLEAN_SUB_CATEGORY` | nvarchar(51) | 0 | 1,606 | len ~15 |

### `ci.clean_item_category_itec`

แถว ~– · PK `–` · ตัวอย่าง 20,000 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ItemId` | varchar(40) | 0 | 20,000 | id13 27% · digits_only 77% · len ~12 |
| `ItemName` | varchar(200) | 0 | 19,284 | thai 9% · len ~47 |
| `CategoryName` | varchar(50) | 0 | 120 | len ~12 |
| `SubCategoryName` | varchar(100) | 2 | 817 | len ~15 |
| `Model/Series` | varchar(100) | 46 | 5,335 | len ~14 |
| `Brand` | varchar(50) | 3 | 504 | len ~6 |
| `IS_Promotion` | int | 0 | 2 | 0 (96%) / 1 (4%) |
| `IS_Demo_Product` | int | 0 | 2 | 0 (90%) / 1 (10%) |
| `IS_Gaming` | int | 0 | 2 | 0 (93%) / 1 (7%) |
| `IS_Smartphone` 🔒 | int | 0 | 2 |  |
| `IS_Mobile` 🔒 | int | 0 | 2 |  |
| `IS_iPhone` 🔒 | int | 0 | 2 |  |
| `IS_Galaxy` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `IS_iPad` | int | 0 | 2 | 0 (92%) / 1 (8%) |
| `IS_Tablet` | int | 0 | 2 | 0 (98%) / 1 (2%) |
| `IS_Watch` | int | 0 | 2 | 0 (88%) / 1 (12%) |
| `IS_Applewatch` | int | 0 | 2 | 0 (96%) / 1 (4%) |
| `IS_AirPod` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `IS_HeadSet` | int | 0 | 2 | 0 (99%) / 1 (1%) |
| `IS_HeadPhone` 🔒 | int | 0 | 2 |  |
| `IS_EarPhone` 🔒 | int | 0 | 2 |  |
| `IS_Earcap` | int | 0 | 1 | 0 (100%) |
| `IS_Mouse` | int | 0 | 2 | 0 (96%) / 1 (4%) |
| `IS_Keyboard` | int | 0 | 2 | 0 (96%) / 1 (4%) |
| `IS_Software` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `IS_AppleCare` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `IS_Insurance` | int | 0 | 1 | 0 (100%) |
| `IS_Care` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `IS_Playstation` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `IS_NintendoSwitch` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `IS_Nintendo_SwitchG` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `IS_PC` | int | 0 | 2 | 0 (98%) / 1 (2%) |
| `IS_iMac` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `IS_Desktop` | int | 0 | 2 | 0 (97%) / 1 (3%) |
| `IS_Computer` | int | 0 | 2 | 0 (98%) / 1 (2%) |
| `IS_Notebook` 🔒 | int | 0 | 2 | 0 → 1 |
| `IS_Macbook` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `IS_GraphicCard` | int | 0 | 2 | 0 (99%) / 1 (1%) |
| `IS_PowerSupply` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `IS_Mainboard` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `IS_RAM` | int | 0 | 2 | 0 (98%) / 1 (2%) |
| `IS_CPU` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `IS_Cooling` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `IS_Harddisk` | int | 0 | 2 | 0 (99%) / 1 (1%) |
| `IS_Camera` | int | 0 | 2 | 0 (96%) / 1 (4%) |
| `IS_Adapter` | int | 0 | 2 | 0 (99%) / 1 (1%) |
| `IS_Charger` | int | 0 | 2 | 0 (99%) / 1 (1%) |
| `IS_PowerBank` | int | 0 | 2 | 0 (99%) / 1 (1%) |
| `IS_Case` | int | 0 | 2 | 0 (84%) / 1 (16%) |
| `IS_Casing` | int | 0 | 2 | 0 (93%) / 1 (7%) |
| `IS_Protect` | int | 0 | 2 | 0 (95%) / 1 (5%) |
| `IS_Bumper` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `IS_film` | int | 0 | 2 | 0 (98%) / 1 (2%) |
| `IS_Monitor` | int | 0 | 2 | 0 (99%) / 1 (1%) |
| `IS_Printer` | int | 0 | 2 | 0 (99%) / 1 (1%) |
| `IS_Toner` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `IS_Cartridge` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `IS_Cable` | int | 0 | 2 | 0 (98%) / 1 (2%) |
| `IS_USB` | int | 0 | 2 | 0 (97%) / 1 (3%) |
| `IS_Speaker` | int | 0 | 2 | 0 (96%) / 1 (4%) |
| `IS_Gadget` | int | 0 | 2 | 0 (98%) / 1 (2%) |
| `IS_Accessory` | int | 0 | 2 | 0 (95%) / 1 (5%) |
| `IS_Sim` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `IS_Flashdrive` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `IS_SD` | int | 0 | 2 | 0 (99%) / 1 (1%) |
| `IS_Card` | int | 0 | 2 | 0 (98%) / 1 (2%) |
| `IS_Microphone` 🔒 | int | 0 | 2 |  |
| `IS_Buletooth` | int | 0 | 2 | 0 (97%) / 1 (3%) |
| `IS_Battery` | int | 0 | 2 | 0 (99%) / 1 (1%) |
| `IS_Pin` | int | – | – | (ไม่ได้ profile) |
| `IS_Strap` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `IS_Stand` | int | 0 | 2 | 0 (99%) / 1 (1%) |
| `IS_Dock` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `Sale_Type` | varchar(14) | 0 | 2 | Normal Sale (96%) / Promotion Sale (4%) |
| `Product_Dimension` | varchar(14) | 0 | 2 | Normal Product (90%) / Demo Product (10%) |
| `Product_Purpose` | varchar(8) | 0 | 2 | Ordinary (93%) / Gaming (7%) |
| `Main_Product_Dimension` | varchar(25) | 0 | 14 | Accessory and Others (25%) / Smart Phone (21%) / Smart Watch (12%) / Notebook (9%) / Tablet (8%) / HeadSet&Ea… |
| `Sub_Product_Dimension` | varchar(34) | 0 | 40 | len ~17 |

### `ci.creditcard_trn_bank`

แถว ~– · PK `–` · ตัวอย่าง 20,000 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `BANK_SETTLEMENT_DATE` | date | 0 | 58 | len ~10 |
| `BANK_TERMINAL_ID` | varchar(30) | 0 | 3,074 | digits_only 93% · len ~8 |
| `BANK_MERCHANT_ID` | varchar(30) | – | – | (ไม่ได้ profile) |
| `BANK_APPROVAL_CODE` | varchar(30) | 0 | 17,740 | digits_only 93% · len ~6 |
| `BANK_TRAN_DATE` | date | 0 | 61 | len ~10 |
| `BANK_TRAN_AMT` | float | 0 | 7,026 | 139.0 → 400000.0 |
| `BANK_RAW_PAYMENT_TYPE` | varchar(30) | 0 | 5 | CARDX-Installment (33%) / KBANK-Installment (23%) / UOB-Installment (21%) / BAY-GCS Installment (12%) / KTC-F… |
| `BANK_FIRST6` | varchar(30) | 0 | 58 | digits_only 100% · len ~6 |
| `BANK_LAST4` | varchar(30) | 0 | 8,571 | digits_only 100% · len ~4 |
| `BANK_STORE_ID` | varchar(30) | 0 | 912 | digits_only 100% · len ~5 |
| `BANK_CC_NO` | varchar(30) | 0 | 18,065 | masked 100% · len ~14 |
| `BANK_PAYMENT_TYPE` | varchar(30) | 0 | 1 | Credit Card (100%) |
| `BANK_INSTALLMENT_TYPE` | varchar(30) | 0 | 2 | Installment (90%) / Full Payment (10%) |
| `BANK_CREDIT_CARD_NO` 🔒 | varchar(64) | 0 | 18,068 | masked 100% · len ~14 |
| `BANK_CREDIT_CARD_NO2` 🔒 | varchar(95) | 0 | 18,068 | masked 100% · len ~18 |
| `BANK_BANK_NAME` 🔒 | varchar(30) | 0 | 5 | len ~4 |
| `BANK_UNIQUE_KEY` | varchar(154) | 0 | 20,000 | len ~38 |
| `BANK_JOIN_KEY` | varchar(123) | 0 | 20,000 | len ~31 |

### `ci.creditcard_trn_itec`

แถว ~– · PK `–` · ตัวอย่าง 20,000 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ITEC_SALEID` | int | 0 | 14,688 | 0 → 627863 |
| `ITEC_SALE_BRANCH` | int | 0 | 323 | 0 → 2567 |
| `ITEC_RAW_PAYMENT_TYPE` | varchar(30) | 0 | 2 | BBL (รูดเต็มจำนวน) (78%) / KTC (รูดผ่อนชำระ) (22%) |
| `ITEC_LAST4` | varchar(30) | 0 | 8,853 | digits_only 98% · len ~4 |
| `ITEC_APPROVAL_CODE` | varchar(30) | 0 | 18,709 | digits_only 79% · len ~6 |
| `ITEC_TRAN_AMT` | float | 0 | 4,671 | 9.0 → 531944.0 |
| `ITEC_TERMINAL_ID` | varchar(30) | 0 | 1,156 | digits_only 84% · len ~8 |
| `ITEC_TRN_DATE` | date | 0 | 672 | len ~10 |
| `ITEC_PAYMENT_TYPE` | varchar(30) | 0 | 1 | Credit Card (100%) |
| `ITEC_INSTALLMENT_TYPE` | varchar(30) | 0 | 2 | Full Payment (78%) / Installment (22%) |
| `ITEC_BANK_NAME` 🔒 | varchar(30) | 0 | 2 | len ~3 |
| `ITEC_DOCREF` | varchar(30) | 36 | 12,428 | len ~16 |
| `ITEC_TAX_INVOICE_NO` | varchar(30) | 36 | 12,428 | len ~16 |
| `ITEC_CUSTOMER_INVOICE_NAME` 🔒 | varchar(30) | 36 | 4,802 | thai 80% · len ~4 |
| `ITEC_SALE_OFFICER_ID` | int | 36 | 1,277 | 24.0 → 36594.0 |
| `ITEC_SALE_OFFICER_NAME` 🔒 | varchar(30) | 36 | 1,082 | thai 100% · len ~7 |
| `ITEC_SALE_OFFICER_STATUS` | varchar(30) | 36 | 2 | Normal (83%) / Cancel (17%) |
| `ITEC_MEMBER_CODE` | varchar(30) | 19 | 13,934 | mobile 13% · len ~13 |
| `ITEC_CRM_ID` | varchar(30) | 41 | 10,063 | len ~13 |
| `ITEC_CUSTOMER_NAME` 🔒 | varchar(30) | 19 | 4,907 | thai 76% · len ~4 |
| `ITEC_JOIN_KEY` | varchar(123) | 0 | 19,687 | len ~31 |

### `ci.itec_sale_train_ai`

แถว ~– · PK `–` · ตัวอย่าง 20,000 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `sale_date` | date | 0 | 307 | len ~10 |
| `branch_id` | nvarchar(30) | 0 | 1,263 | digits_only 100% · len ~3 |
| `product_id` | nvarchar(30) | 0 | 3,666 | id13 46% · digits_only 69% · len ~12 |
| `channel` | nvarchar(30) | 0 | 29 | len ~6 |
| `units` | int | 0 | 14 | 1 (99%) / 2 (1%) / 3 (0%) / 4 (0%) / 5 (0%) / 6 (0%) / 7 (0%) / 185 (0%) |
| `sale_amt` | float | 0 | 3,087 | -0.02 → 435600.0 |
| `cost_amt` | float | 4 | 2,432 | 0.0 → 435600.0 |
| `gp_amount` | float | 0 | 5,313 | -26845.06 → 74672.9 |
| `branch_name` 🔒 | nvarchar(30) | 0 | 1,261 | len ~22 |
| `region` | nvarchar(30) | 0 | 4 | Central (60%) / South (15%) / Northeast (14%) / North (11%) |
| `province` | nvarchar(30) | 0 | 77 | len ~10 |
| `item_name` 🔒 | nvarchar(30) | 0 | 2,352 | thai 27% · len ~28 |
| `brand` | nvarchar(30) | 0 | 189 | len ~6 |
| `category` | nvarchar(30) | 0 | 78 | len ~15 |
| `sub_category` | nvarchar(30) | 0 | 341 | thai 11% · len ~14 |

### `ci.npi_iphone`

แถว ~– · PK `–` · ตัวอย่าง 20,000 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `unique_key` | nvarchar(92) | 0 | 20,000 | len ~22 |
| `installment_type` | varchar(7) | 0 | 2 | Partial (76%) / Full (24%) |
| `clean_iPhone_model` 🔒 | varchar(9) | 0 | 5 | len ~9 |
| `clean_iPhone_submodel` 🔒 | varchar(8) | 0 | 7 | len ~6 |
| `device_memory` | varchar(5) | 0 | 5 | 256GB (66%) / 512GB (21%) / 128GB (7%) / 1TB (5%) / 2TB (0%) |
| `device_color` | varchar(21) | 0 | 16 | Silver (23%) / Black (13%) / Blue (12%) / Light Yellow (11%) / Burgundy (Mid Purple) (10%) / Orange (9%) / Wh… |
| `booking_id` | int | 0 | 6,524 | 1 → 30550 |
| `booking_branch` | int | 0 | 809 | 9 → 3168 |
| `CusCode` 🔒 | varchar(20) | 0 | 25 | len ~10 |
| `booking_datetime` | datetime | 0 | 19,914 | 2023-09-15 19:00:26 → 2026-10-26 19:43:47 |
| `category_name` 🔒 | varchar(50) | 0 | 1 | len ~6 |
| `Model` | varchar(100) | 0 | 20 | iPhone 17 Pro Max (22%) / iPhone 18 Pro Max (18%) / iPhone 16 Pro Max (13%) / iPhone 17 (13%) / IPHONE 15 PRO… |
| `product` | varchar(40) | 0 | 199 | digits_only 100% · len ~12 |
| `product_name` 🔒 | varchar(200) | 0 | 199 | len ~38 |
| `booking_qty` | int | 0 | 10 | 1 (100%) / 2 (0%) / 3 (0%) / 4 (0%) / 10 (0%) / 14 (0%) / 5 (0%) / 13 (0%) |
| `booking_amount` | money | 0 | 1,258 | 1.0 → 782400.0 |
| `PayInfo` | varchar(200) | 74 | 1,104 | len ~44 |
| `srp` | money | 0 | 66 | 19400.0 → 127900.0 |
| `finish` | int | 0 | 2 | 1 (97%) / 0 (3%) |
| `finish_datetime` | datetime | 2 | 19,450 | 2023-09-18 14:39:35 → 2026-10-26 20:05:04 |
| `FinishSalesId` | int | 0 | 18,598 | 0 → 3223492 |
| `FinishSalesBranch` | int | 0 | 793 | 0 → 3168 |
| `order_no` | varchar(50) | 25 | 14,966 | len ~17 |
| `lot_date` | datetime | 26 | 29 | 2023-09-22 00:00:00 → 2026-11-30 00:00:00 |
| `MemberCode` | varchar(20) | 26 | 13,417 | len ~14 |
| `clean_bookdate` | date | 0 | 981 | len ~10 |
| `clean_finishdate` | date | 2 | 998 | len ~10 |
| `clean_product_name1` | varchar(18) | 0 | 17 | iPhone-17-Pro Max (22%) / iPhone-18-Pro Max (18%) / iPhone-16-Pro Max (15%) / iPhone-17-Standard (13%) / iPho… |
| `clean_product_name2` | varchar(24) | 0 | 54 | len ~22 |
| `book_province` | varchar(50) | 0 | 76 | len ~9 |
| `book_shop_brand` | varchar(50) | 0 | 12 | Studio7 (71%) / BaNANA (21%) / Online (5%) / Franchise (3%) / KingKong (0%) / BKK (0%) / Bb+Bplay (0%) / Even… |
| `book_region_en` | varchar(9) | 0 | 4 | Central (58%) / South (15%) / Northeast (14%) / North (14%) |
| `book_cleanbranchname` | nvarchar(4000) | 0 | 809 | len ~24 |
| `full_book_branchname` | nvarchar(4000) | 0 | 809 | len ~28 |
| `finish_province` | varchar(50) | 2 | 76 | len ~9 |
| `finish_shop_brand` | varchar(50) | 2 | 10 | Studio7 (68%) / BaNANA (19%) / Audit (5%) / Online (4%) / Franchise (3%) / Event (0%) / KingKong (0%) / BKK (… |
| `finish_region_en` | varchar(9) | 2 | 4 | Central (59%) / South (14%) / Northeast (13%) / North (13%) |
| `finish_cleanbranchname` | nvarchar(4000) | 2 | 792 | len ~23 |
| `full_finish_branchname` | nvarchar(4000) | 2 | 792 | len ~27 |

### `ci.thailand_map`

แถว ~– · PK `–` · ตัวอย่าง 77 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `Province_EN` | varchar(24) | 0 | 77 | len ~10 |
| `Region_EN` | varchar(9) | 0 | 4 | Central (34%) / Northeast (26%) / North (22%) / South (18%) |
| `Province_TH` | nvarchar(15) | 0 | 77 | thai 100% · len ~8 |
| `Region_TH` | nvarchar(21) | 0 | 4 | ภาคกลาง (34%) / ภาคตะวันออกเฉียงเหนือ (26%) / ภาคเหนือ (22%) / ภาคใต้ (18%) |

### `rpt.dim_branch_itec`

แถว ~– · PK `–` · ตัวอย่าง 3,323 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `Branch` | int | 0 | 3,323 | 1 → 3323 |
| `BranchName` | varchar(300) | 0 | 3,263 | thai 46% · len ~22 |
| `BranchType` | varchar(50) | 5 | 53 | len ~7 |
| `Province` | varchar(50) | 5 | 120 | thai 6% · len ~9 |
| `Region` | varchar(50) | 5 | 7 | Central (38%) / North-East (19%) / South (14%) / East (12%) / North (11%) / West (5%) / BKK (1%) |
| `Latitude` 🔒 | decimal | 0 | 1,683 | 0.0 → 20.442845 |
| `Longitude` 🔒 | decimal | 0 | 1,686 | 0.0 → 990.963737 |
| `BuildingCompetitor` | varchar(4000) | 89 | 186 | len ~45 |
| `UpdateDatetime` | datetime2 | 0 | 3,314 | 2012-05-11 17:31:08 → 2026-10-26 16:56:37 |
| `Address` 🔒 | varchar(400) | 2 | 2,914 | thai 100% · len ~95 |
| `ClosedDate` | datetime2 | 62 | 1,253 | 2011-02-28 14:41:05 → 2026-11-01 09:19:53 |
| `OpenedDate` | datetime2 | 17 | 2,685 | 2006-08-01 16:36:03 → 2026-11-13 15:53:24 |
| `Status` | varchar(10) | 100 | 0 |  |

### `rpt.dim_item_itec`

แถว ~– · PK `–` · ตัวอย่าง 20,000 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ItemId` | varchar(40) | 0 | 20,000 | id13 27% · digits_only 77% · len ~12 |
| `ItemName` | varchar(200) | 0 | 19,284 | thai 9% · len ~47 |
| `CategoryName` | varchar(50) | 0 | 120 | len ~12 |
| `SubCategoryName` | varchar(100) | 2 | 817 | len ~15 |
| `Model/Series` | varchar(100) | 46 | 5,335 | len ~14 |
| `Brand` | varchar(50) | 3 | 504 | len ~6 |

### `rpt.dim_mem_itec`

แถว ~– · PK `–` · ตัวอย่าง 20,000 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `salesid` | int | 0 | 277 | 93 → 60326 |
| `salesbranch` | int | 0 | 1,324 | 56 → 3147 |
| `memcode` | varchar(100) | 0 | 17,206 | mobile 24% · digits_only 11% · len ~12 |
| `crmid` 🔒 | varchar(100) | 42 | 11,128 | len ~13 |
| `Name` 🔒 | varchar(100) | 0 | 4,816 | thai 91% · len ~4 |

### `rpt.dim_officer_itec`

แถว ~– · PK `–` · ตัวอย่าง 20,000 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `OfficerID` | int | 0 | 20,000 | 1 → 20000 |
| `OfficerName` | int | 0 | 9,506 | thai 99% · len ~8 |
| `BeginWorkDate` | datetime2 | 11 | 3,786 | 1961-01-15 12:00:00 → 5018-03-05 12:00:00 |
| `EndWorkDate` | datetime2 | 22 | 3,710 | 2007-05-22 12:00:00 → 2026-10-30 12:00:00 |
| `Status` | varchar(20) | 0 | 2 | Cancel (93%) / Normal (7%) |
| `CreatedDatetime` | datetime2 | 0 | 18,643 | 2002-06-16 15:24:13 → 2020-02-21 10:11:34 |
| `UpdatedDatetime` | datetime2 | 0 | 19,016 | 2007-06-05 05:58:48 → 2026-10-26 18:32:28 |

### `rpt.dim_sales_header_itec`

แถว ~– · PK `–` · ตัวอย่าง 20,000 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `SalesID` | int | 0 | 698 | 1 → 168901 |
| `SalesBranch` | int | 0 | 1,350 | 9 → 3222 |
| `DocRef` | varchar(30) | 0 | 20,000 | id13 44% · len ~16 |
| `TAX_Invoice` | varchar(30) | 0 | 20,000 | id13 44% · len ~16 |
| `Invoice_Name` 🔒 | varchar(100) | 0 | 4,796 | thai 91% · len ~4 |
| `Sales_Officer` | int | 0 | 3,486 | 1 → 36476 |

### `rpt.fact_bank_itec`

แถว ~– · PK `–` · ตัวอย่าง 20,000 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `SalesId` | int | 0 | 2,714 | 401233 → 543388 |
| `STORE ID` | int | 0 | 19 | 53 → 645 |
| `BookingId` | int | 0 | 477 | 0 → 25761 |
| `BookingBranch` | int | 0 | 31 | 0 → 1991 |
| `TYPE` | varchar(200) | 0 | 39 | thai 50% · len ~19 |
| `LAST 4-DIGIT` | varchar(100) | 0 | 10,713 | digits_only 84% · len ~4 |
| `APPROVAL CODE` | varchar(100) | 0 | 18,984 | digits_only 94% · len ~6 |
| `TRANS AMT` | decimal | 0 | 5,269 | 0.01 → 400000.0 |
| `TERMINAL ID` | varchar(100) | 0 | 528 | digits_only 94% · len ~8 |
| `TRANS DATE` | date | 0 | 1,215 | len ~10 |

### `rpt.fact_sales_itec`

แถว ~– · PK `–` · ตัวอย่าง 20,000 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `SalesId` | int | 0 | 18,938 | 2 → 3255104 |
| `SalesBranch` | int | 0 | 1,254 | 9 → 3260 |
| `ItemId` | varchar(40) | 0 | 3,665 | id13 47% · digits_only 69% · len ~12 |
| `SerialNo` 🔒 | varchar(40) | 0 | 4,781 | digits_only 13% · len ~6 |
| `SalesQty` | int | 0 | 14 | 1 (99%) / 2 (1%) / 3 (0%) / 4 (0%) / 5 (0%) / 6 (0%) / 8 (0%) / 92 (0%) |
| `SalesAmount` | numeric | 0 | 3,156 | -89.02 → 271268.4 |
| `CostAmount` | numeric | 4 | 2,388 | 0.0 → 271268.4 |
| `GPAmount` | numeric | 0 | 5,342 | -15720.02 → 87559.81 |
| `GP %` | float | 4 | 3,951 | -100.0 → 2030.03 |
| `Status` | int | 0 | 2 | 0 (99%) / 1 (1%) |
| `SalesCrDatetime` | datetime2 | 0 | 19,915 | 2026-01-01 09:13:43 → 2026-11-03 20:55:52 |
| `SalesOfficerId` | int | 0 | 3,620 | 1 → 36649 |

### `rpt.fact_trans_fo`

แถว ~– · PK `–` · ตัวอย่าง 20,000 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `FO-ITEMNO` | varchar(80) | 0 | 4 | 0000001427 (36%) / 0000001433 (31%) / 0000001428 (18%) / 0000001431 (15%) |
| `ITEC-ITEMNO` | varchar(160) | 0 | 4 | SUPER7CAREPLUS08 (36%) / 70000090 (31%) / SUPER7CAREPLUS15 (18%) / 70000365 (15%) |
| `INVENTSERIALID` 🔒 | varchar(160) | 0 | 1 | len ~4 |
| `INVENTBATCHID` | varchar(160) | 100 | 0 |  |
| `INVENTLOCATIONID` | varchar(40) | 0 | 65 | digits_only 100% · len ~3 |
| `DATEPHYSICAL` | datetime2 | 0 | 1,298 | 2020-06-01 00:00:00 → 2024-07-31 00:00:00 |
| `DATEFINANCIAL` | datetime2 | 0 | 1,298 | 2020-06-01 00:00:00 → 2024-07-31 00:00:00 |
| `REFERENCECATEGORY` | bigint | 0 | 1 | 0 (100%) |
| `Transaction_Type` | varchar(200) | 0 | 1 | Sales order (100%) |
| `Ref.DocNum` | varchar(400) | 0 | 19,585 | len ~9 |
| `QTY` | decimal | 0 | 1 | -1.0 (100%) |
| `costamountstd` | decimal | 0 | 1 | 0.0 (100%) |
| `COSTAMOUNTPOSTED` | decimal | 0 | 1 | 0.0 (100%) |
| `COSTAMOUNTADJUSTMENT` | decimal | 0 | 1 | 0.0 (100%) |
| `RealCost` | decimal | 0 | 1 | 0.0 (100%) |
| `InventTrans_RECID` | bigint | 0 | 20,000 | 5639662176 → 5819221133 |
| `TransOrigin_RECID` | bigint | 0 | 20,000 | 5638236416 → 5792056635 |
| `inventdimid` | varchar(400) | 0 | 65 | id13 6% · len ~17 |
| `Transorigin_Sinkdate` | datetime2 | 0 | 1 | 2024-08-12 17:37:03 → 2024-08-12 17:37:03 |
| `CompanyCode` | varchar(16) | 0 | 1 | com7 (100%) |

### `rpt.onhandendmonth_itec`

แถว ~– · PK `–` · ตัวอย่าง 20,000 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `OnHandAsOf` | date | 0 | 1 | 2026-06-01 (100%) |
| `Branch` | int | 0 | 1,133 | 3 → 3067 |
| `Product` | varchar(40) | 0 | 1,115 | id13 37% · digits_only 67% · len ~12 |
| `Serial` 🔒 | varchar(40) | 0 | 1 | len ~4 |
| `TransferingTo` | int | 0 | 1 | 0 (100%) |
| `Qty` | int | 0 | 1 | 1 (100%) |

### `rpt.raw_bank_trans`

แถว ~– · PK `–` · ตัวอย่าง 20,000 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `SET DATE` | date | 0 | 33 | len ~10 |
| `TERMINAL ID` | varchar(20) | 0 | 1,809 | digits_only 90% · len ~9 |
| `MERCHANT ID` | varchar(20) | – | – | (ไม่ได้ profile) |
| `APPROVAL CODE` | varchar(30) | 0 | 19,764 | digits_only 98% · len ~6 |
| `TRANS DATE` | date | 0 | 38 | len ~10 |
| `TRANS AMT` | decimal | 0 | 4,211 | 0.1 → 380110.0 |
| `TYPE` | varchar(100) | 0 | 21 | BBL-QR CODE (65%) / KBANK-QR CODE (13%) / Samsung Finance+ (5%) / SG Finance+ (4%) / BBL-Full Payment (3%) / … |
| `LAST 4-DIGIT` | varchar(4) | 87 | 2,161 | digits_only 100% · len ~4 |
| `FIRST 6-DIGIT` | varchar(6) | 87 | 302 | digits_only 100% · len ~6 |
| `STORE ID` | varchar(5) | 0 | 715 | digits_only 100% · len ~5 |
| `CC NO_` | varchar(16) | 88 | 2,379 | masked 100% · len ~14 |

## ตารางทั้งหมด (เรียงตามจำนวนแถว)

ตารางที่ไม่ได้ profile ดูคอลัมน์ได้ที่ `_data/columns.csv` · index ที่ `_data/indexes.csv` · ชื่อขึ้นต้น backup / tmp / test / log มักเป็นของชั่วคราว

| ตาราง | ชนิด | แถว | คอลัมน์ | PK |
|---|---|--:|--:|---|
| `rpt.booking_list` | TABLE | 1,519,770 | 19 | booking_id, booking_branch, product |
| `ci.clean_branch` | VIEW | – | 17 |  |
| `ci.clean_brand_itec` | VIEW | – | 2 |  |
| `ci.clean_category_ITEC` | VIEW | – | 4 |  |
| `ci.clean_item_category_itec` | VIEW | – | 78 |  |
| `ci.creditcard_trn_bank` | VIEW | – | 18 |  |
| `ci.creditcard_trn_itec` | VIEW | – | 21 |  |
| `ci.creditcard_trn_summary` | VIEW | – | 13 |  |
| `ci.integrated_sale_and_inventory` | VIEW | – | 25 |  |
| `ci.itec_sale_train_ai` | VIEW | – | 15 |  |
| `ci.monthly_item_inventory_itec` | VIEW | – | 5 |  |
| `ci.monthly_item_sale_itec` | VIEW | – | 8 |  |
| `ci.npi_iphone` | VIEW | – | 39 |  |
| `ci.thailand_map` | VIEW | – | 4 |  |
| `ci.trn_category_BANK` | VIEW | – | 4 |  |
| `ci.trn_category_ITEC` | VIEW | – | 4 |  |
| `rpt.dim_branch_itec` | VIEW | – | 13 |  |
| `rpt.dim_item_itec` | VIEW | – | 6 |  |
| `rpt.dim_mem_itec` | VIEW | – | 5 |  |
| `rpt.dim_officer_itec` | VIEW | – | 7 |  |
| `rpt.dim_sales_header_itec` | VIEW | – | 6 |  |
| `rpt.fact_bank_itec` | VIEW | – | 10 |  |
| `rpt.fact_sales_itec` | VIEW | – | 12 |  |
| `rpt.fact_trans_fo` | VIEW | – | 20 |  |
| `rpt.onhandendmonth_itec` | VIEW | – | 6 |  |
| `rpt.raw_bank_trans` | VIEW | – | 11 |  |

[[DB Catalog]] · [[ITEC-MIS - Query Guide]] · [[ITEC-MIS - Lookups]]
