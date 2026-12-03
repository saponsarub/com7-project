# D365 syndpdev001 - Schema Reference

> **สร้างอัตโนมัติ** จาก `_data/` ในโฟลเดอร์นี้ · snapshot 2026-11-18 · profile 2026-11-18
> สร้างใหม่: `python scripts/dbdoc/catalog.py --db d365_syn` → `profile.py --db d365_syn` → `render_md.py` · **วิธี query / join / ข้อควรระวัง → [[D365 syndpdev001 - Query Guide]]**

| | |
|---|---|
| ฐาน | D365 F&O · syndpdev001 (ต้นทาง) |
| Engine | mssql · Microsoft SQL Server 2022 (RTM-GDR) (KB5046861) - 16.0.1135.2 (X64)  |
| เข้าถึง | `scripts/db.py` profile `fo_raw` · database `syndpdev001` |
| ขนาด | 75 ตาราง · 26 view · 2,276 คอลัมน์ · 0 FK · แถวรวม ~2,957,488,931 |
| Profile | 13 ตารางสำคัญ (ตัวอย่างแถวล่าสุด ≤ 20,000) · lookup 0 ตาราง → [[D365 syndpdev001 - Lookups]] |

**อ่านตารางคอลัมน์**: `null%` = % แถวในตัวอย่างที่ว่าง (NULL / '') · `distinct` = ค่าไม่ซ้ำในตัวอย่าง · ค่า = ค่าที่พบบ่อย (รหัส/สถานะ) หรือช่วง min → max หรือรูปแบบ (mobile / id13 / email / thai / masked = % ของค่าที่ไม่ว่าง) · 🔒 = ข้อมูลส่วนบุคคล (ไม่เก็บค่า)

## ตารางสำคัญ

### `dbo.tm_Customer`

แถว ~105,358 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `SysCompanyId` | nvarchar(8) | 0 | 23 | com7 (20%) / bnn (7%) / gi06 (6%) / gi (6%) / gi09 (6%) / gi08 (6%) / gi03 (6%) / gi05 (6%) |
| `SysSourceRef` | nvarchar(4) | 0 | 1 | FO (100%) |
| `SysCreatedDateTime` | datetime | 0 | 434 | 2024-08-10 16:37:35 → 2026-11-17 00:00:00 |
| `RecId` | bigint | 0 | 20,000 | 5637144578 → 5639256578 |
| `CustomerAccount` | nvarchar(30) | 0 | 8,107 | len ~7 |
| `CustomerName` | nvarchar(160) | 0 | 1 | xxxx (100%) |
| `CustomerGroup` | nvarchar(20) | 0 | 6 | C111 (92%) / C999 (5%) / C211 (3%) / C121 (0%) / C112 (0%) / C221 (0%) |
| `TaxId` 🔒 | nvarchar(40) | 9 | 1 | masked 100% · len ~4 |
| `TaxHeadoffice` | int | 0 | 2 | 1 (66%) / 0 (34%) |
| `WHTGroup` | nvarchar(20) | 67 | 3 | WHT53-HO (52%) / WHT03-HO (47%) / WHT01-HO (0%) |
| `TermsOfPayment` | nvarchar(200) | 5 | 8 | Cash (66%) / CASH (27%) / 30D (6%) / 7D (0%) / 60D (0%) / 15D (0%) / 45D (0%) / 90D (0%) |
| `MethodOfPayment` | nvarchar(20) | 25 | 2 | Transfer (90%) / Cash (10%) |
| `FinancialDim` | bigint | 0 | 246 | 0 → 5643635076 |

### `dbo.tb_SalesInvoice`

แถว ~109,899,391 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `SysCompanyId` | nvarchar(8) | 0 | 3 | com7 (100%) / dou7 (0%) / drph (0%) |
| `SysSourceRef` | nvarchar(4) | 0 | 1 | FO (100%) |
| `SysCreatedDateTime` | datetime | 0 | 105 | 2024-08-12 17:14:53 → 2026-11-04 00:00:00 |
| `RecId` | bigint | 0 | 20,000 | 5637217413 → 5790915900 |
| `InvoiceDate` | date | 0 | 1,113 | len ~10 |
| `InvoiceId` | nvarchar(80) | 0 | 16,664 | len ~9 |
| `SalesId` | nvarchar(80) | 0 | 16,664 | len ~9 |
| `ItemId` | nvarchar(40) | 0 | 4,829 | digits_only 100% · len ~10 |
| `InventTransId` | nvarchar(80) | 0 | 20,000 | len ~15 |
| `LineNo` | bigint | 0 | 108 | 0 → 663 |
| `ItemName` | nvarchar(2000) | 0 | 4,796 | thai 21% · len ~45 |
| `ItemType` | nvarchar(20) | 0 | 2 | Item (96%) / Service (4%) |
| `Quantity` | decimal | 0 | 13 | 1.0 (99%) / 2.0 (1%) / 3.0 (0%) / 4.0 (0%) / 5.0 (0%) / 8.0 (0%) / 10.0 (0%) / 200.0 (0%) |
| `SalesPrice` | decimal | 0 | 2,929 | -145.43 → 131750.0 |
| `LineAmount` | decimal | 0 | 3,252 | -135.92 → 123130.84 |
| `LineAmountTax` | decimal | 0 | 3,057 | -9.51 → 8619.16 |
| `DiscountPercent` | decimal | 0 | 1 | 0.0 (100%) |
| `DiscountAmount` | decimal | 0 | 1 | 0.0 (100%) |
| `CurrencyCode` | nvarchar(6) | 0 | 1 | THB (100%) |
| `CustomerAccount` | nvarchar(40) | 0 | 129 | len ~7 |
| `CustomerName` | nvarchar(320) | 0 | 119 | thai 97% · len ~19 |
| `InvoiceAccount` | nvarchar(40) | 0 | 129 | len ~7 |
| `DeliveryName` | nvarchar(320) | 0 | 141 | thai 97% · len ~19 |
| `SiteId` | nvarchar(20) | 0 | 3 | COM7 (100%) / DOU7 (0%) / DRPH (0%) |
| `WarehouseId` | nvarchar(20) | 0 | 1,393 | digits_only 100% · len ~3 |
| `FinancialDim` | bigint | 0 | 12,691 | 5637269088 → 5642918985 |

