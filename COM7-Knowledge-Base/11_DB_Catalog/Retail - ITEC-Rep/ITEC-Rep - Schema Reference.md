# ITEC-Rep - Schema Reference

> **สร้างอัตโนมัติ** จาก `_data/` ในโฟลเดอร์นี้ · snapshot 2026-11-18 · profile 2026-11-18
> สร้างใหม่: `python scripts/dbdoc/catalog.py --db itec_rep` → `profile.py --db itec_rep` → `render_md.py` · **วิธี query / join / ข้อควรระวัง → [[ITEC-Rep - Query Guide]]**

| | |
|---|---|
| ฐาน | ITEC-Rep (SSSynced50) |
| Engine | mssql · Microsoft SQL Server 2017 (RTM) - 14.0.1000.169 (X64)  |
| เข้าถึง | `scripts/db.py` profile `itec` · database `SSSynced50` |
| ขนาด | 472 ตาราง · 8 view · 8,480 คอลัมน์ · 0 FK · แถวรวม ~8,318,292,436 |
| Profile | 21 ตารางสำคัญ (ตัวอย่างแถวล่าสุด ≤ 20,000) · lookup 25 ตาราง → [[ITEC-Rep - Lookups]] |

**อ่านตารางคอลัมน์**: `null%` = % แถวในตัวอย่างที่ว่าง (NULL / '') · `distinct` = ค่าไม่ซ้ำในตัวอย่าง · ค่า = ค่าที่พบบ่อย (รหัส/สถานะ) หรือช่วง min → max หรือรูปแบบ (mobile / id13 / email / thai / masked = % ของค่าที่ไม่ว่าง) · 🔒 = ข้อมูลส่วนบุคคล (ไม่เก็บค่า)

## ตารางสำคัญ

### `dbo.Sell`

แถว ~53,493,458 · PK `ID, Branch` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ID` 🔑 | int | 0 | 1,129 | 23576 → 381132 |
| `Branch` 🔑 | int | 0 | 524 | 5 → 2567 |
| `SOType` | int | 98 | 2 | 4.0 (98%) / 0.0 (2%) |
| `SOID` | int | 98 | 314 | 0.0 → 1774123.0 |
| `SOBranch` | int | 98 | 2 | 55.0 (98%) / 0.0 (2%) |
| `DocNo` | int | 0 | 14,416 | 10209 → 381132 |
| `DocDate` | datetime | 0 | 20,000 | 2007-07-18 17:20:18 → 2026-11-18 10:53:43 |
| `TaxDate` | datetime | 100 | 0 |  |
| `Version` | int | 0 | 3 | 1 (99%) / 2 (1%) / 3 (0%) |
| `SellType` | int | 0 | 1 | 1 (100%) |
| `CusCode` 🔒 | varchar(20) | 0 | 113 | len ~5 |
| `DocRef` | varchar(30) | 0 | 19,932 | len ~16 |
| `CRDay` | int | 0 | 9 | 0 (97%) / 30 (2%) / 60 (1%) / 3 (0%) / 7 (0%) / 1 (0%) / 2 (0%) / 365 (0%) |
| `PriceType` | int | 0 | 3 | 1 (100%) / 0 (0%) / 2 (0%) |
| `DiscountType` | int | 0 | 1 | 0 (100%) |
| `Discount` | money | 0 | 2 | 0.0 (100%) / 50.0 (0%) |
| `DiscountValue` | money | 0 | 2,189 | -49.0 → 62900.0 |
| `TaxType` | int | 0 | 1 | 0 (100%) |
| `Tax` | money | 0 | 1 | 0.0 (100%) |
| `TaxValue` | money | 0 | 1 | 0.0 (100%) |
| `VAT` | money | 0 | 1 | 7.0 (100%) |
| `VATValue` | money | 0 | 5,444 | 0.0 → 77490.0 |
| `SPBPMTItem` | money | 0 | 6,415 | 0.0 → 1184490.0 |
| `SPBPMTBill` | money | 0 | 6,415 | 0.0 → 1184490.0 |
| `SumPrice` | money | 0 | 5,436 | 0.0 → 1184490.0 |
| `SPBPMTItemBV` | money | 0 | 6,427 | 0.0 → 1107000.0 |
| `SPBPMTBillBV` | money | 0 | 6,427 | 0.0 → 1107000.0 |
| `PAD` | money | 0 | 5,435 | 0.0 → 1184490.0 |
| `TotalPrice` | money | 0 | 5,435 | 0.0 → 1184490.0 |
| `PayInfo` | varchar(200) | 4 | 1,611 | id13 65% · len ~15 |
| `OfficerID` | int | 0 | 4,091 | 1 → 36647 |
| `Approve` | int | 0 | 1 | 0 (100%) |
| `Comment` 🔒 | varchar(300) | 81 | 3,433 | mobile 20% · digits_only 37% · thai 21% · len ~22 |
| `Finish` | int | 0 | 2 | 1 (99%) / 0 (1%) |
| `FinishTime` | datetime | 0 | 19,894 | 2017-11-24 10:37:18 → 2026-11-18 10:53:43 |
| `FormType` | int | 0 | 5 | 2 (96%) / 3 (2%) / 5 (2%) / 0 (0%) / 7 (0%) |
| `PMTType` | int | 0 | 1 | 0 (100%) |
| `PMT` | int | 0 | 1 | 0 (100%) |
| `Project` | int | 0 | 2 | 0 (99%) / 1 (1%) |
| `Chanel` | int | 100 | 0 |  |
| `Status` | int | 0 | 2 | 0 (98%) / 1 (2%) |
| `CrOff` | int | 0 | 2,863 | 1 → 36450 |
| `CrTime` | datetime | 0 | 19,998 | 2007-07-18 17:22:43 → 2026-11-18 10:53:43 |
| `UOff` | int | 0 | 2,815 | 1 → 36450 |
| `UTime` | datetime | 0 | 19,996 | 2007-07-25 16:19:43 → 2026-11-18 10:53:46 |
| `RepTime` | datetime | 0 | 19,998 | 2007-07-18 17:22:43 → 2026-11-18 10:53:43 |
| `Counter` | int | 0 | 11,403 | 1 → 67206644 |
| `ETaxAPI` | int | 50 | 3 | 2.0 (63%) / 0.0 (30%) / 1.0 (6%) |

### `dbo.SellItem`

แถว ~143,203,095 · PK `ID, Branch, Product, Serial, CID, CBranch, TType, TID, SProduct, SSerial, SCID, SCBranch,…` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ID` 🔑 | int | 0 | 1,014 | 4 → 273963 |
| `Branch` 🔑 | int | 0 | 911 | 4 → 3057 |
| `Product` 🔑 | varchar(40) | 0 | 5,948 | id13 50% · digits_only 83% · len ~12 |
| `Serial` 🔑 🔒 | varchar(40) | 0 | 5,797 | digits_only 17% · len ~7 |
| `CID` 🔑 | int | 0 | 12,450 | 0 → 387974 |
| `CBranch` 🔑 | int | 0 | 857 | 0 → 3057 |
| `TType` 🔑 | int | 0 | 5 | 18 (87%) / 174 (6%) / 0 (4%) / 73 (3%) / 66 (0%) |
| `TID` 🔑 | int | 0 | 11,854 | 0 → 433972 |
| `SProduct` 🔑 | varchar(40) | 0 | 1 | NULL (100%) |
| `SSerial` 🔑 🔒 | varchar(40) | 0 | 1 | len ~4 |
| `SCID` 🔑 | int | 0 | 1 | 0 (100%) |
| `SCBranch` 🔑 | int | 0 | 1 | 0 (100%) |
| `STType` 🔑 | int | 0 | 1 | 0 (100%) |
| `STID` 🔑 | int | 0 | 1 | 0 (100%) |
| `RowNo` | int | 0 | 150 | 1 → 1341 |
| `Number` | int | 0 | 15 | 1 (99%) / 2 (1%) / 3 (0%) / 5 (0%) / 4 (0%) / 9 (0%) / 6 (0%) / 8 (0%) |
| `PBPMTItem` | money | 0 | 1,121 | 0.0 → 118900.0 |
| `PBPMTBill` | money | 0 | 1,121 | 0.0 → 118900.0 |
| `DType` | int | 0 | 1 | 0 (100%) |
| `DRow` | money | 0 | 2,227 | -1140.12 → 35560.0 |
| `DValue` | money | 0 | 2,227 | -1140.12 → 35560.0 |
| `PRAD` | money | 0 | 3,398 | -0.01 → 105078.86 |
| `Price` | money | 0 | 3,401 | -0.01 → 105078.86 |
| `PBPMTItemBV` | money | 0 | 1,131 | 0.0 → 111121.5 |
| `PBPMTBillBV` | money | 0 | 1,131 | 0.0 → 111121.5 |
| `PAD` | money | 0 | 3,402 | -0.01 → 105078.86 |
| `PBV` | money | 0 | 3,404 | -0.01 → 98204.54 |
| `PAV` | money | 0 | 3,407 | -0.01 → 105078.86 |
| `CMT1` | money | 0 | 3,193 | 0.0 → 98433.0 |
| `CMT2` | money | 0 | 1,116 | 0.0 → 1000000.0 |
| `CMT3` | money | 0 | 888 | 0.0 → 1000000.0 |
| `CMT4` | money | 0 | 2,921 | -1.0 → 1000000.0 |
| `CMT5` | money | 0 | 1 | 0.0 (100%) |
| `PMT` | bigint | 0 | 3,965 | 0 → 1106749742 |
| `WTDays` | int | 0 | 58 | 0.0 → 9999.0 |
| `WTExpireDate` | datetime | 0 | 3,919 | 2012-07-10 00:00:00 → 2054-03-11 00:00:00 |
| `Status` | int | 0 | 1 | 0 (100%) |
| `CrOff` | int | 0 | 2,289 | 1 → 36331 |
| `CrTime` | datetime | 0 | 19,999 | 2007-07-12 14:41:24 → 2026-11-18 10:44:10 |
| `UOff` | int | 0 | 2,284 | 1 → 36331 |
| `UTime` | datetime | 0 | 19,999 | 2007-07-12 14:41:24 → 2026-11-18 10:44:10 |
| `RepTime` | datetime | 0 | 19,999 | 2007-07-12 14:41:24 → 2026-11-18 10:44:10 |
| `Counter` | int | 0 | 5 | 1 (100%) / 3639978 (0%) / 1684066 (0%) / 103757 (0%) / 6005256 (0%) |
| `RebateSell` | money | 0 | 148 | 0.0 → 12819.5389 |
| `FirstInSerial` 🔒 | varchar(40) | 97 | 554 | digits_only 62% · len ~15 |

### `dbo.CNCus`