### `dbo.tm_Item`

แถว ~365,302 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `SysCompanyId` | nvarchar(8) | 0 | 17 | com7 (69%) / gi10 (3%) / gi01 (3%) / gi08 (3%) / gi07 (3%) / gi03 (3%) / gi (3%) / gi09 (2%) |
| `SysSourceRef` | nvarchar(4) | 0 | 1 | FO (100%) |
| `SysCreatedDateTime` | datetime | 0 | 239 | 2024-08-10 16:39:53 → 2026-11-10 00:00:00 |
| `RecId` | bigint | 0 | 20,000 | 5637146043 → 5639999838 |
| `ItemId` | nvarchar(40) | 0 | 17,818 | digits_only 70% · len ~10 |
| `ItemName` | nvarchar(200) | 0 | 17,599 | thai 14% · len ~47 |
| `ItemType` | nvarchar(20) | 0 | 2 | Item (90%) / Service (10%) |
| `ItemGroupId` | nvarchar(20) | 0 | 12 | 100 (89%) / 200 (10%) / 211 (1%) / 212 (0%) / 204 (0%) / 201 (0%) / 205 (0%) / 202 (0%) |
| `InventUnit` | nvarchar(20) | 12 | 4 | PCS (77%) / Unit (23%) / Roll (0%) / Each (0%) |
| `Brand` | nvarchar(200) | 29 | 1,147 | len ~6 |
| `Model` | nvarchar(100) | 70 | 4,560 | len ~13 |
| `SalesPriceModelBasic` | int | 0 | 1 | 0 (100%) |
| `DefaultDimension` | bigint | 0 | 1,280 | 0 → 5643353106 |
| `ReferenceId` | nvarchar(80) | 6 | 16,958 | id13 33% · digits_only 45% · len ~14 |
| `SourceInf` | int | 0 | 3 | 1 (68%) / 0 (29%) / 2 (2%) |
| `Search Name` | nvarchar(400) | 0 | 14,059 | id13 6% · digits_only 19% · len ~17 |
| `Material Code` | nvarchar(40) | 100 | 27 | digits_only 11% · len ~14 |
| `Tracking Group` | nvarchar(100) | 0 | 5 | Trade Item (Serial) (62%) / Non-trade Item (35%) / Trade item (Serial number Control/Average by date) (3%) / … |

### `dbo.tm_Warehouse`

แถว ~3,919 · PK `–` · ตัวอย่าง 3,919 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `SysCompanyId` | nvarchar(8) | 0 | 23 | com7 (80%) / dou7 (5%) / drl (2%) / bnn (2%) / drph (2%) / gi01 (1%) / gi03 (1%) / gi12 (1%) |
| `SysSourceRef` | nvarchar(4) | 0 | 1 | FO (100%) |
| `SysCreatedDateTime` | datetime | 0 | 273 | 2024-08-09 16:32:12 → 2026-11-17 00:00:00 |
| `RecId` | bigint | 0 | 3,919 | 5637144576 → 5637624576 |
| `SiteId` | nvarchar(20) | 0 | 23 | COM7 (80%) / DOU7 (5%) / DRL (2%) / BNN (2%) / DRPH (2%) / GI01 (1%) / GI03 (1%) / GI12 (1%) |
| `WarehouseId` | nvarchar(20) | 0 | 3,562 | digits_only 95% · len ~4 |
| `Name` 🔒 | nvarchar(300) | 0 | 3,548 | thai 12% · len ~36 |
| `InTransiteWarehouse` | nvarchar(20) | 2 | 5 | 99999 (85%) / 62901 (8%) / 79998 (5%) / 69998 (1%) / 61998 (0%) |

### `dbo.tm_FinDimValueSet`

แถว ~733,661 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `SysSourceRef` | nvarchar(4) | 0 | 1 | FO (100%) |
| `SysCreatedDateTime` | datetime | 0 | 416 | 2024-08-11 16:45:13 → 2026-11-10 00:00:00 |
| `FinancialDim` | bigint | 0 | 20,000 | 5640015260 → 5643641871 |
| `MainAccountCode` | nvarchar(30) | 100 | 0 |  |
| `MainAccountName` | nvarchar(300) | 100 | 0 |  |
| `BackAccountCode` | nvarchar(30) | 100 | 0 |  |
| `BankName` | nvarchar(300) | 100 | 0 |  |
| `CustomerCode` 🔒 | nvarchar(30) | 100 | 0 |  |
| `CustomerName` | nvarchar(300) | 100 | 0 |  |
| `FixedassetCode` | nvarchar(30) | 100 | 0 |  |
| `FixedassetName` | nvarchar(300) | 100 | 0 |  |
| `VendorCode` | nvarchar(30) | 100 | 0 |  |
| `VendorName` | nvarchar(300) | 100 | 0 |  |
| `BusinessUnitCode` | nvarchar(30) | 7 | 44 | digits_only 100% · len ~3 |
| `BusinessUnitName` | nvarchar(300) | 7 | 44 | len ~6 |
| `DepartmentCode` | nvarchar(30) | 4 | 2,225 | digits_only 98% · len ~5 |
| `DepartmentName` | nvarchar(300) | 4 | 2,150 | len ~34 |
| `CompanyCode` | nvarchar(30) | 2 | 22 | 01 (89%) / 03 (3%) / 12 (1%) / 11 (1%) / 08 (1%) / 09 (1%) / 02 (1%) / 15 (0%) |
| `CompanyName` | nvarchar(300) | 2 | 22 | COM7 (89%) / DOU7 (3%) / GI (1%) / DRPH (1%) / PRIME (1%) / LOR (1%) / Adept (1%) / GI03 (0%) |
| `ChannelCode` | nvarchar(30) | 7 | 8 | 01 (82%) / 07 (9%) / 00 (4%) / 04 (3%) / 05 (1%) / 02 (1%) / 03 (0%) / 99 (0%) |
| `ChannelName` | nvarchar(300) | 7 | 8 | RETAIL (82%) / FRANCHISE (9%) / COMMON (4%) / SERVICE (3%) / EVENT (1%) / WHOLESALE (1%) / E-COMMERCE (0%) / … |
| `GroupCategoryCode` | nvarchar(30) | 4 | 123 | digits_only 100% · len ~3 |
| `GroupCategoryName` | nvarchar(300) | 4 | 118 | thai 6% · len ~7 |
| `CategoryCode` | nvarchar(30) | 4 | 378 | digits_only 100% · len ~3 |
| `CategoryName` | nvarchar(300) | 4 | 363 | len ~12 |
| `SubCategoryCode` | nvarchar(30) | 4 | 1,503 | digits_only 100% · len ~4 |
| `SubCategoryName` | nvarchar(300) | 4 | 1,416 | len ~15 |

### `dbo.tb_InventTrans`

แถว ~211,129,158 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `SysCompanyId` | varchar(16) | 0 | 9 | com7 (98%) / bnn (1%) / dou7 (1%) / lor (0%) / drph (0%) / drl (0%) / LOR (0%) / DOU7 (0%) |
| `SysSourceRef` | varchar(10) | 0 | 2 | FO (100%) / BCLS (0%) |
| `SysCreatedDateTime` | datetime | 0 | 149 | 2024-08-12 17:18:35 → 2025-04-25 00:02:06 |
| `RecId` | bigint | 0 | 19,978 | 5637150157.0 → 5868267868.0 |
| `InventTransId` | varchar(400) | 0 | 19,748 | len ~15 |
| `ItemId` | varchar(80) | 0 | 6,404 | digits_only 98% · len ~10 |
| `CostAmountAdjustment` | decimal | 0 | 95 | -216943.31 → 43506.54 |
| `CostAmountPhysical` | decimal | 0 | 9,153 | -227237.82 → 708000.0 |
| `CostAmountPosted` | decimal | 0 | 9,140 | -227237.82 → 708000.0 |
| `CostAmountStd` | decimal | 0 | 9,142 | -227237.82 → 708000.0 |
| `CurrencyCode` | varchar(12) | 4 | 1 | THB (100%) |
| `DateClosed` | datetime2 | 0 | 44 | 1900-01-01 00:00:00 → 2025-02-28 00:00:00 |
| `DateExpected` | datetime2 | 0 | 1,607 | 2020-05-28 00:00:00 → 2025-03-31 00:00:00 |
| `DateFinancial` | datetime2 | 0 | 1,575 | 1900-01-01 00:00:00 → 2025-04-13 00:00:00 |
| `DateInvent` | datetime2 | 0 | 868 | 1900-01-01 00:00:00 → 2025-03-23 00:00:00 |
| `DatePhysical` | datetime2 | 0 | 1,609 | 1900-01-01 00:00:00 → 2025-03-24 00:00:00 |
| `InventDimId` | varchar(400) | 0 | 12,278 | id13 17% · len ~17 |
| `InventTransOrigin` | bigint | 0 | 19,726 | 5637150157.0 → 5834470702.0 |
| `ItemGroupId` | varchar(40) | 0 | 1 | 100 (100%) |
| `ItemName` | varchar(600) | 0 | 6,359 | thai 13% · len ~47 |
| `NameAlias` | varchar(80) | 0 | 5,837 | id13 28% · digits_only 64% · thai 5% · len ~15 |
| `InvoiceId` | varchar(400) | 50 | 9,795 | digits_only 12% · len ~10 |
| `InvoiceReturned` | bigint | 0 | 2 | 0.0 (100%) / 1.0 (0%) |
| `PackingSlipId` | varchar(400) | 87 | 2,368 | len ~8 |
| `PackingSlipReturned` | bigint | 0 | 2 | 0.0 (100%) / 1.0 (0%) |
| `ReferenceId` | varchar(400) | 0 | 18,553 | len ~12 |
| `Qty` | decimal | 0 | 103 | -500.0 → 4000.0 |
| `QtySettled` | decimal | 0 | 43 | -110.0 → 120.0 |
| `BomUnitId` | varchar(40) | 1 | 7 | PCS (100%) / BOTT (0%) / Box (0%) / TUBE (0%) / BLIS (0%) / SAC (0%) / PAC (0%) |
| `StatusIssue` | bigint | 0 | 3 | 1.0 (61%) / 0.0 (37%) / 6.0 (2%) |
| `StatusReceipt` | bigint | 0 | 4 | 0.0 (63%) / 1.0 (35%) / 5.0 (2%) / 2.0 (0%) |
| `Voucher` | varchar(400) | 4 | 17,949 | len ~12 |
| `VoucherPhysical` | varchar(400) | 4 | 18,029 | len ~13 |

### `dbo.tb_SalesPayment`

แถว ~5,641,869 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `SysCompanyId` | nvarchar(8) | 0 | 3 | dou7 (42%) / drph (41%) / lor (17%) |
| `SysSourceRef` | nvarchar(4) | 0 | 1 | BCLS (100%) |
| `SysCreatedDateTime` | datetime | 0 | 41 | 2025-02-13 17:05:12 → 2025-08-03 00:01:08 |
| `TransDate` | date | 0 | 733 | len ~10 |
| `SalesId` | nvarchar(80) | 0 | 17,826 | id13 29% · len ~16 |
| `LineNo` | bigint | 0 | 64 | 1 → 390000 |
| `ReceiptNo` | nvarchar(40) | 0 | 17,825 | digits_only 58% · len ~19 |
| `TenderType` | nvarchar(40) | 0 | 33 | len ~4 |
| `TenderedAmount` | decimal | 0 | 3,800 | -2000000.0 → 2000000.0 |