แถว ~532,978 · PK `ID, Branch` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ID` 🔑 | int | 0 | 782 | 100 → 1681 |
| `Branch` 🔑 | int | 0 | 577 | 1 → 2613 |
| `DocNo` | int | 0 | 1,554 | 90 → 1679 |
| `DocDate` | datetime | 0 | 19,928 | 2007-06-14 15:55:43 → 2026-11-17 18:03:31 |
| `TaxDate` | datetime | 100 | 0 |  |
| `Version` | int | 0 | 4 | 1 (100%) / 2 (0%) / 3 (0%) / 4 (0%) |
| `CusCode` 🔒 | varchar(20) | 0 | 430 | len ~6 |
| `CusName` 🔒 | varchar(100) | 2 | 1 | masked 100% · len ~4 |
| `AddressL1` 🔒 | varchar(300) | 4 | 1 | masked 100% · len ~4 |
| `AddressL2` 🔒 | varchar(300) | 49 | 1 | masked 100% · len ~4 |
| `AddressL3` 🔒 | varchar(300) | 74 | 1 | masked 100% · len ~4 |
| `ZipCode` 🔒 | varchar(10) | 100 | 0 |  |
| `DocRef` | varchar(30) | 2 | 19,644 | len ~16 |
| `DateRef` | datetime | 100 | 0 |  |
| `PriceType` | int | 0 | 3 | 1 (98%) / 0 (2%) / 2 (0%) |
| `VAT` | money | 0 | 2 | 0.0 (100%) / 7.0 (0%) |
| `VATValue` | money | 0 | 5,730 | 0.0 → 282076.3047 |
| `SumPrice` | money | 0 | 4,575 | 0.0 → 4311737.7999 |
| `PBV` | money | 0 | 5,902 | 0.0 → 4029661.4952 |
| `TotalPrice` | money | 0 | 4,575 | 0.0 → 4311737.7999 |
| `PayInfo` | varchar(200) | 0 | 6,083 | len ~75 |
| `OfficerID` | int | 0 | 3,420 | 5 → 35524 |
| `Approve` | int | 0 | 1 | 0 (100%) |
| `Comment` 🔒 | varchar(300) | 44 | 8,848 | thai 81% · len ~35 |
| `Status` | int | 0 | 2 | 0 (99%) / 1 (1%) |
| `CrOff` | int | 0 | 1,973 | 0 → 35281 |
| `CrTime` | datetime | 0 | 20,000 | 2007-06-27 18:53:55 → 2026-11-17 18:06:31 |
| `UOff` | int | 0 | 1,961 | 0 → 35281 |
| `UTime` | datetime | 0 | 20,000 | 2007-06-27 18:53:55 → 2026-11-17 18:06:31 |
| `RepTime` | datetime | 0 | 20,000 | 2007-06-27 18:53:55 → 2026-11-17 18:06:31 |
| `Counter` | int | 0 | 16,388 | 1 → 804574 |
| `ETaxAPI` | int | 73 | 2 | 0.0 (69%) / 1.0 (31%) |

### `dbo.CNCusItem`

แถว ~994,261 · PK `ID, Branch, SellID, SellBranch, Product, Serial, CID, CBranch, TType, TID, SProduct, SSer…` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ID` 🔑 | int | 0 | 565 | 118 → 2350 |
| `Branch` 🔑 | int | 0 | 511 | 1 → 2613 |
| `SellID` 🔑 | int | 0 | 10,213 | 14 → 2099470 |
| `SellBranch` 🔑 | int | 0 | 545 | 1 → 2720 |
| `Product` 🔑 | varchar(40) | 0 | 8,644 | id13 52% · digits_only 79% · len ~12 |
| `Serial` 🔑 🔒 | varchar(40) | 0 | 25 | len ~4 |
| `CID` 🔑 | int | 0 | 43 | 0 → 209749 |
| `CBranch` 🔑 | int | 0 | 3 | 0 (100%) / 4 (0%) / 5 (0%) |
| `TType` 🔑 | int | 0 | 4 | 0 (100%) / 18 (0%) / 73 (0%) / 174 (0%) |
| `TID` 🔑 | int | 0 | 43 | 0 → 197876 |
| `SProduct` 🔑 | varchar(40) | 0 | 1 | NULL (100%) |
| `SSerial` 🔑 🔒 | varchar(40) | 0 | 1 | len ~4 |
| `SCID` 🔑 | int | 0 | 1 | 0 (100%) |
| `SCBranch` 🔑 | int | 0 | 1 | 0 (100%) |
| `STType` 🔑 | int | 0 | 1 | 0 (100%) |
| `STID` 🔑 | int | 0 | 1 | 0 (100%) |
| `SellNumber` | int | 0 | 52 | 1 → 910 |
| `ReturnNumber` | int | 0 | 44 | 0 → 388 |
| `SellPAV` | money | 0 | 5,363 | 0.0 → 232655.0 |
| `SumSellPAV` | money | 0 | 5,575 | 0.0 → 4345600.0 |
| `RemainCNPrice` | money | 0 | 5,584 | 0.0 → 4345600.0 |
| `PriceType` | int | 0 | 3 | 1 (99%) / 0 (1%) / 2 (0%) |
| `Price` | money | 0 | 5,508 | 0.0 → 4345600.0 |
| `PBV` | money | 0 | 6,019 | 0.0 → 4061308.4112 |
| `PAV` | money | 0 | 5,508 | 0.0 → 4345600.0 |
| `Status` | int | 0 | 1 | 0 (100%) |
| `CrOff` | int | 0 | 1,528 | 0 → 35661 |
| `CrTime` | datetime | 0 | 20,000 | 2007-06-29 14:22:31 → 2026-11-17 13:44:32 |
| `UOff` | int | 0 | 1,531 | 0 → 35661 |
| `UTime` | datetime | 0 | 20,000 | 2007-06-29 14:22:31 → 2026-11-17 13:44:32 |
| `RepTime` | datetime | 0 | 20,000 | 2007-06-29 14:22:31 → 2026-11-17 13:44:32 |
| `Counter` | int | 0 | 8,407 | 0 → 742935 |

### `dbo.Customer2`

แถว ~24,885,117 · PK `CusCode` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `CusCode` 🔑 🔒 | varchar(20) | 0 | 20,000 | mobile 37% · digits_only 36% · len ~12 |
| `Name` 🔒 | varchar(100) | 0 | 12,608 | thai 90% · len ~8 |
| `Surname` 🔒 | varchar(100) | 0 | 105 | thai 86% · masked 100% · len ~7 |
| `Tel` 🔒 | varchar(200) | 2 | 14 | masked 100% · len ~7 |
| `Email` 🔒 | varchar(200) | 6 | 64 | masked 100% · len ~7 |
| `SendSuccess` | int | 88 | 1 | 0.0 (100%) |
| `SendFail` | int | 88 | 1 | 0.0 (100%) |
| `ZipCode` 🔒 | varchar(10) | 22 | 1 | masked 100% · len ~4 |
| `TaxNo` 🔒 | varchar(50) | 7 | 1 | masked 100% · len ~4 |
| `NameTax` | varchar(200) | 1 | 1 | xxxx (100%) |
| `AddTaxL1` | varchar(200) | 4 | 1 | xxxx (100%) |
| `AddTaxL2` | varchar(200) | 79 | 1 | xxxx (100%) |
| `AddTaxL3` | varchar(200) | 88 | 1 | xxxx (100%) |
| `ZipTax` 🔒 | varchar(10) | 43 | 1 | masked 100% · len ~4 |
| `NameCur` | varchar(200) | 95 | 1 | xxxx (100%) |
| `AddCurL1` 🔒 | varchar(200) | 95 | 1 | masked 100% · len ~4 |
| `AddCurL2` 🔒 | varchar(200) | 96 | 1 | masked 100% · len ~4 |
| `AddCurL3` 🔒 | varchar(200) | 95 | 1 | masked 100% · len ~4 |
| `ZipCur` 🔒 | varchar(10) | 95 | 1 | masked 100% · len ~4 |
| `Gender` | int | 0 | 1 | 0 (100%) |
| `HBD` 🔒 | datetime | 83 | 1 |  |
| `AgeRange` | int | 0 | 1 | 0 (100%) |
| `Age` | int | 0 | 1 | 0 (100%) |
| `Branch` | int | 0 | 1 | 0 (100%) |
| `Comment` 🔒 | varchar(300) | 100 | 1 | masked 100% · len ~4 |
| `PointBahtID` | int | 0 | 1 | 0 (100%) |
| `Status` | int | 0 | 1 | 0 (100%) |
| `CrOff` | int | 0 | 1 | 0 (100%) |
| `CrTime` | datetime | 0 | 1 | 1900-01-01 00:00:00 → 1900-01-01 00:00:00 |
| `UOff` | int | 0 | 1 | 0 (100%) |
| `UTime` | datetime | 0 | 1 | 1900-01-01 00:00:00 → 1900-01-01 00:00:00 |
| `RepTime` | datetime | 0 | 1 | 1900-01-01 00:00:00 → 1900-01-01 00:00:00 |
| `Counter` | int | 0 | 1 | 0 (100%) |
| `TelPending` 🔒 | varchar(200) | 98 | 1 | masked 100% · len ~4 |
| `EmailPending` 🔒 | varchar(200) | 56 | 1 | masked 100% · len ~4 |
| `CitizenNo` 🔒 | varchar(50) | 45 | 1 | masked 100% · len ~4 |
| `CusVersion` | int | 44 | 1 | 0.0 (100%) |
| `Career` | varchar(200) | 39 | 1 | xxxx (100%) |
| `CusCompany` | varchar(100) | 95 | 1 | xxxx (100%) |
| `ConsentPersonal` | int | 9 | 1 | 0.0 (100%) |
| `ConsentProduct` | int | 9 | 1 | 0.0 (100%) |
| `ConsentPromotion` | int | 9 | 1 | 0.0 (100%) |
| `CRMID` 🔒 | varchar(50) | 46 | 10,646 | len ~13 |
| `CRMTier` | varchar(50) | 100 | 0 |  |

### `dbo.Cus2Address`

แถว ~6,908,832 · PK `CusCode, No` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `CusCode` 🔑 🔒 | varchar(20) | 0 | 19,979 | mobile 90% · digits_only 96% · len ~10 |
| `No` 🔑 | int | 0 | 3 | 1 (100%) / 2 (0%) / 3 (0%) |
| `AddL1` | varchar(200) | 18 | 13,743 | thai 83% · len ~23 |
| `AddL2` | varchar(200) | 48 | 6,201 | thai 94% · len ~18 |
| `AddL3` | varchar(200) | 72 | 1,255 | thai 92% · len ~11 |
| `ZoneID` | int | 100 | 0 |  |
| `Status` | int | 0 | 1 | 0 (100%) |
| `CrOff` | int | 0 | 2,741 | 1 → 24447 |
| `CrTime` | datetime | 0 | 157 | 2018-05-30 08:29:34 → 2024-11-15 14:51:43 |
| `UOff` | int | 0 | 2,669 | 1 → 24447 |
| `UTime` | datetime | 0 | 157 | 2018-05-30 08:29:34 → 2024-11-15 14:51:43 |
| `RepTime` | datetime | 0 | 157 | 2018-05-30 08:29:34 → 2024-11-15 14:51:43 |
| `Counter` | int | 0 | 15,705 | 0 → 19668677 |

### `dbo.Cus2Sell`

แถว ~42,422,047 · PK `CusCode, SellID, SellBranch` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `CusCode` 🔑 🔒 | varchar(20) | 0 | 9,747 | mobile 60% · digits_only 54% · len ~11 |
| `SellID` 🔑 | int | 0 | 18,659 | 1 → 3043374 |
| `SellBranch` 🔑 | int | 0 | 1,290 | 9 → 3109 |
| `InvNo` | varchar(30) | 19 | 15,903 | id13 7% · len ~16 |
| `SellDocRef` | varchar(30) | 0 | 19,997 | id13 7% · len ~16 |
| `PriceType` | int | 0 | 2 | 1 (100%) / 0 (0%) |
| `Status` | int | 0 | 1 | 0 (100%) |
| `CrOff` | int | 0 | 3,426 | 1 → 36008 |
| `CrTime` | datetime | 0 | 20,000 | 2010-04-01 19:39:28 → 2026-11-17 19:49:14 |
| `UOff` | int | 0 | 3,426 | 1 → 36008 |
| `UTime` | datetime | 0 | 20,000 | 2010-04-01 19:39:28 → 2026-11-17 19:49:14 |
| `RepTime` | datetime | 0 | 20,000 | 2010-04-01 19:39:28 → 2026-11-17 19:49:14 |
| `Counter` | int | 0 | 454 | 1 → 7077479 |

### `dbo.Customer`

แถว ~44,151 · PK `CusCode` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `CusCode` 🔑 🔒 | varchar(20) | 0 | 20,000 | digits_only 25% · len ~7 |
| `CusType` | int | 0 | 12 | 1 (61%) / 3 (21%) / 2 (16%) / 12 (1%) / 4 (0%) / 13 (0%) / 9 (0%) / 5 (0%) |
| `CusGroup` | int | 0 | 5 | 1 (88%) / 4 (12%) / 3 (0%) / 2 (0%) / 5 (0%) |
| `BusiType` | varchar(100) | 100 | 1 | xxxx (100%) |
| `ZoneID` | int | 0 | 1 | 0 (100%) |
| `Title` | varchar(30) | 100 | 1 | xxxx (100%) |
| `Name` 🔒 | varchar(100) | 0 | 18,302 | thai 91% · len ~25 |
| `NickName` 🔒 | varchar(50) | 99 | 1 | masked 100% · len ~4 |
| `Surname` 🔒 | varchar(100) | 0 | 1 | masked 100% · len ~4 |
| `Gender` | int | 0 | 1 | 0 (100%) |
| `CitizenNo` 🔒 | varchar(50) | 100 | 1 | masked 100% · len ~4 |
| `TaxNo` 🔒 | varchar(50) | 76 | 1 | masked 100% · len ~4 |
| `Email` 🔒 | varchar(200) | 98 | 1 | masked 100% · len ~4 |
| `STAddL1` | varchar(200) | 23 | 1 | xxxx (100%) |
| `STAddL2` | varchar(200) | 63 | 1 | xxxx (100%) |
| `STAddL3` | varchar(200) | 80 | 1 | xxxx (100%) |
| `STZipCode` 🔒 | varchar(10) | 78 | 1 | masked 100% · len ~4 |
| `STTel` 🔒 | varchar(200) | 56 | 1 | masked 100% · len ~4 |
| `STFax` 🔒 | varchar(100) | 100 | 1 | masked 100% · len ~4 |
| `STHP` | varchar(100) | 99 | 1 | xxxx (100%) |
| `DocAddL1` | varchar(200) | 41 | 1 | xxxx (100%) |
| `DocAddL2` | varchar(200) | 77 | 1 | xxxx (100%) |
| `DocAddL3` | varchar(200) | 80 | 1 | xxxx (100%) |
| `DocZipCode` 🔒 | varchar(10) | 78 | 1 | masked 100% · len ~4 |
| `DocTel` 🔒 | varchar(200) | 70 | 1 | masked 100% · len ~4 |
| `DocFax` 🔒 | varchar(100) | 100 | 1 | masked 100% · len ~4 |
| `DocHP` | varchar(100) | 100 | 1 | xxxx (100%) |
| `TaxAddL1` | varchar(200) | 20 | 1 | xxxx (100%) |
| `TaxAddL2` | varchar(200) | 72 | 1 | xxxx (100%) |
| `TaxAddL3` | varchar(200) | 80 | 1 | xxxx (100%) |
| `TaxZipCode` 🔒 | varchar(10) | 78 | 1 | masked 100% · len ~4 |
| `TaxTel` 🔒 | varchar(200) | 64 | 1 | masked 100% · len ~4 |
| `TaxFax` 🔒 | varchar(100) | 100 | 1 | masked 100% · len ~4 |
| `TaxHP` | varchar(100) | 100 | 1 | xxxx (100%) |
| `RefID` | int | 100 | 1 | 0.0 (100%) |
| `RefCode` | varchar(50) | 100 | 1 | xxxx (100%) |
| `EmpName` | varchar(100) | 100 | 1 | xxxx (100%) |
| `Contact` 🔒 | varchar(200) | 81 | 1 | masked 100% · len ~4 |
| `SalePerson` | varchar(100) | 100 | 1 | xxxx (100%) |
| `Income` | money | 0 | 1 | 0.0 (100%) |
| `HBD` 🔒 | datetime | 100 | 1 |  |
| `Age` | int | 100 | 1 | 0.0 (100%) |
| `Hobby` | varchar(200) | 100 | 0 |  |
| `Occupation` | varchar(100) | 78 | 1 | xxxx (100%) |
| `IsMember` | int | 0 | 1 | 0 (100%) |
| `MemberCode` | varchar(30) | 100 | 1 | xxxx (100%) |
| `MemberSince` | datetime | 100 | 1 | 1900-01-01 00:00:00 → 1900-01-01 00:00:00 |
| `MemberExpire` | datetime | 100 | 0 |  |
| `MemberDiscount` | money | 0 | 1 | 0.0 (100%) |
| `StatusDay` | int | 0 | 1 | 0 (100%) |
| `CreditDay` | int | 0 | 1 | 0 (100%) |
| `StatusLimit` | int | 0 | 1 | 0 (100%) |
| `CreditLimit` | money | 0 | 1 | 0.0 (100%) |
| `CreditRemain` | money | 0 | 1 | 0.0 (100%) |
| `PriceLevel` | int | 0 | 1 | 0 (100%) |
| `MaxCreditDaySale` | int | 86 | 1 | 0.0 (100%) |
| `OfficerID` | int | 0 | 1 | 0 (100%) |
| `Comment` 🔒 | varchar(300) | 75 | 1 | masked 100% · len ~4 |
| `Account` | varchar(20) | 100 | 1 | xxxx (100%) |
| `Color` | varchar(100) | 100 | 1 | xxxx (100%) |
| `DrAcc` | int | 100 | 0 |  |
| `CrAcc` | int | 100 | 0 |  |
| `PointBahtID` | int | 0 | 1 | 0 (100%) |
| `Status` | int | 0 | 1 | 0 (100%) |
| `CrOff` | int | 0 | 1 | 0 (100%) |
| `CrTime` | datetime | 0 | 1 | 1900-01-01 00:00:00 → 1900-01-01 00:00:00 |
| `UOff` | int | 0 | 1 | 0 (100%) |
| `UTime` | datetime | 0 | 1 | 1900-01-01 00:00:00 → 1900-01-01 00:00:00 |
| `RepTime` | datetime | 0 | 1 | 1900-01-01 00:00:00 → 1900-01-01 00:00:00 |
| `Counter` | int | 0 | 1 | 0 (100%) |
| `DEPCusID` | varchar(50) | 99 | 1 | xxxx (100%) |