### `dbo.tb_CustTrans`

แถว ~69,166,331 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `SysCompanyId` | nvarchar(8) | 0 | 10 | com7 (100%) / bnn (0%) / drl (0%) / dou7 (0%) / gi06 (0%) / gi05 (0%) / gi07 (0%) / gi (0%) |
| `SysSourceRef` | nvarchar(4) | 0 | 1 | FO (100%) |
| `SysCreatedDateTime` | datetime | 0 | 248 | 2024-08-12 16:41:10 → 2026-11-17 00:00:00 |
| `RecId` | bigint | 0 | 20,000 | 5637218832 → 5714278267 |
| `CustomerAccount` | nvarchar(40) | 0 | 232 | len ~7 |
| `Voucher` | nvarchar(80) | 0 | 19,240 | len ~12 |
| `TransDate` | date | 0 | 1,690 | len ~10 |
| `Invoice` | nvarchar(80) | 32 | 13,614 | len ~9 |
| `TransType` | int | 0 | 6 | 2 (57%) / 15 (27%) / 0 (6%) / 36 (5%) / 24 (4%) / 8 (1%) |
| `InvoiceDate` | date | 0 | 1,679 | len ~10 |
| `TaxInvoice` | nvarchar(80) | 92 | 1,682 | len ~10 |
| `TaxInvoiceDate` | date | 0 | 1,679 | len ~10 |
| `Prepayment` | int | 0 | 1 | 0 (100%) |
| `Description` | nvarchar(1024) | 83 | 2,776 | thai 22% · len ~41 |
| `AmountCur` | decimal | 0 | 6,110 | -56256870.74 → 3780000.0 |
| `RemainAmountCur` | decimal | 0 | 385 | -48900.0 → 3780000.0 |
| `CurencyCode` | nvarchar(6) | 0 | 1 | THB (100%) |
| `AmountMST` | decimal | 0 | 6,110 | -56256870.74 → 3780000.0 |
| `RemainVendAmountMST` | decimal | 0 | 385 | -48900.0 → 3780000.0 |
| `ClosedStatus` | date | 0 | 1,108 | len ~10 |
| `Status` | int | 0 | 1 | 0 (100%) |
| `ExchRate` | decimal | 0 | 1 | 100.0 (100%) |
| `FinancialDim` | bigint | 0 | 874 | 0 → 5643359077 |
| `SettleAmountMST` | decimal | 0 | 5,986 | -56256870.74 → 2332300.0 |
| `SettleAmountCur` | decimal | 0 | 5,986 | -56256870.74 → 2332300.0 |

### `dbo.tm_ItemSerial`

แถว ~34,317,348 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `SysCompanyId` | nvarchar(8) | 0 | 4 | com7 (92%) / bnn (4%) / dou7 (4%) / gi (0%) |
| `SysSourceRef` | nvarchar(4) | 0 | 1 | FO (100%) |
| `SysCreatedDateTime` | datetime | 0 | 76 | 2024-08-11 16:44:18 → 2025-02-07 00:00:00 |
| `RecId` | bigint | 0 | 20,000 | 5637207081 → 5665845004 |
| `ItemId` | nvarchar(40) | 0 | 3,930 | digits_only 92% · len ~10 |
| `SerialId` 🔒 | nvarchar(80) | 0 | 19,872 | digits_only 66% · len ~15 |
| `Description` | nvarchar(1000) | 99 | 30 | len ~9 |

### `dbo.vtb_SalesLineWithCost`

แถว ~12,463,027 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `SysCompanyId` | varchar(16) | 0 | 16 | bnn (36%) / drph (32%) / dou7 (25%) / lor (5%) / gi (1%) / gi02 (0%) / gi10 (0%) / gi08 (0%) |
| `SysCompanyName` | nvarchar(300) | 0 | 16 | Banana Group Co.,Ltd. (36%) / DRPHARMA HEALTH TECHNOLOGY CO.,LTD (32%) / Double7 Company Limited. (25%) / 4PA… |
| `SysSourceRef` | varchar(4) | 0 | 2 | FO (81%) / BCLS (19%) |
| `SysCreatedDateTime` | datetime | 0 | 1,864 | 2024-08-12 17:01:24 → 2026-11-17 00:00:00 |
| `RecId` | bigint | 19 | 14,673 | 5644829577.0 → 5776086397.0 |
| `InventTransRecId` | bigint | 19 | 16,182 | 5661847645.0 → 5974861169.0 |
| `CreateDate` | datetime | 0 | 1,431 | 2021-04-29 00:00:00 → 2026-11-17 00:00:00 |
| `CreateTime` | datetime | 0 | 10,711 | 1754-01-01 00:04:57 → 1900-01-01 23:05:46 |
| `SalesId` | nvarchar(400) | 0 | 15,440 | len ~12 |
| `ItemId` | nvarchar(80) | 0 | 4,839 | digits_only 5% · len ~10 |
| `ITEMREFERENCE` | varchar(160) | 21 | 4,130 | id13 88% · digits_only 95% · len ~13 |
| `LineNo` | decimal | 0 | 118 | 0.0 → 4040000.0 |
| `ItemName` | nvarchar(4000) | 0 | 4,890 | thai 44% · len ~36 |
| `ItemType` | varchar(7) | 0 | 2 | Item (99%) / Service (1%) |
| `SerialId` 🔒 | nvarchar(160) | 28 | 11,119 | digits_only 75% · len ~12 |
| `InventTransId` | varchar(160) | 19 | 14,664 | len ~13 |
| `Brand` | nvarchar(400) | 16 | 705 | digits_only 29% · len ~6 |
| `Model` | varchar(200) | 64 | 284 | len ~10 |
| `MinPrice` | decimal | 0 | 3,350 | -697946.73 → 2977853.35 |
| `UnitPrice` | decimal | 0 | 3,350 | -697946.73 → 2977853.35 |
| `Quantity` | decimal | 0 | 62 | -120.0 → 450.0 |
| `CustomerAccount` | nvarchar(80) | 0 | 835 | digits_only 43% · len ~5 |
| `CustomerName` | nvarchar(640) | 0 | 818 | thai 37% · len ~19 |
| `BatchId` | nvarchar(160) | 59 | 4,635 | digits_only 45% · len ~6 |
| `SalesType` | varchar(20) | 0 | 2 | Sales (100%) / Sales returned (0%) |
| `SalesStatus` | varchar(10) | 0 | 3 | Invoiced (100%) / Open order (0%) / Delivered (0%) |
| `RefSalesId` | nvarchar(400) | 79 | 280 | len ~4 |
| `WarehouseId` | nvarchar(40) | 0 | 261 | digits_only 78% · len ~5 |
| `CompanyCode` | varchar(120) | 19 | 18 | 01 (51%) / 02 (44%) / 03 (1%) / 12 (1%) / 09 (1%) / 14 (0%) / 22 (0%) / 20 (0%) |
| `CompanyName` | varchar(240) | 19 | 18 | COM7 (51%) / Adept (44%) / DOU7 (1%) / GI (1%) / LOR (1%) / GI02 (0%) / GI10 (0%) / GI08 (0%) |
| `BusinessUnitCode` | varchar(120) | 21 | 7 | 405 (53%) / 000 (45%) / 001 (1%) / 601 (1%) / 409 (0%) / 407 (0%) / 902 (0%) |
| `BusinessUnitName` | varchar(640) | 21 | 7 | Drug store (53%) / COMMON (45%) / BNN (1%) / TRUE SHOP (1%) / EV CAR (0%) / PET SHOP (0%) / EDUCATION (0%) |
| `DepartmentCode` | varchar(120) | 21 | 202 | digits_only 100% · len ~5 |
| `DepartmentName` | varchar(640) | 21 | 202 | len ~27 |
| `ChannelCode` | varchar(120) | 21 | 7 | 01 (54%) / 02 (43%) / 00 (2%) / 04 (0%) / 07 (0%) / 05 (0%) / 99 (0%) |
| `ChannelName` | varchar(240) | 21 | 7 | RETAIL (54%) / WHOLESALE (43%) / COMMON (2%) / SERVICE (0%) / FRANCHISE (0%) / EVENT (0%) / OTHER (0%) |
| `GroupCategoryCode` | nvarchar(120) | 0 | 59 | digits_only 100% · len ~3 |
| `GroupCategoryName` | nvarchar(240) | 0 | 56 | thai 21% · len ~9 |
| `CategoryCode` | nvarchar(120) | 0 | 143 | digits_only 100% · len ~3 |
| `CategoryName` | nvarchar(240) | 0 | 141 | thai 29% · len ~13 |
| `SubCategoryCode` | nvarchar(120) | 0 | 385 | digits_only 100% · len ~5 |
| `SubCategory` | nvarchar(240) | 0 | 416 | thai 31% · len ~18 |
| `TransDate` | datetime | 0 | 1,445 | 2021-04-29 00:00:00 → 2026-11-17 00:00:00 |
| `LineAmount` | decimal | 2 | 5,509 | -746803.0 → 3186303.08 |
| `LineAmountBV` | decimal | 0 | 3,436 | -697946.73 → 2977853.35 |
| `LineAmountTax` | decimal | 2 | 5,208 | -48856.27 → 208449.73 |
| `DiscountAmount` | decimal | 0 | 826 | -16000.0 → 276728.97 |
| `COGSPerUnit` | decimal | 0 | 5,338 | -43506.54 → 1502803.74 |
| `COGS` | decimal | 0 | 5,973 | -43506.54 → 2891119.059747 |
| `GPPerUnit` | decimal | 0 | 7,858 | -697946.73 → 607383.18 |
| `GP` | decimal | 0 | 7,784 | -697946.73 → 607383.18 |
| `SerialDescription` 🔒 | nvarchar(1000) | 100 | 58 | len ~26 |
| `GPPercent` | decimal | 0 | 4,942 | -29561.12 → 613.63 |
| `TaxPercent` | decimal | 80 | 2 | 7.0 (100%) / 0.0 (0%) |
| `CustomerTypeId` | int | 100 | 0 |  |
| `CustomerType` | nvarchar(200) | 100 | 0 |  |
| `VendorAccount` | nvarchar(40) | 22 | 201 | len ~7 |
| `VendorName` | nvarchar(300) | 22 | 241 | thai 92% · len ~38 |
| `WarehouseName` | nvarchar(200) | 0 | 353 | len ~21 |
| `StatementStatus` | nvarchar(20) | 81 | 2 | Posted (100%) / Sales (0%) |
| `PostedStatementNo` | nvarchar(40) | 38 | 9,010 | digits_only 99% · len ~11 |
| `promotion` | nvarchar(200) | 100 | 0 |  |
| `BuyIn` | decimal | 22 | 705 | -6600.0 → 25000.0 |
| `Barcode` | nvarchar(22) | 82 | 1,470 | id13 95% · digits_only 99% · len ~13 |
| `PackSizeQty` | decimal | 100 | 0 |  |
| `UnitOfMeasure` | nvarchar(10) | 81 | 21 | PCS (36%) / BOTT (18%) / BOX (17%) / BLIS (13%) / SAC (7%) / TUBE (4%) / PAC (2%) / UNIT (1%) |
| `Unit` | nvarchar(10) | 98 | 2 | PCS (96%) / Unit (4%) |
| `CurrentOnhand` | int | 100 | 0 |  |
| `PromotionCode` | nvarchar(40) | 100 | 0 |  |
| `PromotionName` | nvarchar(400) | 100 | 0 |  |
| `Estimated_Flag` | int | 72 | 2 | 0.0 (98%) / 1.0 (2%) |
| `COGSPerUnit_Est` | decimal | 68 | 2,048 | -2745.096666 → 6990.65 |
| `PurchPrice` | decimal | 4 | 1,959 | -4200.0 → 6990.65 |
| `COGSPerUnit_updatedt` | datetime2 | 0 | 3,740 | 2025-03-13 10:13:15 → 2026-11-18 03:20:21 |
| `COGSPerUnit_Est_updatedt` | datetime2 | 85 | 2,956 | 2025-03-13 10:13:15 → 2026-11-18 03:22:54 |
| `PurchPrice_updatedt` | datetime2 | 68 | 109 | 2026-02-19 11:10:57 → 2026-08-22 08:30:50 |
| `Receipt_No` | nvarchar(100) | 81 | 3,806 | digits_only 81% · len ~19 |
| `PurchPrice_fc` | decimal | 85 | 1,027 | -14.330208 → 4200.0 |
| `PurchPrice_fc_updatedt` | datetime2 | 85 | 60 | 2026-04-06 14:02:28 → 2026-06-02 06:10:01 |