### `dbo.Product`

แถว ~221,205 · PK `Product` · ตัวอย่าง 8,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `Product` 🔑 | varchar(40) | 0 | 8,000 | id13 64% · digits_only 75% · len ~13 |
| `SupplierCode` | varchar(40) | 26 | 348 | len ~6 |
| `Name` 🔒 | varchar(200) | 0 | 7,861 | thai 8% · len ~47 |
| `Unit` | varchar(15) | 0 | 19 | pcs. (80%) / pcs (14%) / หน่วย (2%) / PCS (2%) / Pcs (1%) / piece (0%) / psc. (0%) / 1 (0%) |
| `MDisType` | int | 0 | 1 | 0 (100%) |
| `MDisValue` | money | 0 | 2 | 0.0 (100%) / 1.0 (0%) |
| `VAT` | int | 0 | 2 | 0 (99%) / 1 (1%) |
| `ProductType` | int | 0 | 3 | 0 (98%) / 6 (1%) / 1 (1%) |
| `AttributeSetID` | int | 0 | 118 | 0 → 212 |
| `CategoryID` | int | 0 | 115 | 1 → 163 |
| `Brand` | varchar(50) | 3 | 519 | len ~6 |
| `Model` | varchar(100) | 43 | 3,214 | len ~15 |
| `Specification` | varchar(200) | 88 | 403 | thai 29% · len ~38 |
| `Info1` | varchar(100) | 4 | 500 | len ~4 |
| `Info2` | varchar(100) | 5 | 433 | len ~3 |
| `Info3` | varchar(100) | 5 | 428 | len ~3 |
| `Info4` | varchar(100) | 5 | 384 | len ~3 |
| `Info5` | varchar(100) | 5 | 357 | len ~3 |
| `Info6` | varchar(100) | 5 | 571 | len ~4 |
| `Info7` | varchar(100) | 3 | 225 | digits_only 34% · len ~5 |
| `Info8` | varchar(100) | 3 | 592 | len ~14 |
| `Benefit1` | varchar(300) | 5 | 2,402 | thai 45% · len ~37 |
| `Benefit2` | varchar(300) | 5 | 2,267 | thai 42% · len ~35 |
| `Benefit3` | varchar(300) | 5 | 2,088 | thai 41% · len ~32 |
| `WarranteeOption` | varchar(100) | 22 | 4 | Etc. (98%) / Onsite Service (1%) / Local Warranty (1%) / Worldwide Warranty (0%) |
| `WarranteeDetail` 🔒 | varchar(300) | 96 | 102 | thai 51% · len ~36 |
| `PictureLocation` | varchar(200) | 50 | 13 | png (53%) / jpg (31%) / bmp (8%) / JPG (6%) / gif (1%) / jpeg (0%) / BMP (0%) / D:\PM\Picture NB\Acer\AS4930.… |
| `PMID` | int | 0 | 161 | 0 → 33770 |
| `EOL` | int | 0 | 2 | 1 (65%) / 0 (35%) |
| `NoPrint` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `PrintPrice` | money | 0 | 11 | 0.0 (100%) / 26900.0 (0%) / 7900.0 (0%) / 24900.0 (0%) / 34900.0 (0%) / 28900.0 (0%) / 190.0 (0%) / 1390.0 (0… |
| `Percent3` | money | 0 | 1 | 0.0 (100%) |
| `Percent6` | money | 0 | 1 | 0.0 (100%) |
| `Percent12` | money | 0 | 1 | 0.0 (100%) |
| `LeadTime` | int | 65 | 17 | 0.0 → 1000.0 |
| `DrAcc` | int | 100 | 0 |  |
| `CrAcc` | int | 100 | 0 |  |
| `Weight` | money | 0 | 300 | 0.0 → 50.0 |
| `Width` | money | 16 | 548 | 0.0 → 1000.0 |
| `Depth` | money | 16 | 487 | 0.0 → 659.0 |
| `Height` | money | 16 | 535 | 0.0 → 1000.0 |
| `NotGenAutoST` | int | 16 | 2 | 0.0 (100%) / 1.0 (0%) |
| `ExceptWT` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `EstimateP` | money | 0 | 2 | 0.0 (100%) / 1.0 (0%) |
| `DutyP` | money | 0 | 2 | 0.0 (100%) / 1.0 (0%) |
| `D30` | money | 3 | 1 | 100.0 (100%) |
| `D60` | money | 3 | 1 | 100.0 (100%) |
| `D90` | money | 3 | 1 | 100.0 (100%) |
| `D120` | money | 3 | 3 | 100.0 (100%) / 10.0 (0%) / 90.0 (0%) |
| `D121Up` | money | 3 | 3 | 100.0 (100%) / 20.0 (0%) / 80.0 (0%) |
| `DaySelectType` | int | 100 | 0 |  |
| `DecPercent` | money | 100 | 0 |  |
| `DecSetPrice` | money | 100 | 0 |  |
| `SPOffID` | int | 99 | 1 | 0.0 (100%) |
| `SPTime` | datetime | 100 | 0 |  |
| `CusWTDays` | int | 4 | 41 | 0.0 → 11652.0 |
| `UCusWTDaysTime` | datetime | 8 | 7,348 | 2010-12-13 14:12:58 → 2026-11-17 13:46:34 |
| `SupWTDays` | int | 4 | 41 | 0.0 → 11652.0 |
| `Rebate` | money | 5 | 1 | 0.0 (100%) |
| `VATCode` | varchar(20) | 100 | 0 |  |
| `MinStock` | int | 5 | 2 | 0.0 (100%) / 2.0 (0%) |
| `Point` | int | 99 | 6 | 1.0 (83%) / 0.0 (9%) / 8.0 (2%) / 57.0 (2%) / 10.0 (2%) / 61.0 (2%) |
| `PointExpDays` | int | 100 | 2 | 1.0 (65%) / 0.0 (35%) |
| `CurCost` | money | 0 | 2,259 | -1.0 → 1000000.0 |
| `Spacial` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `FAMainGroup` | varchar(3) | 99 | 1 | ACC (100%) |
| `ScanSN` | int | 0 | 3 | 0 (45%) / 1 (39%) / -1 (16%) |
| `ConsignPercent` | money | 16 | 2 | 0.0 (100%) / 1.0 (0%) |
| `RunRateCenter` | int | 0 | 2 | 0 (99%) / 1 (1%) |
| `Series` | varchar(50) | 100 | 26 | len ~16 |
| `Description` | varchar(1000) | 55 | 2,569 | thai 95% · len ~283 |
| `PackagingWeight` | money | 47 | 383 | 0.0 → 550.0 |
| `PackagingWidth` | money | 47 | 402 | 0.0 → 605.0 |
| `PackagingDepth` | money | 47 | 371 | 0.0 → 311.0 |
| `PackagingHeight` | money | 47 | 398 | 0.0 → 492.0 |
| `PackagingType` | varchar(50) | 66 | 5 |  (98%) / Box (2%) / Piece (0%) / Retail Box (0%) / Bulk (0%) |
| `SVLocation` | varchar(300) | 99 | 30 | thai 80% · len ~74 |
| `SVTel` 🔒 | varchar(100) | 98 | 31 | thai 5% · len ~17 |
| `SVUrl` 🔒 | varchar(100) | 99 | 23 | email 29% · len ~24 |
| `ExchangeServiceSKU` | varchar(100) | 100 | 1 | N/A (100%) |
| `CreditStyle` | int | 22 | 2 | 0.0 (99%) / 1.0 (1%) |
| `ConsignmentStyle` | int | 22 | 2 | 0.0 (100%) / 1.0 (0%) |
| `GrossProfit` | money | 55 | 6 | 0.0 (99%) / 40.0 (0%) / 30.0 (0%) / 20.0 (0%) / 25.0 (0%) / 33.0 (0%) |
| `USupCode` | varchar(20) | 98 | 29 | len ~6 |
| `USupTime` | datetime | 98 | 157 | 2015-05-15 17:27:01 → 2016-02-19 11:38:25 |
| `MaxPRR` | int | 0 | 1 | -1 (100%) |
| `Status` | int | 0 | 2 | 0 (73%) / 1 (27%) |
| `CrOff` | int | 0 | 137 | 1 → 28984 |
| `CrTime` | datetime | 0 | 7,882 | 2002-10-28 21:47:33 → 2026-11-17 13:46:34 |
| `UOff` | int | 0 | 80 | 1 → 33968 |
| `UTime` | datetime | 0 | 7,925 | 2007-06-05 05:59:39 → 2026-11-17 17:18:46 |
| `RepTime` | datetime | 0 | 7,718 | 2007-06-05 05:59:39 → 2026-11-17 13:46:34 |
| `Counter` | int | 0 | 207 | 1 → 2222702 |
| `ManualLock` | int | 22 | 2 | 0.0 (98%) / 1.0 (2%) |
| `auto_distribution_replenishment_trigger_percentage` | decimal | 0 | 2 | 100.0 (100%) / 0.0 (0%) |
| `IsEnroll` | int | 100 | 0 |  |

### `dbo.Category`

แถว ~167 · PK `ID` · ตัวอย่าง 167 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ID` 🔑 | int | 0 | 167 | -1 → 166 |
| `Name` 🔒 | varchar(50) | 0 | 167 | len ~13 |
| `GroupCatID` | int | 0 | 21 | 0 → 35 |
| `Detail` 🔒 | varchar(300) | 5 | 151 | len ~13 |
| `Comment` 🔒 | varchar(300) | 41 | 97 | thai 99% · len ~17 |
| `WeightDefault` | money | 0 | 1 | 0.0 (100%) |
| `SZCode` | varchar(20) | 10 | 5 | ZoneA (75%) / ZoneC (11%) / ZoneB (11%) / Zone-Reserve (2%) / reserve (1%) |
| `PrintPrice` | int | 0 | 2 | 0 (87%) / 1 (13%) |
| `Status` | int | 0 | 2 | 0 (95%) / 1 (5%) |
| `CrOff` | int | 0 | 18 | 1 → 12147 |
| `CrTime` | datetime | 0 | 167 | 2007-06-05 05:59:37 → 2026-02-19 09:46:28 |
| `UOff` | int | 0 | 5 | 1822 (43%) / 252 (38%) / 11835 (16%) / 12147 (3%) / 1 (1%) |
| `UTime` | datetime | 0 | 167 | 2007-06-05 14:23:26 → 2026-02-19 09:46:57 |
| `RepTime` | datetime | 0 | 167 | 2007-06-05 05:59:37 → 2026-02-19 09:46:28 |
| `Counter` | int | 0 | 165 | 1 → 2686 |

### `dbo.Branch`

แถว ~3,394 · PK `ID` · ตัวอย่าง 3,394 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ID` 🔑 | int | 0 | 3,394 | 1 → 3394 |
| `Name` 🔒 | varchar(200) | 0 | 3,394 | thai 48% · len ~43 |
| `ZoneID` | int | 0 | 28 | 0 → 60 |
| `ShortName` | varchar(30) | 0 | 3,333 | thai 45% · len ~22 |
| `Address` 🔒 | varchar(300) | 2 | 2,985 | thai 100% · len ~95 |
| `Tel` 🔒 | varchar(200) | 12 | 2,622 | mobile 73% · len ~16 |
| `Fax` 🔒 | varchar(100) | 100 | 15 | len ~9 |
| `Detail` 🔒 | varchar(300) | 88 | 364 | thai 59% · len ~28 |
| `Comment` 🔒 | varchar(300) | 96 | 146 | mobile 11% · thai 76% · len ~31 |
| `PText1` | varchar(200) | 78 | 752 | len ~22 |
| `PText2` | varchar(200) | 60 | 1,060 | thai 79% · len ~31 |
| `PText3` | varchar(200) | 31 | 36 | len ~9 |
| `PText4` | varchar(200) | 96 | 75 | thai 50% · len ~12 |
| `PText5` | varchar(200) | 7 | 291 | len ~7 |
| `ShipToAccount` | varchar(50) | 99 | 19 | 0000493826 (14%) / 0000494069 (5%) / 0000494056 (5%) / 0000494064 (5%) / 0001042717 (5%) / 0001014638 (5%) / … |
| `BGSPID` | int | 0 | 32 | 0 → 776 |
| `BGSTOutID` | int | 0 | 3,394 | 0 → 3394 |
| `BGNearID` | int | 0 | 778 | 0 → 794 |
| `HubID` | int | 0 | 1 | 0 (100%) |
| `MSquare` | money | 0 | 1,150 | 0.0 → 2800.0 |
| `Rent` | money | 0 | 1,309 | 0.0 → 1020144.0 |
| `ServiceCharge` | money | 0 | 91 | 0.0 → 277853.8 |
| `MeterCharge` | money | 0 | 93 | 0.0 → 32539.31 |
| `TelephoneCharge` 🔒 | money | 0 | 317 |  |
| `OtherCharge` | money | 0 | 67 | 0.0 → 910800.0 |
| `QuotaOfficer` | int | 0 | 16 | 0 → 19 |
| `MinQuota` | int | 0 | 11 | 0 (97%) / 4 (1%) / 5 (1%) / 3 (1%) / 2 (0%) / 6 (0%) / 7 (0%) / 8 (0%) |
| `BeginContractTime` | datetime | 70 | 785 | 2005-08-29 17:34:16 → 2021-06-01 13:37:59 |
| `EndContractTime` | datetime | 70 | 751 | 2006-01-01 17:55:04 → 2027-04-03 16:54:34 |
| `DepositRent` | money | 0 | 1 | 0.0 (100%) |
| `DepositSC` | money | 0 | 1 | 0.0 (100%) |
| `OfficerID` | int | 0 | 54 | 1 → 30928 |
| `CompanyID` | int | 0 | 56 | 0 → 1077 |
| `OpenTime` | datetime | 0 | 1,295 | 2008-10-18 10:45:00 → 6352-10-08 15:35:00 |
| `CloseTime` | datetime | 0 | 1,289 | 2009-11-12 13:40:00 → 2555-08-06 21:00:00 |
| `UsePoint` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `NearLocation` | varchar(300) | 86 | 334 | thai 78% · len ~38 |
| `BU` | varchar(50) | 6 | 58 | len ~10 |
| `Channel` | varchar(50) | 40 | 56 | len ~4 |
| `Building` | varchar(50) | 40 | 111 | len ~7 |
| `Location` | varchar(100) | 42 | 331 | len ~9 |
| `Suburb` | varchar(100) | 40 | 6 | UPC (66%) / Bangkok Metropolitan Region (32%) / BKK+G (2%) / Bangkok (0%) / North (0%) / North-East (0%) |
| `Region` | varchar(50) | 4 | 8 | Central (37%) / North-East (20%) / South (14%) / East (12%) / North (11%) / West (4%) / BKK (1%) / Cantral (0… |
| `Province` | varchar(30) | 4 | 120 | thai 6% · len ~9 |
| `CusGroup` | varchar(100) | 43 | 15 | Hypermarket (44%) / Department Store (36%) / Stand Alone (5%) / Com Building (5%) / Stand alone (4%) / POP UP… |
| `BranchGroup` | varchar(10) | 23 | 20 | 26 (34%) / BKK & VIC (21%) / CEN/EA/WE (14%) / NORTH-EAST (9%) / SOUTH (9%) / NORTH (7%) / F (2%) / M (1%) |
| `BranchKind` | varchar(10) | 5 | 54 | len ~7 |
| `Candidate` | varchar(1000) | 90 | 186 | len ~45 |
| `RegionManager` | int | 0 | 37 | 0.0 → 35736.0 |
| `AreaManager` | int | 0 | 160 | 0.0 → 35940.0 |
| `StoreManager` | int | 0 | 352 | 0.0 → 35287.0 |
| `SQMLayout` | money | 0 | 242 | 0.0 → 8851434858.0 |
| `OpenDate` | datetime | 18 | 2,707 | 2006-08-01 16:36:03 → 2026-12-04 14:37:09 |
| `CloseDate` | datetime | 63 | 1,259 | 2011-02-28 14:41:05 → 2026-11-13 14:58:32 |
| `BranchStatus` | int | 0 | 3 | 0.0 (51%) / 1.0 (49%) / 2.0 (0%) |
| `MobileCharge` 🔒 | money | 0 | 3 |  |
| `InternetCharge` | money | 0 | 110 | 0.0 → 24890.0 |
| `Consumable` | money | 0 | 244 | 0.0 → 66313.0 |
| `NotCallRR` | int | 0 | 1 | 0 (100%) |
| `Latitude` 🔒 | decimal | 0 | 1,749 | 0.0 → 20.442845 |
| `Longitude` 🔒 | decimal | 0 | 1,752 | 0.0 → 990.963737 |
| `Franchise` | int | 0 | 2 | 0 (74%) / 1 (26%) |
| `Status` | int | 0 | 2 | 0 (69%) / 1 (31%) |
| `CrOff` | int | 0 | 12 | 1 (33%) / 11835 (15%) / 252 (11%) / 23543 (10%) / 1797 (9%) / 7764 (9%) / 12147 (6%) / 32662 (4%) |
| `CrTime` | datetime | 0 | 1,310 | 2005-08-02 00:00:01 → 2555-06-05 00:00:00 |
| `UOff` | int | 0 | 23 | 1 → 32662 |
| `UTime` | datetime | 0 | 3,385 | 2012-05-11 17:31:08 → 2026-11-17 14:38:10 |
| `RepTime` | datetime | 0 | 1,256 | 2007-06-05 05:58:53 → 2555-08-06 00:00:00 |
| `Counter` | int | 0 | 690 | 1 → 123157 |
| `BranchIDForSellNumber` | int | 0 | 3,393 | 1 → 3394 |
| `BranchType` | int | 6 | 3 | 0.0 (98%) / 2.0 (2%) / 1.0 (0%) |
| `District` | varchar(50) | 14 | 450 | len ~8 |
| `PostCode` 🔒 | varchar(10) | 14 | 509 | digits_only 100% · len ~5 |
| `FCC` | int | 19 | 2 | 0.0 (100%) / 1.0 (0%) |

### `dbo.Zone`

แถว ~60 · PK `ID` · ตัวอย่าง 60 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ID` 🔑 | int | 0 | 60 | 1 → 60 |
| `Name` 🔒 | varchar(200) | 0 | 60 | thai 32% · len ~12 |
| `Detail` 🔒 | varchar(300) | 17 | 44 | thai 94% · len ~29 |
| `Comment` 🔒 | varchar(300) | 98 | 1 | thai 100% · len ~16 |
| `Status` | int | 0 | 2 | 0 (88%) / 1 (12%) |
| `CrOff` | int | 0 | 8 | 252 (53%) / 1797 (18%) / 23543 (13%) / 1 (5%) / 1038 (3%) / 11835 (3%) / 7764 (2%) / 12147 (2%) |
| `CrTime` | datetime | 0 | 60 | 2007-06-05 05:58:53 → 2025-12-12 13:33:56 |
| `UOff` | int | 0 | 7 | 252 (65%) / 1797 (8%) / 23543 (8%) / 1 (7%) / 12147 (7%) / 11835 (3%) / 7764 (2%) |
| `UTime` | datetime | 0 | 60 | 2008-05-15 17:40:54 → 2025-12-12 13:55:55 |
| `RepTime` | datetime | 0 | 60 | 2007-06-05 05:58:53 → 2025-12-12 13:33:56 |
| `Counter` | int | 0 | 53 | 1 → 955 |

### `dbo.Company`

แถว ~2,324 · PK `ID` · ตัวอย่าง 2,324 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ID` 🔑 | int | 0 | 2,324 | 1 → 2324 |
| `CodeCom` | varchar(10) | 66 | 133 | digits_only 12% · len ~2 |
| `TName` | varchar(200) | 0 | 2,309 | thai 100% · len ~36 |
| `TAddress` 🔒 | varchar(300) | 0 | 2,267 | thai 99% · len ~103 |
| `EName` | varchar(200) | 1 | 2,288 | len ~31 |
| `EAddress` 🔒 | varchar(300) | 29 | 1,622 | len ~112 |
| `Tel` 🔒 | varchar(100) | 61 | 6 | len ~1 |
| `TypeCom` | varchar(100) | 0 | 4 |  (60%) / - (38%) / . (1%) / บริษัทจำกัด (0%) |
| `TaxNo` 🔒 | varchar(50) | 0 | 99 | id13 74% · digits_only 74% · len ~10 |
| `CRegNo` | varchar(50) | 0 | 96 | id13 74% · digits_only 74% · len ~10 |
| `SocNo` | varchar(50) | 99 | 4 | 0 (54%) / . (23%) / - (15%) / 123456 (8%) |
| `Comment` 🔒 | varchar(300) | 99 | 5 | thai 100% · len ~19 |
| `Status` | int | 0 | 2 | 0 (99%) / 1 (1%) |
| `CrOff` | int | 0 | 22 | 252 → 33801 |
| `CrTime` | datetime | 0 | 2,324 | 2008-03-04 21:08:50 → 2026-11-16 11:09:14 |
| `UOff` | int | 0 | 17 | 1 → 33801 |
| `UTime` | datetime | 0 | 2,324 | 2008-07-01 15:33:15 → 2026-11-16 11:09:14 |
| `RepTime` | datetime | 0 | 2,324 | 2008-03-04 21:08:50 → 2026-11-16 11:09:14 |
| `Counter` | int | 0 | 1,695 | 1 → 6471 |

### `dbo.FullTaxInv`

แถว ~28,204,398 · PK `InvNo` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `InvNo` 🔑 | varchar(30) | 0 | 20,000 | id13 28% · len ~16 |
| `SellDocRef` | varchar(30) | 0 | 19,999 | id13 28% · len ~16 |
| `SellID` | int | 0 | 18,653 | 1 → 3088409 |
| `SellBranch` | int | 0 | 862 | 9 → 2925 |
| `PriceType` | int | 0 | 1 | 1 (100%) |
| `MakeSet` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `OfficerID` | int | 0 | 2,446 | 1 → 35434 |
| `DocDate` | datetime | 0 | 19,999 | 2021-03-20 12:00:08 → 2026-09-07 19:44:25 |
| `TaxNo` 🔒 | varchar(50) | 0 | 1 | masked 100% · len ~4 |
| `TaxBranch` | varchar(15) | 13 | 40 | digits_only 100% · len ~1 |
| `CusName` 🔒 | varchar(100) | 0 | 1 | masked 100% · len ~4 |
| `AddressL1` 🔒 | varchar(300) | 0 | 1 | masked 100% · len ~4 |
| `AddressL2` 🔒 | varchar(300) | 0 | 1 | masked 100% · len ~4 |
| `AddressL3` 🔒 | varchar(300) | 0 | 1 | masked 100% · len ~4 |
| `ZipCode` 🔒 | varchar(10) | 11 | 1 | masked 100% · len ~4 |
| `Tel` 🔒 | varchar(50) | 0 | 1 | masked 100% · len ~4 |
| `CusAddressNo` 🔒 | int | 94 | 1 |  |
| `Comment` 🔒 | varchar(200) | 0 | 6,179 | digits_only 7% · thai 7% · len ~9 |
| `DiscountValue` | money | 0 | 2,248 | 0.0 → 37587.0 |
| `TaxValue` | money | 0 | 1 | 0.0 (100%) |
| `VAT` | money | 0 | 1 | 7.0 (100%) |
| `VATValue` | money | 0 | 6,399 | 0.0 → 111332.8666 |
| `SPBPMTItem` | money | 0 | 6,943 | 0.0 → 1701802.39 |
| `SPBPMTBill` | money | 0 | 7,014 | 0.0 → 1701802.39 |
| `SumPrice` | money | 0 | 5,768 | 0.0 → 1701802.39 |
| `SPBPMTItemBV` | money | 0 | 6,091 | 0.0 → 1590469.5234 |
| `SPBPMTBillBV` | money | 0 | 6,091 | 0.0 → 1590469.5234 |
| `PAD` | money | 0 | 5,632 | 0.0 → 1701802.39 |
| `TotalPrice` | money | 0 | 5,632 | 0.0 → 1701802.39 |
| `Status` | int | 0 | 2 | 0 (98%) / 1 (2%) |
| `CrOff` | int | 0 | 1,857 | 1 → 35388 |
| `CrTime` | datetime | 0 | 20,000 | 2021-03-20 12:00:08 → 2026-09-07 19:44:25 |
| `UOff` | int | 0 | 1,868 | 1 → 35388 |
| `UTime` | datetime | 0 | 20,000 | 2021-03-20 12:00:08 → 2026-09-07 19:44:25 |
| `RepTime` | datetime | 0 | 20,000 | 2021-03-20 12:00:08 → 2026-09-07 19:44:25 |
| `Counter` | int | 0 | 1,131 | 0 → 3915948 |
| `Email` 🔒 | varchar(200) | 92 | 1,052 | email 84% · len ~19 |
| `SubstituteInvNo` | varchar(30) | 100 | 1 | 6812-00013 (100%) |
| `SubstituteInvDocDate` | datetime | 100 | 1 | 2025-12-21 13:28:36 → 2025-12-21 13:28:36 |
| `SubstituteInvType` | int | 100 | 1 | 3.0 (100%) |

### `dbo.FullTaxInvItem`

แถว ~116,274,766 · PK `InvNo, RowNo` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `InvNo` 🔑 | varchar(30) | 0 | 5,123 | id13 21% · len ~16 |
| `RowNo` 🔑 | int | 0 | 55 | 1 → 55 |
| `Product` | varchar(40) | 23 | 3,129 | id13 52% · digits_only 84% · len ~12 |
| `Detail` 🔒 | varchar(200) | 0 | 7,753 | thai 17% · len ~43 |
| `Number` | int | 0 | 15 | 1 (76%) / 0 (23%) / 2 (1%) / 3 (0%) / 5 (0%) / 10 (0%) / 8 (0%) / 4 (0%) |
| `PBPMTItem` | money | 0 | 860 | 0.0 → 115060.0 |
| `PBPMTBill` | money | 0 | 854 | 0.0 → 115060.0 |
| `Price` | money | 0 | 2,113 | -30.0 → 115060.0 |
| `PBPMTItemBV` | money | 0 | 960 | 0.0 → 107532.71 |
| `PBPMTBillBV` | money | 0 | 960 | 0.0 → 107532.71 |
| `PAD` | money | 0 | 2,113 | -30.0 → 115060.0 |
| `PBV` | money | 0 | 2,181 | -28.0 → 107532.71 |
| `PAV` | money | 0 | 2,113 | -30.0 → 115060.0 |
| `Status` | int | 0 | 1 | 0 (100%) |
| `CrOff` | int | 0 | 811 | 1 → 30465 |
| `CrTime` | datetime | 0 | 18,484 | 2022-09-15 12:44:28 → 2025-06-28 20:05:29 |
| `UOff` | int | 0 | 811 | 1 → 30465 |
| `UTime` | datetime | 0 | 18,483 | 2022-09-15 12:44:28 → 2025-06-28 20:05:29 |
| `RepTime` | datetime | 0 | 18,483 | 2022-09-15 12:44:28 → 2025-06-28 20:05:29 |
| `Counter` | int | 0 | 113 | 0 → 3292183 |

### `dbo.Receipt`

แถว ~59,651,250 · PK `PID, PBranch` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `PID` 🔑 | int | 0 | 1,563 | 52496 → 1694780 |
| `PBranch` 🔑 | int | 0 | 656 | 9 → 2716 |
| `TID` | int | 0 | 18,163 | 4 → 1110281 |
| `TBranch` | int | 0 | 657 | 9 → 7777777 |
| `TType` | int | 0 | 3 | 35 (92%) / 84 (4%) / 42 (3%) |
| `Amount` | money | 0 | 4,897 | 0.0 → 91412438.7 |
| `Account` | int | 0 | 6 | 1 (59%) / 0 (32%) / 3 (4%) / 5 (4%) / 9 (1%) / 2 (0%) |
| `SID` | int | 0 | 13,106 | 0 → 872949 |
| `SBranch` | int | 0 | 656 | 0 → 2716 |
| `Status` | int | 0 | 1 | 0 (100%) |
| `CrOff` | int | 0 | 2,124 | 0 → 36357 |
| `CrTime` | datetime | 0 | 19,997 | 2017-10-22 19:46:04 → 2026-11-14 15:38:41 |
| `UOff` | int | 0 | 2,124 | 0 → 36357 |
| `UTime` | datetime | 0 | 19,997 | 2017-10-22 19:46:04 → 2026-11-14 15:38:41 |
| `RepTime` | datetime | 0 | 19,997 | 2017-10-22 19:46:04 → 2026-11-14 15:38:41 |
| `Counter` | int | 0 | 10,584 | 1 → 82528665 |

### `dbo.Cost`

แถว ~66,411,701 · PK `ID, Branch, TType, TID, Product, Serial` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ID` 🔑 | int | 0 | 695 | 3 → 376975 |
| `Branch` 🔑 | int | 0 | 117 | 4 → 2999 |
| `TType` 🔑 | int | 0 | 5 | 18 (98%) / 174 (1%) / 73 (1%) / 66 (0%) / 57 (0%) |
| `TID` 🔑 | int | 0 | 883 | 1 → 439069 |
| `Product` 🔑 | varchar(40) | 0 | 1,098 | id13 35% · digits_only 83% · len ~12 |
| `Serial` 🔑 🔒 | varchar(40) | 0 | 19,562 | digits_only 62% · len ~14 |
| `Active` | int | 0 | 1 | 0 (100%) |
| `Price` | money | 0 | 697 | 0.0 → 154700.0 |
| `PAD` | money | 0 | 711 | 0.0 → 154700.0 |
| `PBV` | money | 0 | 718 | 0.0 → 154700.0 |
| `PAV` | money | 0 | 710 | 0.0 → 165529.0 |
| `PBVCN` | money | 0 | 715 | 0.0 → 154700.0 |
| `PAVCN` | money | 0 | 707 | 0.0 → 165529.0 |
| `PBV3` | money | 0 | 718 | 0.0 → 154700.0 |
| `PAV3` | money | 0 | 710 | 0.0 → 165529.0 |
| `PBV4` | money | 0 | 718 | 0.0 → 154700.0 |
| `PAV4` | money | 0 | 710 | 0.0 → 165529.0 |
| `VATImport` | money | 99 | 8 | 254.2636 (22%) / 288.0245 (11%) / 512.5658 (11%) / 840.0225 (11%) / 333.2586 (11%) / 32.5807 (11%) / 536.6622… |
| `CN1` | money | 0 | 1 | 0.0 (100%) |
| `CN2` | money | 0 | 13 | 0.0 (100%) / 58.85 (0%) / 20.0 (0%) / 89.4 (0%) / 95.39 (0%) / 16730.0 (0%) / 65.27 (0%) / 239.68 (0%) |
| `Status` | int | 0 | 1 | 0 (100%) |
| `CrOff` | int | 0 | 132 | 1 → 35188 |
| `CrTime` | datetime | 0 | 4,973 | 2007-11-23 14:56:46 → 2026-10-06 13:31:51 |
| `UOff` | int | 0 | 134 | 1 → 35188 |
| `UTime` | datetime | 0 | 5,042 | 2007-11-23 14:56:46 → 2026-10-06 13:32:06 |
| `RepTime` | datetime | 0 | 5,208 | 2007-11-23 14:56:46 → 2026-10-06 13:32:06 |
| `Counter` | int | 0 | 606 | 1 → 25437783 |

### `dbo.CreditCardRev`

แถว ~38,051,092 · PK `ID, Branch` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ID` 🔑 | int | 0 | 421 | 9 → 33875 |
| `Branch` 🔑 | int | 0 | 1,719 | 1 → 3177 |
| `CCType` | int | 0 | 58 | 8 → 181 |
| `CCNo` | varchar(20) | 0 | 12,470 | digits_only 87% · len ~6 |
| `SlipNo` | varchar(50) | 0 | 18,202 | digits_only 97% · len ~6 |
| `ApprovalCode` | varchar(20) | 99 | 110 | digits_only 93% · len ~6 |
| `TerminalID` | varchar(20) | 7 | 7,408 | digits_only 94% · len ~8 |
| `MerchantNumber` | varchar(20) | – | – | (ไม่ได้ profile) |
| `CardIssuerName` | varchar(20) | 99 | 24 | KBANK-VISA (15%) / SCB-MASTER (10%) / KTB-VISA (10%) / VISA-CARD (10%) /  (5%) / KTB-MASTER (5%) / PROMPTPAY … |
| `AmountBC` | money | 0 | 5,035 | 6.0 → 900000.0 |
| `Charge` | money | 0 | 2 | 0.0 (100%) / 1.8 (0%) |
| `AmountAC` | money | 0 | 5,038 | 6.0 → 900000.0 |
| `Comment` 🔒 | varchar(300) | 90 | 1,435 | digits_only 15% · thai 23% · len ~17 |
| `Status` | int | 0 | 1 | 0 (100%) |
| `CrOff` | int | 0 | 4,931 | 0 → 36610 |
| `CrTime` | datetime | 0 | 20,000 | 2007-07-01 17:40:31 → 2026-11-17 20:15:06 |
| `UOff` | int | 0 | 4,929 | 0 → 36610 |
| `UTime` | datetime | 0 | 20,000 | 2007-07-01 17:40:31 → 2026-11-17 20:15:06 |
| `RepTime` | datetime | 0 | 20,000 | 2007-07-01 17:40:31 → 2026-11-17 20:15:06 |
| `Counter` | int | 0 | 11,873 | 1 → 38118220 |

### `dbo.PMTProduct`

แถว ~314,759,239 · PK `ID` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ID` 🔑 | bigint | 0 | 20,000 | 935268249 → 1109457870 |
| `PMTPicID` | int | 0 | 1 | 0 (100%) |
| `Product` | varchar(40) | 0 | 1,953 | id13 53% · digits_only 89% · len ~13 |
| `Branch` | int | 0 | 2,148 | 1 → 3315 |
| `BeginDT` | datetime | 0 | 141 | 2026-01-01 00:00:00 → 2569-09-01 00:00:00 |
| `EndDT` | datetime | 0 | 92 | 2026-01-08 23:59:59 → 2569-10-15 23:59:59 |
| `DiscountType` | int | 0 | 1 | 0 (100%) |
| `Discount` | money | 0 | 134 | 0.0 → 29000.0 |
| `SellOut` | bit | 0 | 1 | False (100%) |
| `Name` 🔒 | varchar(200) | 0 | 517 | thai 24% · len ~27 |
| `MaxNumberFree` | int | 0 | 10 | 0 (40%) / 1 (34%) / 2 (5%) / 6 (4%) / 3 (4%) / 4 (4%) / 7 (4%) / 5 (3%) |
| `Cond5And6` | int | 0 | 1 | 1 (100%) |
| `MaxNumber5And6` | int | 0 | 4 | 0 (67%) / 2 (25%) / 1 (8%) / 5 (0%) |
| `Detail` 🔒 | varchar(1000) | 0 | 1,401 | thai 100% · len ~748 |
| `SupRebate` | money | 0 | 1 | 0.0 (100%) |
| `Status` | int | 0 | 2 | 0 (62%) / 1 (38%) |
| `CrOff` | int | 0 | 23 | 55 → 36213 |
| `CrTime` | datetime | 0 | 14,850 | 2025-12-29 14:04:20 → 2026-11-17 14:21:47 |
| `UOff` | int | 0 | 24 | 55 → 36213 |
| `UTime` | datetime | 0 | 11,383 | 2025-12-29 14:21:39 → 2026-11-17 14:21:47 |
| `RepTime` | datetime | 0 | 14,850 | 2025-12-29 14:04:20 → 2026-11-17 14:21:47 |
| `Counter` | int | 0 | 1 | 1 (100%) |

### `dbo.EarnestCus`

แถว ~1,717,736 · PK `ID, Branch` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ID` 🔑 | int | 0 | 1,682 | 1 → 39230 |
| `Branch` 🔑 | int | 0 | 1,240 | 9 → 3181 |
| `DocNo` | int | 0 | 7,188 | 1 → 39230 |
| `DocDate` | datetime | 0 | 19,996 | 2008-03-04 15:20:12 → 2026-11-17 20:10:52 |
| `Version` | int | 0 | 5 | 1 (98%) / 2 (1%) / 3 (0%) / 4 (0%) / 5 (0%) |
| `CusCode` 🔒 | varchar(20) | 0 | 104 | len ~7 |
| `DocRef` | varchar(30) | 79 | 3,674 | digits_only 76% · len ~14 |
| `TotalPrice` | money | 0 | 2,437 | 0.85 → 2502700.0 |
| `PayInfo` | varchar(200) | 15 | 2,894 | len ~44 |
| `OfficerID` | int | 0 | 3,515 | 0 → 36804 |
| `Approve` | int | 0 | 1 | 0 (100%) |
| `Detail` 🔒 | varchar(300) | 0 | 10,196 | thai 72% · len ~65 |
| `Comment` 🔒 | varchar(300) | 24 | 13,942 | mobile 29% · digits_only 10% · thai 68% · len ~44 |
| `Finish` | int | 0 | 2 | 1 (94%) / 0 (6%) |
| `FinishTime` | datetime | 6 | 18,694 | 2022-01-01 17:30:04 → 2026-11-18 11:18:01 |
| `TID` | int | 0 | 17,640 | 0 → 3290457 |
| `TBranch` | int | 0 | 1,166 | 0 → 3181 |
| `TType` | int | 0 | 3 | 35 (93%) / 0 (6%) / 42 (1%) |
| `Status` | int | 0 | 2 | 0 (95%) / 1 (5%) |
| `CrOff` | int | 0 | 2,599 | 0 → 36456 |
| `CrTime` | datetime | 0 | 19,996 | 2008-03-04 15:20:12 → 2026-11-17 20:10:52 |
| `UOff` | int | 0 | 2,766 | 1 → 36456 |
| `UTime` | datetime | 0 | 19,994 | 2008-03-04 15:29:33 → 2026-11-18 11:18:01 |
| `RepTime` | datetime | 0 | 19,996 | 2008-03-04 15:20:12 → 2026-11-17 20:10:52 |
| `Counter` | int | 0 | 838 | 0 → 3673527 |
| `MemberCode` | varchar(20) | 7 | 13,932 | mobile 18% · digits_only 6% · len ~10 |
| `Reserve` | int | 93 | 2 | 1.0 (99%) / 0.0 (1%) |
| `OrderNo` | varchar(50) | 80 | 4,091 | len ~16 |
| `LotDate` | datetime | 87 | 53 | 2023-09-22 00:00:00 → 2026-12-04 00:00:00 |

### `dbo.Officer`

แถว ~36,897 · PK `ID` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ID` 🔑 | int | 0 | 20,000 | 8890 → 28889 |
| `UserName` | varchar(32) | 51 | 9,766 | digits_only 92% · len ~5 |
| `Password` | varchar(128) | – | – | (ไม่ได้ profile) |
| `LevelNo` | int | 45 | 19 | 1.0 → 20.0 |
| `Department` | int | 0 | 2,143 | 1 → 3228 |
| `Position` | varchar(50) | 0 | 868 | thai 6% · len ~10 |
| `Branch` | int | 0 | 2,086 | 1 → 3311 |
| `BarCode` | varchar(15) | 100 | 5 | 3 (33%) / 1 (17%) / 1994 (17%) / 7 (17%) / 49 (17%) |
| `Gender` | int | 0 | 2 | 1 (52%) / 0 (48%) |
| `Title` | varchar(30) | 0 | 21 | นางสาว (52%) / นาย (47%) / นาง (1%) / ว่าที่ ร.ต.หญิง (0%) / ว่าที่ ร.ต. (0%) / ว่าที่ ร.ต. หญิง (0%) / Miss … |
| `Name` 🔒 | varchar(100) | 0 | 8,495 | thai 100% · len ~7 |
| `NickName` 🔒 | varchar(50) | 63 | 1,776 | thai 100% · len ~4 |
| `SurName` 🔒 | varchar(100) | 0 | 15,591 | thai 100% · len ~8 |
| `CitizenNo` 🔒 | varchar(50) | 100 | 18 | digits_only 13% · thai 13% · len ~2 |
| `TaxNo` 🔒 | varchar(50) | 92 | 1,541 | id13 98% · len ~17 |
| `Tel` 🔒 | varchar(200) | 100 | 3 | len ~1 |
| `Fax` 🔒 | varchar(100) | 100 | 0 |  |
| `Mobile` 🔒 | varchar(100) | 13 | 16,926 | mobile 99% · digits_only 72% · len ~10 |
| `BirthDate` 🔒 | datetime | 10 | 7,608 |  |
| `BeginDate` | datetime | 7 | 3,327 | 1961-01-15 12:00:00 → 5018-03-05 12:00:00 |
| `EndDate` | datetime | 21 | 3,443 | 2013-02-02 12:00:00 → 2026-11-11 12:00:00 |
| `Address` 🔒 | varchar(300) | 92 | 1,534 | thai 100% · len ~48 |
| `Tower` | varchar(50) | 100 | 18 | . (6%) / 20 ซอยลาดพร้าว101ซอย40(ร่วมกันสร้าง) (6%) / 13/42 ซ.สถานีตำรวจนครบาลนางนา แขวงหนองบอน (6%) / 178 ม.2… |
| `RoomNo` | varchar(10) | 100 | 20 | หมู (5%) / 28/139 (5%) / 3 (5%) / 110 (5%) / 43 (5%) / 473/70 (5%) / 67/4 (5%) / 8/7 (5%) |
| `FloorNo` | varchar(10) | 100 | 1 | 3 (100%) |
| `Village` | varchar(50) | 100 | 10 | ประชานิเวศน์3 (10%) / แขวงคลองจั่น เขตบางกะปิ กรุงเทพมหานคร (10%) / เขตประเวศ กรุงเทพมหานคร (10%) / หมอเฒ่า (… |
| `HomeNo` | varchar(10) | 19 | 5,818 | digits_only 51% · len ~4 |
| `Moo` 🔒 | varchar(10) | 37 | 52 | digits_only 100% · len ~1 |
| `Soi` 🔒 | varchar(50) | 97 | 392 | digits_only 13% · thai 85% · len ~8 |
| `Road` 🔒 | varchar(50) | 95 | 736 | thai 99% · len ~12 |
| `Tumbol` | varchar(50) | 19 | 4,520 | thai 100% · len ~8 |
| `Amphur` | varchar(50) | 19 | 1,316 | thai 100% · len ~9 |
| `Province` | varchar(50) | 19 | 250 | thai 100% · len ~8 |
| `PostalCode` | varchar(10) | 93 | 556 | digits_only 99% · len ~5 |
| `RefCode` | varchar(50) | 100 | 34 | digits_only 18% · len ~16 |
| `Salary` | money | 0 | 1 | 0.0 (100%) |
| `SalaryID` | int | 0 | 1 | 0 (100%) |
| `OilPrice` | money | 0 | 1 | 0.0 (100%) |
| `OilPriceTID` | int | 0 | 1 | 0 (100%) |
| `TelPrice` 🔒 | money | 0 | 1 |  |
| `TelPriceTID` 🔒 | int | 0 | 1 |  |
| `CostLife` | money | 0 | 1 | 0.0 (100%) |
| `CostLifeTID` | int | 0 | 1 | 0 (100%) |
| `VacationLDay` | int | 0 | 3 | 0 (100%) / 7 (0%) / 1 (0%) |
| `PersonalLDay` | int | 0 | 3 | 0 (92%) / 7 (8%) / 30 (0%) |
| `SickLDay` | int | 0 | 2 | 0 (92%) / 30 (8%) |
| `DeliverLFMDay` | int | 0 | 2 | 0 (97%) / 45 (3%) |
| `DeliverLAllDay` | int | 0 | 2 | 0 (97%) / 45 (3%) |
| `OPID` | int | 0 | 9 | 0 (100%) / 452 (0%) / 476 (0%) / 454 (0%) / 475 (0%) / 1186 (0%) / 453 (0%) / 6 (0%) |
| `Intern` | int | 0 | 2 | 1 (86%) / 0 (14%) |
| `CompanyID` | int | 0 | 272 | 0 → 2262 |
| `ResumeLocation` | varchar(200) | 100 | 0 |  |
| `PictureLocation` | varchar(200) | 100 | 0 |  |
| `OffRight` | varchar(2000) | 40 | 1,544 | len ~72 |
| `DrAcc` | int | 100 | 0 |  |
| `CrAcc` | int | 100 | 0 |  |
| `Status` | int | 0 | 2 | 1 (86%) / 0 (14%) |
| `CrOff` | int | 0 | 22 | 1 → 28661 |
| `CrTime` | datetime | 0 | 20,000 | 2013-02-04 16:38:20 → 2024-06-12 14:07:23 |
| `UOff` | int | 0 | 344 | 1 → 35851 |
| `UTime` | datetime | 0 | 18,982 | 2013-02-08 16:33:44 → 2026-11-18 11:19:54 |
| `RepTime` | datetime | 0 | 20,000 | 2013-02-04 16:38:20 → 2024-06-12 14:07:23 |
| `Counter` | int | 0 | 14,726 | 1 → 560682 |
| `MenuGRID` | int | 0 | 3 | 1.0 (65%) / 0.0 (35%) / 96.0 (0%) |

## ตารางทั้งหมด (เรียงตามจำนวนแถว)

ตารางที่ไม่ได้ profile ดูคอลัมน์ได้ที่ `_data/columns.csv` · index ที่ `_data/indexes.csv` · ชื่อขึ้นต้น backup / tmp / test / log มักเป็นของชั่วคราว

| ตาราง | ชนิด | แถว | คอลัมน์ | PK |
|---|---|--:|--:|---|
| `dbo.PMTPToPP` | TABLE | 5,919,474,962 | 10 | ID, PID, PType |
| `dbo.ProductBSP` | TABLE | 429,860,224 | 12 | Product, Branch |
| `dbo.SetCheckStockProduct` | TABLE | 320,739,132 | 12 | BranchID, DateUse, Product |
| `dbo.PMTProduct` | TABLE | 314,759,239 | 22 | ID |
| `dbo.SellItem` | TABLE | 143,203,095 | 45 | ID, Branch, Product, Serial, CID, CBranch, TType, TID, SPro… |
| `dbo.FullTaxInvItem` | TABLE | 116,274,766 | 20 | InvNo, RowNo |
| `dbo.MAForCalRRCenter` | TABLE | 74,250,495 | 13 | Product, Branch, SellDate |
| `dbo.SOItem` | TABLE | 72,605,410 | 24 | ID, Branch, Product, Serial, CID, CBranch, TType, TID, SPro… |
| `dbo.Cost` | TABLE | 66,411,701 | 27 | ID, Branch, TType, TID, Product, Serial |
| `dbo.BISN` | TABLE | 60,485,788 | 12 | ID, Branch, Product, Serial |
| `dbo.MinAutoSet` | TABLE | 59,846,551 | 14 | Product, BGID |
| `dbo.Receipt` | TABLE | 59,651,250 | 16 | PID, PBranch |
| `dbo.SOOItem` | TABLE | 58,533,463 | 21 | SOOID, SOOBranch, Product |
| `dbo.Sell` | TABLE | 53,493,458 | 48 | ID, Branch |
| `dbo.BranchRequestItem` | TABLE | 43,834,123 | 16 | BranchID, BranchDate, Product |
| `dbo.Cus2Sell` | TABLE | 42,422,047 | 13 | CusCode, SellID, SellBranch |
| `dbo.LogSave` | TABLE | 40,582,274 | 9 | IPAddress, Branch, StartTime |
| `dbo.CreditCardRev` | TABLE | 38,051,092 | 20 | ID, Branch |
| `dbo.BankCDCReportItem` | TABLE | 31,879,174 | 21 | BankCDCReportID, BankCDCReportItemID |
| `dbo.FullTaxInv` | TABLE | 28,204,398 | 40 | InvNo |
| `dbo.Customer2` | TABLE | 24,885,117 | 44 | CusCode |
| `dbo.CouponItem` | TABLE | 19,323,781 | 13 | ID, Branch, Serial |
| `dbo.SI` | TABLE | 18,141,269 | 16 | ID, Branch |
| `dbo.RebateMoneyItem` | TABLE | 13,410,642 | 22 | ID, CID, CBranch, TType, TID, Product, Serial, SellID, Sell… |
| `dbo.CDCDeposit` | TABLE | 13,001,887 | 25 | ID, Branch |
| `dbo.SO` | TABLE | 12,682,164 | 27 | ID, Branch |
| `dbo.VouRecItem` | TABLE | 12,576,886 | 16 | ID, Branch, TID, TBranch, TType |
| `dbo.Cus2TaxFull` | TABLE | 12,520,261 | 18 | CusCode, No |
| `dbo.Cus2ShipFull` | TABLE | 12,313,450 | 18 | CusCode, No |
| `dbo.SeeNewProduct` | TABLE | 11,405,766 | 16 | Branch, Product, DateUse, LogOnOffID |
| `dbo.POItem` | TABLE | 9,970,808 | 40 | ID, Branch, Product, BranchTo |
| `dbo.BI` | TABLE | 8,815,609 | 18 | ID, Branch, Product |
| `dbo.BIPO` | TABLE | 8,303,642 | 15 | ID, Branch, Product, POID, POBranch |
| `dbo.MinAutoViewItem` | TABLE | 8,212,500 | 13 | Product, Branch |
| `dbo.SellEmailLog` | TABLE | 7,600,555 | 11 | ID, Branch |
| `dbo.Cus2TaxName` | TABLE | 6,923,792 | 13 | CusCode, No |
| `dbo.Cus2Address` | TABLE | 6,908,832 | 13 | CusCode, No |
| `dbo.SOO` | TABLE | 6,231,185 | 21 | SOOID, SOOBranch |
| `dbo.ULSO` | TABLE | 5,997,326 | 19 | ID, Branch |
| `dbo.SalesOrderItem` | TABLE | 4,859,899 | 37 | ID, Branch, Product |
| `dbo.AgingRotate` | TABLE | 4,670,815 | 17 | ARID |
| `dbo.Buy` | TABLE | 4,503,606 | 32 | ID, Branch |
| `dbo.SetCheckStockSN` | TABLE | 4,489,418 | 17 | BranchID, DateUse, Product, Serial |
| `dbo.BranchCashDeposit` | TABLE | 4,360,608 | 26 | ID, Branch |
| `dbo.CCInstallmentCodeBranch` | TABLE | 4,048,394 | 13 | CCType, BankCode, StartDate, EndDate, Product, Branch |
| `dbo.PP06` | TABLE | 3,881,999 | 15 | ID |
| `dbo.PO` | TABLE | 3,781,528 | 59 | ID, Branch |
| `dbo.StatementItem` | TABLE | 3,625,408 | 32 | StatementID, StatementItemID |
| `dbo.BWSISN` | TABLE | 3,529,994 | 12 | ID, Branch, Product, Serial |
| `dbo.PreSellWebItem` | TABLE | 3,325,036 | 18 | ID, Branch, Product |
| `dbo.TransRev` | TABLE | 3,245,161 | 17 | ID, Branch |
| `dbo.BGBranch` | TABLE | 3,238,617 | 9 | BGID, Branch |
| `dbo.VouReceipt` | TABLE | 2,821,734 | 29 | ID, Branch |
| `dbo.WMSOrderNo` | TABLE | 2,748,214 | 4 | OrderNo, Channel |
| `dbo.DHLPrintLabelitem` | TABLE | 2,500,487 | 13 | ID, Branch, TType, shipmentPieceID |
| `dbo.SalesOrder` | TABLE | 2,419,209 | 55 | ID, Branch |
| `dbo.DHLPrintLabel` | TABLE | 2,415,091 | 12 | ID, Branch, TType |
| `dbo.ClearanceStock` | TABLE | 2,342,995 | 16 | Product, Serial, BranchID, BranchTo, OrderDate |
| `dbo.BranchRequest` | TABLE | 2,265,868 | 12 | BranchID, BranchDate |
| `dbo.EarnestCusProduct` | TABLE | 2,067,152 | 11 | ID, Branch, Product |
| `dbo.PreSellWeb` | TABLE | 1,795,491 | 55 | ID, Branch |
| `dbo.Stock` | TABLE | 1,743,001 | 23 | Product, Serial, Branch, CID, CBranch, TType, TID, SProduct… |
| `dbo.BranchWT` | TABLE | 1,718,280 | 15 | ID, DTUse |
| `dbo.EarnestCus` | TABLE | 1,717,736 | 29 | ID, Branch |
| `dbo.SellPremiumRevItem` | TABLE | 1,712,921 | 30 | MainSellID, MainSellBranch, PMTProductID, PType, Product, C… |
| `dbo.OffTT` | TABLE | 1,688,256 | 54 | OffID, OffDay |
| `dbo.OfficerTime` | TABLE | 1,560,042 | 24 | OfficerID, AtDateTime |
| `dbo.RetSOutItem` | TABLE | 1,348,326 | 25 | ID, Branch, BuyID, BuyBranch, Product, Serial, CID, CBranch… |
| `dbo.ULSellByProductApprove` | TABLE | 1,241,155 | 36 | ID, Branch, Product |
| `dbo.RepairSOutItem` | TABLE | 1,211,456 | 36 | ID, Branch, Product, Serial, CID, CBranch, TType, TID, SPro… |
| `dbo.ULCancelBill` | TABLE | 1,199,191 | 33 | TableType, ID, Branch, CommentRows |
| `dbo.RetCInItem` | TABLE | 1,177,230 | 26 | ID, Branch, SellID, SellBranch, Product, Serial, CID, CBran… |
| `dbo.ConSupItem` | TABLE | 1,149,284 | 24 | ID, Branch, Product, Serial, CID, CBranch, TType, TID |
| `dbo.MAForCalRR` | TABLE | 1,133,507 | 12 | BranchID, Product, SellID |
| `dbo.SellPMT` | TABLE | 1,080,632 | 14 | SellID, SellBranch, PMTID, PMTCount |
| `dbo.RepairSOut` | TABLE | 1,076,942 | 24 | ID, Branch |
| `dbo.RepairSIn` | TABLE | 1,044,727 | 22 | ID, Branch |
| `dbo.ConCusItem` | TABLE | 1,014,004 | 35 | ID, Branch, Product, Serial, CID, CBranch, TType, TID, SPro… |
| `dbo.CNCusItem` | TABLE | 994,261 | 32 | ID, Branch, SellID, SellBranch, Product, Serial, CID, CBran… |
| `dbo.SIAndASBrDate` | TABLE | 990,846 | 10 | BranchID, CompletedDate |
| `dbo.CouponRev` | TABLE | 954,556 | 13 | ID, Branch |
| `dbo.NotifyLog` | TABLE | 851,515 | 7 | Branch, NotifiedTime |
| `dbo.ConSupItemPO` | TABLE | 811,845 | 15 | ID, Branch, Product, POID, POBranch |
| `dbo.RepairSInItem` | TABLE | 797,742 | 16 | ID, Branch, Product, Serial |
| `dbo.BGSPBranch` | TABLE | 759,915 | 9 | BGID, Branch |
| `dbo.CCInstallmentCode` | TABLE | 742,680 | 26 | CCType, BankCode, StartDate, EndDate, Product |
| `dbo.BGPSP2` | TABLE | 739,691 | 34 | Product, BGSPID |
| `dbo.ChStockSTItem` | TABLE | 723,537 | 25 | ID, Branch, Product, Serial, CID, CBranch, TType, TID, SPro… |
| `dbo.PP02` | TABLE | 716,654 | 10 | ID |
| `dbo.BGSP2Error` | TABLE | 706,399 | 13 | ID |
| `dbo.BGPMTToPMT` | TABLE | 704,419 | 9 | PMTID, BGID |
| `dbo.BGPSP` | TABLE | 692,638 | 55 | Product, BGSPID |
| `dbo.Coupon` | TABLE | 674,204 | 40 | ID, Branch |
| `dbo.FCMaxReq` | TABLE | 663,477 | 11 | Product, MaxLevel |
| `dbo.OffSalaryItem` | TABLE | 645,626 | 12 | OSID, OSSide, OSType |
| `dbo.POAutoLock` | TABLE | 631,243 | 14 | ID, Branch, Product, BranchTo, TargetBranch |
| `dbo.Pay` | TABLE | 629,425 | 16 | PID, PBranch |
| `dbo.DepositLockData` | TABLE | 579,707 | 36 | MemberTel, BranchID, Type, CrTime |
| `dbo.TrueLoan` | TABLE | 557,536 | 20 | ID, Branch |
| `dbo.RetCIn` | TABLE | 539,382 | 17 | ID, Branch |
| `dbo.CNCus` | TABLE | 532,978 | 32 | ID, Branch |
| `dbo.RepairCInItem` | TABLE | 527,856 | 54 | ID, Branch, SellID, SellBranch, Product, Serial, CID, CBran… |
| `dbo.RepairCIn` | TABLE | 519,837 | 23 | ID, Branch |
| `dbo.RepairCOutItem` | TABLE | 513,887 | 26 | ID, Branch, Product, Serial, CID, CBranch, TType, TID, SPro… |
| `dbo.RepairCOut` | TABLE | 510,664 | 25 | ID, Branch |
| `dbo.DepositLockDataItem` | TABLE | 483,753 | 15 | MemberTel, BranchID, Type, Product, CrTime |
| `dbo.DecDebtCus` | TABLE | 442,791 | 16 | ID, Branch |
| `dbo.ConCus` | TABLE | 382,989 | 28 | ID, Branch |
| `dbo.TToOSItem` | TABLE | 363,339 | 16 | ID, Branch, ProductOld, SerialOld, CID, CBranch, TType, TID |
| `dbo.ExceedRotate` | TABLE | 363,016 | 15 | ERID |
| `dbo.UfundProduct` | TABLE | 346,630 | 11 | ID, Product |
| `dbo.ULSellByProduct` | TABLE | 346,094 | 23 | ID, Branch, Product |
| `dbo.Ufund` | TABLE | 339,071 | 23 | ID |
| `dbo.OffBrand` | TABLE | 327,034 | 9 | OfficerID, Brand |
| `dbo.ProSIMItem` | TABLE | 286,474 | 12 | ID, CategoryID, SubCat, Brand, Product |
| `dbo.VouPayItem` | TABLE | 252,233 | 16 | ID, Branch, TID, TBranch, TType |
| `dbo.ULReprint` | TABLE | 237,755 | 21 | TableType, ID, Branch, Round |
| `dbo.LockStockOrderItem` | TABLE | 231,804 | 11 | RefKey, Product |
| `dbo.Product` | TABLE | 221,205 | 96 | Product |
| `dbo.FCCostAging` | TABLE | 221,159 | 17 | Product |
| `dbo.ConSup` | TABLE | 212,902 | 28 | ID, Branch |
| `dbo.PSP` | TABLE | 200,255 | 30 | Product |
| `dbo.SupProduct` | TABLE | 198,235 | 7 | SupCode, Product |
| `dbo.MALODate` | TABLE | 151,369 | 10 | BranchID, Product |
| `dbo.SetCheckStock` | TABLE | 149,255 | 16 | BranchID, DateUse |
| `dbo.LockStockOrder` | TABLE | 146,553 | 12 | RefKey |
| `dbo.TransMItem` | TABLE | 133,482 | 20 | OfficerID, Branch, SellDay |
| `dbo.PettyCashItem` | TABLE | 123,295 | 15 | ID, Branch, PCGroupID, RowNo |
| `dbo.ConSupRetItem` | TABLE | 123,039 | 16 | ID, Branch, Product, Serial, CID, CBranch, TType, TID |
| `dbo.SinProduct` | TABLE | 122,186 | 14 | Product, Serial |
| `dbo.EarnestCusTracking` | TABLE | 120,867 | 13 | EarnestCusID, EarnestCusBranch, TableType, SalesOrderID, Sa… |
| `dbo.Trans` | TABLE | 119,370 | 17 | ID, Branch |
| `dbo.SOPOItem` | TABLE | 119,106 | 16 | Product, BranchFrom, BranchTo |
| `dbo.ULSellPrice` | TABLE | 113,119 | 19 | ID, Branch |
| `dbo.PettyCash` | TABLE | 101,992 | 30 | ID, Branch |
| `dbo.AppleEnrollItem` | TABLE | 101,142 | 14 | GenID, GenBranch, Product, Serial |
| `dbo.HotProductBranch` | TABLE | 99,073 | 8 | Branch, Product |
| `dbo.SellCCInstallmentCode` | TABLE | 93,939 | 22 | SellID, SellBranch, CCType, BankCode, StartDate, EndDate, P… |
| `dbo.BankCDCReport` | TABLE | 93,017 | 21 | ID |
| `dbo.MatchItemCaseClub` | TABLE | 92,720 | 16 | OrederNo, Product1, Product2 |
| `dbo.ProductLTOD` | TABLE | 83,496 | 9 | Product |
| `dbo.BranchTerminalID` | TABLE | 83,477 | 12 | Branch, TerminalID |
| `dbo.PP01` | TABLE | 81,767 | 12 | ID |
| `dbo.ULReturnBillAfter7d` | TABLE | 78,479 | 20 | ID, SellID, SellBranch |
| `dbo.PP04` | TABLE | 76,358 | 11 | ID |
| `dbo.ClearancePrice` | TABLE | 71,669 | 21 | Product, Serial |
| `dbo.ProProductItem` | TABLE | 70,714 | 12 | ID, CategoryID, SubCat, Brand, Product |
| `dbo.ProProductBranch` | TABLE | 70,479 | 9 | ID, BranchID |
| `dbo.PrivilegeGroup` | TABLE | 69,945 | 9 | GID, PID |
| `dbo.CancelAPILockStockSaveLog` | TABLE | 68,161 | 4 | CallAPIDateTime |
| `dbo.ExpItem` | TABLE | 63,920 | 16 | ID, Branch, AccGroupID, RowNo |
| `dbo.ConSupBuyItem` | TABLE | 60,677 | 18 | ID, Branch, BuyID, BuyBranch, Product, Serial, CID, CBranch… |
| `dbo.ChequeRev` | TABLE | 58,871 | 20 | ID, Branch |
| `dbo.OffPreEarn` | TABLE | 58,135 | 11 | OPEID |
| `dbo.Statement` | TABLE | 56,652 | 13 | StatementID |
| `dbo.Expense` | TABLE | 51,343 | 35 | ID, Branch |
| `dbo.ConCusSellItem` | TABLE | 49,191 | 24 | ID, Branch, SellID, SellBranch, Product, Serial, CID, CBran… |
| `dbo.BWSIPO` | TABLE | 47,223 | 15 | ID, Branch, Product, POID, POBranch |
| `dbo.BWSI` | TABLE | 47,223 | 22 | ID, Branch, Product |
| `dbo.ULSOByProductItem` | TABLE | 47,178 | 12 | ID, Branch, Product |
| `dbo.VouPay` | TABLE | 46,455 | 28 | ID, Branch |
| `dbo.PMTItem` | TABLE | 46,155 | 18 | PMTID, PMTIndex, Part, Product, Cat, SubCat, Brand |
| `dbo.ULSellCredit` | TABLE | 46,065 | 23 | ID, Branch |
| `dbo.SalesOrderPMT` | TABLE | 44,738 | 14 | SellID, SellBranch, PMTID, PMTCount |
| `dbo.Customer` | TABLE | 44,151 | 71 | CusCode |
| `dbo.ProductKeyTransInComm` | TABLE | 43,979 | 21 | APITransID |
| `dbo.TToFAItem` | TABLE | 43,677 | 19 | ID, Branch, ProductOld, SerialOld, CID, CBranch, TType, TID… |
| `dbo.SupplierProduct` | TABLE | 43,659 | 7 | SupCode, Product |
| `dbo.CatSubCatHPB` | TABLE | 40,747 | 11 | Branch, CategoryID, SubCat |
| `dbo.BGPMTBranch` | TABLE | 39,850 | 9 | BGID, Branch |
| `dbo.OffSalary` | TABLE | 37,978 | 18 | OSID |
| `dbo.Officer` | TABLE | 36,897 | 64 | ID |
| `dbo.ProductKeyMS` | TABLE | 34,308 | 12 | CusCode, ProductKey |
| `dbo.PayNext` | TABLE | 32,147 | 17 | ID, Branch |
| `dbo.PrivilegeOffGroup` | TABLE | 27,686 | 9 | OID, GID |
| `dbo.OffCourse` | TABLE | 25,269 | 13 | OffID, CourseID |
| `dbo.RetSOut` | TABLE | 24,923 | 17 | ID, Branch |
| `dbo.PP05` | TABLE | 23,426 | 13 | ID |
| `dbo.SellPrice` | TABLE | 23,052 | 31 | Product, PriceBeginDate, PriceEndDate |
| `dbo.MinAutoView` | TABLE | 22,500 | 43 | Product |
| `dbo.CreditCard` | TABLE | 22,491 | 16 | ID, Branch |
| `dbo.RebateMoney` | TABLE | 22,282 | 21 | ID |
| `dbo.PPCrVol` | TABLE | 21,910 | 37 | Product |
| `dbo.CouponReSendData` | TABLE | 21,676 | 11 | ID, Branch |
| `dbo.Serial` | TABLE | 19,957 | 1 | Serial |
| `dbo.ProShopBranch` | TABLE | 19,795 | 9 | ID, BranchID |
| `dbo.TToFA` | TABLE | 18,221 | 13 | ID, Branch |
| `dbo.ProProduct` | TABLE | 16,839 | 17 | ID, Channel |
| `dbo.SellTemp2` | TABLE | 16,171 | 2 |  |
| `dbo.OffEarnRec` | TABLE | 15,365 | 20 | OERID |
| `dbo.ConCusRetItem` | TABLE | 15,335 | 22 | ID, Branch, Product, Serial, CID, CBranch, TType, TID, SPro… |
| `dbo.ULSOByProduct` | TABLE | 15,290 | 22 | ID, Branch |
| `dbo.POWSER` | TABLE | 15,058 | 15 | POID, POBranch |
| `dbo.ProSIMBranch` | TABLE | 14,682 | 9 | ID, BranchID |
| `dbo.OffSubtractRec` | TABLE | 14,631 | 16 | OSRID |
| `dbo.OffInsureItem` | TABLE | 14,447 | 12 | OIID, OIIndex |
| `dbo.GCCat` | TABLE | 14,277 | 9 | GroupCatID, CategoryID |
| `dbo.ConSupRet` | TABLE | 13,952 | 19 | ID, Branch |
| `dbo.BuyWS` | TABLE | 12,985 | 39 | ID, Branch |
| `dbo.BranchBankDeposit` | TABLE | 12,283 | 9 | BranchID, BankID |
| `dbo.PMT` | TABLE | 11,963 | 18 | PMTID |
| `dbo.ULCN` | TABLE | 11,167 | 31 | ID, Branch, TBranch |
| `dbo.ProSIM` | TABLE | 9,778 | 17 | ID, Channel |
| `dbo.BranchTaxRD` | TABLE | 9,345 | 10 | BranchID, TaxRD |
| `dbo.OutletSP` | TABLE | 8,725 | 46 | Product |
| `dbo.BBVR` | TABLE | 7,237 | 11 | Branch, TableID, BillType |
| `dbo.TToOS` | TABLE | 7,157 | 13 | ID, Branch |
| `dbo.LogCancelAppleCare` | TABLE | 7,132 | 3 | Serial, CrTime |
| `dbo.Cheque` | TABLE | 6,872 | 18 | ID, Branch |
| `dbo.BillVATRun` | TABLE | 6,650 | 23 | ID, TableID, BillType |
| `dbo.AppleEnroll` | TABLE | 6,480 | 25 | GenID, GenBranch |
| `dbo.Shipment` | TABLE | 6,318 | 16 | ShipmentID |
| `dbo.ProductMatching` | TABLE | 6,203 | 11 | Product, ProductMatchTypeID |
| `dbo.OfficerFinger` | TABLE | 5,595 | 11 | ID |
| `dbo.CusAddress` | TABLE | 5,519 | 13 | CusCode, No |
| `dbo.DepositProductLock` | TABLE | 5,272 | 11 | Product |
| `dbo.ConCusRet` | TABLE | 5,000 | 19 | ID, Branch |
| `dbo.CusTaxName` | TABLE | 4,832 | 13 | CusCode, No |
| `dbo.Salary` | TABLE | 4,697 | 38 | ID |
| `dbo.OSMatching` | TABLE | 4,375 | 8 | Product |
| `dbo.SellTemp` | TABLE | 4,136 | 2 |  |
| `dbo.RCInStatus` | TABLE | 3,705 | 39 | RCInID, RCInBranch, Product, Serial |
| `dbo.BGSTOut` | TABLE | 3,394 | 12 | ID |
| `dbo.Branch` | TABLE | 3,394 | 74 | ID |
| `dbo.OfficerLogin` | TABLE | 3,369 | 19 | OfficerID |
| `dbo.BranchUse` | TABLE | 3,364 | 2 | BranchID |
| `dbo.ITECConfig` | TABLE | 3,353 | 18 | ID |
| `dbo.Department` | TABLE | 3,310 | 11 | ID |
| `dbo.Supplier` | TABLE | 3,151 | 25 | SupCode |
| `dbo.CostCenter` | TABLE | 3,061 | 9 | FlexValue |
| `dbo.DayStockIn` | TABLE | 3,061 | 9 | BranchIn |
| `dbo.BranchExpense` | TABLE | 2,721 | 10 | Branch, BrTime |
| `dbo.FAMatching` | TABLE | 2,463 | 9 | Product |
| `dbo.Company` | TABLE | 2,324 | 19 | ID |
| `dbo.BGroup` | TABLE | 1,902 | 12 | ID |
| `dbo.OfficerLog` | TABLE | 1,887 | 9 | OfficerID |
| `dbo.AppleEnrollReturnItem` | TABLE | 1,789 | 14 | GenID, GenBranch, Product, Serial |
| `dbo.EarnestCusTemp` | TABLE | 1,757 | 2 |  |
| `dbo.OffInsure` | TABLE | 1,544 | 16 | OIID |
| `dbo.RevenueCosts` | TABLE | 1,442 | 16 | Branch, BrTime |
| `dbo.STLocation` | TABLE | 1,286 | 12 | Product, Location |
| `dbo.LastPOAppleCounter` | TABLE | 1,241 | 11 | Branch |
| `dbo.LCounter` | TABLE | 1,185 | 11 | TableID, LStatus, ServerID |
| `dbo.SupContact` | TABLE | 1,184 | 13 | SupCode, RowNo |
| `dbo.OP` | TABLE | 1,133 | 11 | ID |
| `dbo.MenuGRItem` | TABLE | 1,129 | 10 | ID, MenuRightID, ProgramID |
| `dbo.ClearSellPrice` | TABLE | 1,013 | 18 | Product, LogDT |
| `dbo.ProductShowcase` | TABLE | 907 | 9 | Product |
| `dbo.TransportSO` | TABLE | 854 | 13 | SOID, SOBranch |
| `dbo.BGNear` | TABLE | 794 | 12 | ID |
| `dbo.BGSP` | TABLE | 778 | 12 | ID |
| `dbo.GFBGBranch` | TABLE | 771 | 9 | BGID, Branch |
| `dbo.CatSubCatLTOD` | TABLE | 764 | 10 | CategoryID, SubCat |
| `dbo.FCBCredit` | TABLE | 739 | 13 | Branch |
| `dbo.PP08` | TABLE | 673 | 11 | ID |
| `dbo.MenuRight` | TABLE | 579 | 10 | ID, ProgramID |
| `dbo.WSGetCode` | TABLE | 553 | 24 | ID, Branch, Product, CusCode |
| `dbo.PP03` | TABLE | 508 | 13 | ID |
| `dbo.Privilege` | TABLE | 326 | 13 | ID |
| `dbo.ClaimiCareToCusItem` | TABLE | 303 | 26 | ID, Branch, Product, Serial, CID, CBranch, TType, TID |
| `dbo.PVDetail` | TABLE | 263 | 8 | ID |
| `dbo.OffGroup` | TABLE | 233 | 10 | ID |
| `dbo.AttributeSet` | TABLE | 213 | 49 | AttributeSetID |
| `dbo.SupUNPW` | TABLE | 210 | 10 | SupCode, ID |
| `dbo.OffGoodsLoss` | TABLE | 198 | 16 | OGLID |
| `dbo.CardType` | TABLE | 182 | 14 | ID |
| `dbo.ProductPOPrice` | TABLE | 182 | 9 | Product |
| `dbo.ChequeRevBank` | TABLE | 178 | 10 | ChequeID, ChequeBranch, BankID |
| `dbo.OffGoodsLossItem` | TABLE | 176 | 12 | OGLID, OGLIndex |
| `dbo.AccGroup` | TABLE | 172 | 13 | ID |
| `dbo.Category` | TABLE | 167 | 15 | ID |
| `dbo.ProShop` | TABLE | 156 | 14 | ID |
| `dbo.TransportRouteItem` | TABLE | 155 | 10 | ID, Branch |
| `dbo.PP07` | TABLE | 151 | 13 | ID |
| `dbo.MenuGR` | TABLE | 147 | 10 | ID |
| `dbo.BranchComPercent` | TABLE | 145 | 8 | Branch |
| `dbo.SetItem` | TABLE | 142 | 10 | SetProduct, ChildProduct |
| `dbo.BGPMT` | TABLE | 142 | 12 | ID |
| `dbo.ClaimiCareStockInItem` | TABLE | 134 | 12 | ID, Branch, Product, Serial |
| `dbo.Course` | TABLE | 123 | 21 | ID |
| `dbo.AppleEnrollReturn` | TABLE | 104 | 23 | GenID, GenBranch |
| `dbo.CNSupItem` | TABLE | 104 | 22 | ID, Branch, BuyID, BuyBranch, Product, Serial |
| `dbo.GroupCat` | TABLE | 102 | 11 | ID |
| `dbo.PMTTOPPID_For_Delete` | TABLE | 100 | 1 | ID |
| `dbo.Bank` | TABLE | 98 | 20 | ID |
| `dbo.DataConfig` | TABLE | 97 | 13 | ID |
| `dbo.OpenMenu` | TABLE | 89 | 3 | ID |
| `dbo.LockStock` | TABLE | 80 | 10 | Branch, Product |
| `dbo.CusContact` | TABLE | 79 | 10 | CusCode, No |
| `dbo.Vacation` | TABLE | 73 | 10 | VDate |
| `dbo.ClaimiCareStockIn` | TABLE | 65 | 14 | ID, Branch |
| `dbo.ClaimiCareToCus` | TABLE | 64 | 14 | ID, Branch |
| `dbo.Zone` | TABLE | 60 | 11 | ID |
| `dbo.LastRepPartner` | TABLE | 59 | 13 | TableID, LStatus, Branch |
| `dbo.KPMGLCounter` | TABLE | 54 | 10 | TableID |
| `dbo.PrintCheckPrice` | TABLE | 53 | 13 | Product, Branch, CheckDate |
| `dbo.RCInSComment` | TABLE | 53 | 13 | RCInID, RCInBranch, Product, Serial, CNo |
| `dbo.CNRemainStock` | TABLE | 45 | 17 | ID, Branch |
| `dbo.CNSup` | TABLE | 44 | 26 | ID, Branch |
| `dbo.GetCodeType` | TABLE | 43 | 12 | ID |
| … อีก 180 ตาราง (แถวน้อย) | | | | ดู `tables.csv` |

[[DB Catalog]] · [[ITEC-Rep - Query Guide]] · [[ITEC-Rep - Lookups]]