### `dbo.tb_InventOnhand`

แถว ~2,019,581 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `SysCompanyId` | nvarchar(8) | 0 | 19 | com7 (77%) / dou7 (11%) / bnn (9%) / drph (2%) / lor (0%) / drl (0%) / gi (0%) / gi06 (0%) |
| `SysSourceRef` | nvarchar(4) | 0 | 1 | FO (100%) |
| `SysCreatedDateTime` | datetime | 0 | 580 | 2024-08-12 17:53:59 → 2026-11-17 00:00:00 |
| `RecId` | bigint | 0 | 20,000 | 5646170838 → 5746998443 |
| `ItemId` | nvarchar(40) | 0 | 6,222 | digits_only 77% · len ~10 |
| `InventDimId` | nvarchar(40) | 0 | 15,123 | id13 20% · len ~17 |
| `SiteId` | nvarchar(20) | 0 | 19 | COM7 (77%) / DOU7 (11%) / BNN (9%) / DRPH (2%) / 4PAWS (0%) / DRL (0%) / GI (0%) / GI06 (0%) |
| `WarehouseId` | nvarchar(20) | 0 | 1,406 | digits_only 100% · len ~4 |
| `LocationId` | nvarchar(20) | 100 | 0 |  |
| `BatchId` | nvarchar(80) | 98 | 378 | digits_only 52% · len ~7 |
| `SerialId` 🔒 | nvarchar(80) | 4 | 13,571 | digits_only 41% · len ~12 |
| `AvailablePhysical` | decimal | 0 | 137 | 1.0 → 68850.0 |
| `AvailableOrdered` | decimal | 0 | 182 | -6993.0 → 68850.0 |
| `Deducted` | decimal | 0 | 2 | 0.0 (100%) / 1.0 (0%) |
| `OnOrder` | decimal | 0 | 55 | 0.0 → 20713.0 |
| `Ordered` | decimal | 0 | 72 | 0.0 → 13714.0 |
| `Picked` | decimal | 0 | 1 | 0.0 (100%) |
| `PostedQty` | decimal | 0 | 145 | -491.0 → 68850.0 |
| `PostedValue` | decimal | 0 | 6,437 | -99566.73 → 1401308.41 |
| `Received` | decimal | 0 | 21 | 0.0 → 500.0 |
| `Registered` | decimal | 0 | 2 | 0.0 (100%) / 1.0 (0%) |
| `ReserveOrdered` | decimal | 0 | 1 | 0.0 (100%) |
| `ReservePhysical` | decimal | 0 | 1 | 0.0 (100%) |
| `LastUpddatePhysical` | date | 0 | 1,041 | len ~10 |

### `dbo.tb_TaxTrans`

แถว ~120,868,813 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `SysCompanyId` | nvarchar(8) | 0 | 9 | com7 (99%) / dou7 (0%) / bnn (0%) / lor (0%) / drl (0%) / drph (0%) / pss (0%) / skh (0%) |
| `SysSourceRef` | nvarchar(4) | 0 | 1 | FO (100%) |
| `SysCreatedDateTime` | datetime | 0 | 97 | 2024-08-12 18:12:59 → 2026-03-22 00:00:00 |
| `RecId` | bigint | 0 | 20,000 | 5637190836 → 5752697859 |
| `Voucher` | nvarchar(80) | 0 | 19,464 | len ~9 |
| `TransDate` | date | 0 | 1,325 | len ~10 |
| `Source` | nvarchar(40) | 0 | 3 | Sales order (91%) / Purchase order (6%) / Voucher (3%) |
| `SalesTaxCode` | nvarchar(20) | 0 | 3 | VATD07 (99%) / VATU-P7 (1%) / VATU-S7 (0%) |
| `SalesTaxDirection` | nvarchar(40) | 0 | 2 | Sales tax payable (92%) / Sales tax receivable (8%) |
| `SalesTaxOriginType` | bigint | 0 | 4 | 0 (98%) / 4 (1%) / 3 (0%) / 11 (0%) |
| `TransCur` | nvarchar(6) | 0 | 1 | THB (100%) |
| `BaseAmount` | decimal | 0 | 4,221 | -579975.2 → 201488130.84 |
| `CalSalsTaxAmount` | decimal | 0 | 4,215 | -40598.26 → 14104169.16 |
| `ActualSalesTaxAmount` | decimal | 0 | 4,201 | -40598.26 → 14104169.16 |
| `Value` | decimal | 0 | 1 | 7.0 (100%) |

### `dbo.tb_VendTrans`

แถว ~3,573,761 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `SysCompanyId` | nvarchar(8) | 0 | 16 | com7 (94%) / drph (3%) / dou7 (1%) / bnn (1%) / drl (1%) / gi (0%) / lor (0%) / pss (0%) |
| `SysSourceRef` | nvarchar(4) | 0 | 1 | FO (100%) |
| `SysCreatedDateTime` | datetime | 0 | 143 | 2024-08-11 16:51:28 → 2026-09-30 00:00:00 |
| `RecId` | bigint | 0 | 20,000 | 5637276786 → 5645301770 |
| `VendorAccount` | nvarchar(40) | 0 | 1,501 | len ~7 |
| `Voucher` | nvarchar(80) | 0 | 19,964 | len ~10 |
| `TransDate` | date | 0 | 1,272 | len ~10 |
| `Invoice` | nvarchar(80) | 7 | 18,482 | digits_only 45% · len ~12 |
| `InvoiceDate` | date | 0 | 1 | 1900-01-01 (100%) |
| `TaxInvoice` | nvarchar(80) | 64 | 7,105 | digits_only 29% · len ~12 |
| `TaxInvoiceDate` | date | 0 | 1,614 | len ~10 |
| `Prepayment` | int | 0 | 1 | 0 (100%) |
| `Description` | nvarchar(1024) | 10 | 9,325 | thai 87% · len ~39 |
| `AmountCur` | decimal | 0 | 11,797 | -499997592.9 → 699990950.5 |
| `RemainAmountCur` | decimal | 0 | 30 | -1238160.0 → 0.0 |
| `CurencyCode` | nvarchar(6) | 0 | 4 | THB (97%) / USD (2%) / CNY (0%) / SGD (0%) |
| `AmountMST` | decimal | 0 | 12,212 | -499997592.9 → 699990950.5 |
| `RemainVendAmountMST` | decimal | 0 | 73 | -1734975.42 → 135118.41 |
| `Status` | int | 0 | 2 | 6 (92%) / 0 (8%) |
| `ExchRate` | decimal | 0 | 58 | 0.0 → 3835.93 |
| `FinancialDim` | bigint | 0 | 30 | 0 → 5641112830 |
| `SettleAmountMST` | decimal | 0 | 12,190 | -499997592.9 → 699990950.5 |
| `SettleAmountCur` | decimal | 0 | 11,774 | -499997592.9 → 699990950.5 |

## ตารางทั้งหมด (เรียงตามจำนวนแถว)

ตารางที่ไม่ได้ profile ดูคอลัมน์ได้ที่ `_data/columns.csv` · index ที่ `_data/indexes.csv` · ชื่อขึ้นต้น backup / tmp / test / log มักเป็นของชั่วคราว

| ตาราง | ชนิด | แถว | คอลัมน์ | PK |
|---|---|--:|--:|---|
| `dbo.vtb_VoucherTransaction` | TABLE | 650,971,683 | 40 |  |
| `dbo.vtb_VoucherTransaction_monthly_partitioned` | TABLE | 642,996,078 | 40 |  |
| `dbo.vtb_VoucherTransaction_as_of_20261028` | TABLE | 642,549,062 | 40 |  |
| `dbo.tb_InventTrans` | TABLE | 211,129,158 | 33 |  |
| `dbo.tb_InventTransOrigin` | TABLE | 175,246,388 | 9 |  |
| `dbo.tb_TaxTrans` | TABLE | 120,868,813 | 15 |  |
| `dbo.tb_SalesInvoice` | TABLE | 109,899,391 | 26 |  |
| `dbo.tm_InventDimension` | TABLE | 83,191,318 | 10 |  |
| `dbo.vtb_InvoiceBySalesLine` | TABLE | 69,725,886 | 10 |  |
| `dbo.tb_CustTrans` | TABLE | 69,166,331 | 25 |  |
| `dbo.tb_InventJournalTrans` | TABLE | 57,339,638 | 33 |  |
| `dbo.tm_ItemSerial` | TABLE | 34,317,348 | 7 |  |
| `dbo.tb_SalesInvoice_Other` | TABLE | 16,815,312 | 26 |  |
| `dbo.vtb_SalesLineWithCost` | TABLE | 12,463,027 | 79 |  |
| `tmp.vtb_InventAgingReceipt` | TABLE | 6,557,827 | 10 |  |
| `dbo.tb_SalesPayment` | TABLE | 5,641,869 | 9 |  |
| `dbo.tm_FinDimValueCombination` | TABLE | 5,371,235 | 28 |  |
| `tmp.vtb_VendorBySerial` | TABLE | 5,003,277 | 14 |  |
| `tmp.vtb_CostPerUnit_WithNoSerial` | TABLE | 3,846,660 | 10 |  |
| `dbo.tb_VendTrans` | TABLE | 3,573,761 | 23 |  |
| `dbo.tb_FATrans` | TABLE | 3,423,375 | 13 |  |
| `tmp.vtb_InvoiceBySalesLine` | TABLE | 3,219,106 | 14 |  |
| `dbo.vtb_CostPerUnit_WithNoSerial_bak` | TABLE | 2,224,888 | 7 |  |
| `tmp.vtb_CostPerUnit_WithNoSerial_testing` | TABLE | 2,128,829 | 8 |  |
| `dbo.tb_InventOnhand` | TABLE | 2,019,581 | 24 |  |
| `tmp.vtb_CostPerUnit_BySerial` | TABLE | 1,974,997 | 21 |  |
| `tmp.POReceiptPricePerUnit` | TABLE | 1,928,858 | 32 |  |
| `dbo.vtb_InventAging_bak` | TABLE | 1,256,741 | 44 |  |
| `tmp.vtb_ReplenishmentOnHand` | TABLE | 1,073,412 | 7 |  |
| `dbo.tb_InventTransferTrans` | TABLE | 1,029,153 | 28 |  |
| `staging.vtb_VoucherTransaction` | TABLE | 1,025,936 | 40 |  |
| `tmp.vtb_CostPerUnit_BySerialk` | TABLE | 1,007,905 | 18 |  |
| `tmp.vtb_CostPerUnit_BySerial-bak` | TABLE | 868,759 | 17 |  |
| `dbo.vtb_CostPerUnit_BySerial_bak` | TABLE | 859,050 | 17 |  |
| `dbo.tb_PurchReceipt` | TABLE | 751,348 | 18 |  |
| `dbo.tm_FinDimValueSet` | TABLE | 733,661 | 27 |  |
| `tmp.vtb_InventAgingReceiptNonSerial` | TABLE | 627,361 | 11 |  |
| `dbo.tb_PurchOrder` | TABLE | 602,175 | 29 |  |
| `dbo.tb_PurchInvoice` | TABLE | 554,300 | 26 |  |
| `tmp.vtb_InvoiceByPurchaseLine` | TABLE | 551,499 | 10 |  |
| `tmp.vtb_VendorForNoSerialItem` | TABLE | 460,696 | 13 |  |
| `dbo.vtb_InventAging` | TABLE | 456,493 | 46 |  |
| `dbo.tm_ItemDefaultOrderSetting` | TABLE | 370,863 | 12 |  |
| `dbo.tm_Item` | TABLE | 365,302 | 18 |  |
| `dbo.tm_Item_bak` | TABLE | 352,329 | 17 |  |
| `tmp.vtb_InventAgingValue` | TABLE | 302,079 | 9 |  |
| `dbo._test_vtb_inventaging` | TABLE | 279,724 | 44 |  |
| `dbo.tm_Customer` | TABLE | 105,358 | 13 |  |
| `dbo.vtb_ReplenishmentPlan` | TABLE | 77,585 | 32 |  |
| `dbo.tm_ItemBatch` | TABLE | 72,325 | 7 |  |
| `dbo.tm_ItemCoverage` | TABLE | 36,234 | 19 |  |
| `dbo.tm_MainAccount` | TABLE | 23,418 | 7 |  |
| `dbo.tm_Vendor` | TABLE | 23,069 | 13 |  |
| `tmp._UpdateRec` | TABLE | 14,075 | 139 |  |
| `dbo.tb_InventPlannedPO` | TABLE | 7,640 | 19 |  |
| `dbo.tm_Warehouse` | TABLE | 3,919 | 8 |  |
| `dbo.tb_WHTTrans` | TABLE | 1,556 | 22 |  |
| `tmp.tb_CostperUnit_PurchReceipt` | TABLE | 1,141 | 4 |  |
| `tmp.MT_RLSUser` | TABLE | 96 | 6 |  |
| `dbo.tm_Site` | TABLE | 24 | 6 |  |
| `rls.UserAccess` | TABLE | 8 | 2 |  |
| `tmp.MT_RLSUser2` | TABLE | 1 | 6 | Company, LocationId, User |
| `dbo._IndexBackupLog` | TABLE | 0 | 9 | LogID |
| `dbo.tb_VoucherTrans` | TABLE | 0 | 40 |  |
| `dbo.vtb_InventAgingValue` | TABLE | 0 | 9 |  |
| `dbo.vtb_InventAgingReceipt` | TABLE | 0 | 10 |  |
| `dbo.vtb_InventAgingReceiptNonSerial` | TABLE | 0 | 11 |  |
| `dbo.vtb_InvoiceByPurchaseLine` | TABLE | 0 | 10 |  |
| `tmp._UpdateRec_2` | TABLE | 0 | 125 |  |
| `dbo.vtb_VendorForNoSerialItem` | TABLE | 0 | 13 |  |
| `dbo.vtb_VendorBySerial` | TABLE | 0 | 14 |  |
| `dbo.vtb_TrainingApple` | TABLE | 0 | 15 |  |
| `dbo.vtb_SalesCostDiff` | TABLE | 0 | 25 |  |
| `tmp.vtb_InventAgingFirstReceiptBySite` | TABLE | 0 | 6 |  |
| `tmp.vtb_KeyValueCheck` | TABLE | 0 | 7 |  |
| `dbo.View_SaleLinewithCostandStock` | VIEW | – | 69 |  |
| `dbo.vCost_FC` | VIEW | – | 7 |  |
| `dbo.vGlobalCalendar` | VIEW | – | 2 |  |
| `dbo.vInventAgingInventTransPhysicalTransaction` | VIEW | – | 27 |  |
| `dbo.vInventAgingInventValueReportView` | VIEW | – | 24 |  |
| `dbo.vInventAgingPhysicalBalance` | VIEW | – | 22 |  |
| `dbo.vInventAgingPhysicalTransaction` | VIEW | – | 24 |  |
| `dbo.vInventAgingQtyReportView` | VIEW | – | 23 |  |
| `dbo.vInventAgingReceiptView` | VIEW | – | 23 |  |
| `dbo.vInventAgingValueReportView` | VIEW | – | 23 |  |
| `dbo.vInventValueFinancialBalance` | VIEW | – | 19 |  |
| `dbo.vInventValueFinancialTransaction` | VIEW | – | 22 |  |
| `dbo.vInventValuePhysicalAdjustment` | VIEW | – | 25 |  |
| `dbo.vInventValuePhysicalAndFinancialSettlement` | VIEW | – | 32 |  |
| `dbo.vInventValuePhysicalBalance` | VIEW | – | 19 |  |
| `dbo.vInventValuePhysicalReversed` | VIEW | – | 22 |  |
| `dbo.vInventValuePhysicalTransaction` | VIEW | – | 22 |  |
| `dbo.vInventValueReportView` | VIEW | – | 13 |  |
| `dbo.vInventValueTransUnionAll` | VIEW | – | 21 |  |
| `dbo.vPOReceiptPricePerUnit_Batch` | VIEW | – | 6 |  |
| `dbo.vPOReceiptPricePerUnit_NoSerial` | VIEW | – | 5 |  |
| `dbo.vPOReceiptPricePerUnit_Serial` | VIEW | – | 6 |  |
| `dbo.vUnitConversion` | VIEW | – | 3 |  |
| `dbo.veiw_vtb_SalesLineWithCost__drph_Today` | VIEW | – | 78 |  |
| `dbo.veiw_vtb_SalesLineWithCost_dou7_Today` | VIEW | – | 79 |  |
| `dbo.view_itec_payment` | VIEW | – | 6 |  |

[[DB Catalog]] · [[D365 syndpdev001 - Query Guide]] · [[D365 syndpdev001 - Lookups]]
