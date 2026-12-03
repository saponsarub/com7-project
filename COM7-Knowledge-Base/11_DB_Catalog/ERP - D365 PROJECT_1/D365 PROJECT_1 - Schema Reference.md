# D365 PROJECT_1 - Schema Reference

> **สร้างอัตโนมัติ** จาก `_data/` ในโฟลเดอร์นี้ · snapshot 2026-11-18 · profile 2026-11-18
> สร้างใหม่: `python scripts/dbdoc/catalog.py --db d365_project1` → `profile.py --db d365_project1` → `render_md.py` · **วิธี query / join / ข้อควรระวัง → [[D365 PROJECT_1 - Query Guide]]**

| | |
|---|---|
| ฐาน | D365 F&O · PROJECT_1 (เรียบเรียงแล้ว) |
| Engine | mssql · Microsoft SQL Server 2022 (RTM-GDR) (KB5046861) - 16.0.1135.2 (X64)  |
| เข้าถึง | `scripts/db.py` profile `fo` · database `PROJECT_1` |
| ขนาด | 87 ตาราง · 1 view · 845 คอลัมน์ · 0 FK · แถวรวม ~1,275,068,261 |
| Profile | 6 ตารางสำคัญ (ตัวอย่างแถวล่าสุด ≤ 20,000) · lookup 3 ตาราง → [[D365 PROJECT_1 - Lookups]] |

**อ่านตารางคอลัมน์**: `null%` = % แถวในตัวอย่างที่ว่าง (NULL / '') · `distinct` = ค่าไม่ซ้ำในตัวอย่าง · ค่า = ค่าที่พบบ่อย (รหัส/สถานะ) หรือช่วง min → max หรือรูปแบบ (mobile / id13 / email / thai / masked = % ของค่าที่ไม่ว่าง) · 🔒 = ข้อมูลส่วนบุคคล (ไม่เก็บค่า)

## ตารางสำคัญ

### `dbo.Transaction_FO`

แถว ~284,530,875 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `FO-ITEMNO` | varchar(80) | 0 | 7,041 | digits_only 90% · len ~10 |
| `ITEC-ITEMNO` | varchar(160) | 0 | 6,820 | id13 52% · digits_only 88% · len ~12 |
| `INVENTSERIALID` 🔒 | varchar(160) | 3 | 11,677 | digits_only 39% · len ~10 |
| `INVENTBATCHID` | varchar(160) | 98 | 177 | digits_only 71% · len ~6 |
| `INVENTLOCATIONID` | varchar(40) | 0 | 1,685 | digits_only 98% · len ~3 |
| `DATEPHYSICAL` | datetime2 | 0 | 2,133 | 2020-05-31 00:00:00 → 2026-11-16 00:00:00 |
| `DATEFINANCIAL` | datetime2 | 0 | 2,106 | 1900-01-01 00:00:00 → 2026-11-16 00:00:00 |
| `REFERENCECATEGORY` | bigint | 0 | 8 | 0 (41%) / 6 (35%) / 3 (14%) / 4 (6%) / 21 (2%) / 22 (2%) / 7 (1%) / 20 (0%) |
| `Transaction_Type` | varchar(200) | 0 | 8 | Sales order (41%) / Transfer (35%) / Purchase order (14%) / Transaction (6%) / Transfer order shipment (2%) /… |
| `Ref.DocNum` | varchar(400) | 1 | 17,599 | len ~12 |
| `QTY` | decimal | 0 | 94 | -1053.0 → 6500.0 |
| `costamountstd` | decimal | 0 | 8,752 | -783841.12 → 2592919.89 |
| `COSTAMOUNTPOSTED` | decimal | 0 | 8,713 | -783841.12 → 2592919.89 |
| `COSTAMOUNTADJUSTMENT` | decimal | 0 | 421 | -87876.85 → 757713.08 |
| `RealCost` | decimal | 0 | 8,806 | -116000.0 → 2619111.0 |
| `InventTrans_RECID` | bigint | 0 | 20,000 | 5637186350 → 5974865145 |
| `TransOrigin_RECID` | bigint | 0 | 18,600 | 5637183728 → 5924208731 |
| `inventdimid` | varchar(400) | 0 | 13,047 | id13 20% · len ~17 |
| `Transorigin_Sinkdate` | datetime2 | 0 | 648 | 2024-08-12 17:37:03 → 2026-11-17 00:00:00 |
| `CompanyCode` | varchar(16) | 0 | 10 | com7 (90%) / dou7 (6%) / bnn (2%) / drph (2%) / lor (0%) / drl (0%) / gi02 (0%) / gi03 (0%) |

### `dbo.ITEC_SALES_TRANS_BY_SERIAL`

แถว ~80,605,508 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ITEC_INVOICEDATE` | date | 0 | 1,062 | len ~10 |
| `BRANCH` | int | 0 | 1,319 | 9 → 3177 |
| `ITEC_INVOICEID` | varchar(25) | 0 | 17,923 | len ~10 |
| `ITEC_ITEMNO` | varchar(40) | 0 | 3,334 | id13 75% · digits_only 84% · len ~13 |
| `ITEC_ITEM_NAME` 🔒 | varchar(200) | 0 | 3,299 | thai 11% · len ~46 |
| `ITEC_SERIAL` 🔒 | varchar(40) | 0 | 4,343 | digits_only 18% · len ~6 |
| `ITEC_QTY` | int | 0 | 15 | 1 (99%) / 2 (1%) / 3 (0%) / 5 (0%) / 4 (0%) / 9 (0%) / 10 (0%) / 6 (0%) |
| `ITEC_AMOUNTPBV` | money | 0 | 3,614 | -0.01 → 759872.0 |
| `ITEC_COSTPBV` | money | 2 | 2,082 | 0.0 → 80600.0 |
| `GroupCate` | nvarchar | 2 | 23 | thai 9% · len ~86 |
| `ITEC_CATEGORY` | varchar(50) | 0 | 25 | PREMIUM SMARTPHONE (38%) / SMARTPHONE (17%) / FILM FOR MOBILE AND TABLET (16%) / FLASH DRIVE AND MEMORY CARD … |
| `ITEC_SUB_CATEGORY` | varchar(100) | 0 | 108 | len ~15 |

### `dbo.transfer_ref_itec`

แถว ~12,459,965 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `stockin_id` | int | 0 | 122 | 16 → 10249 |
| `stockin_Branch` | int | 0 | 1,935 | 37 → 3177 |
| `stockout_id` | int | 0 | 17,402 | 1 → 8015621 |
| `stockout_branch` | int | 0 | 1,501 | 3 → 3106 |
| `stockout_datetime` | datetime | 0 | 19,999 | 2018-01-02 15:30:19 → 2026-11-17 14:38:46 |
| `stockin_datetime` | datetime | 0 | 20,000 | 2018-01-03 09:43:05 → 2026-11-17 18:27:08 |

### `dbo.ITEC_INVENT_ONHAND`

แถว ~1,809,318 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `StockDate` | datetime | 0 | 1 | 2026-11-17 00:00:00 → 2026-11-17 00:00:00 |
| `Warehouse` | int | 0 | 1,190 | 1 → 3310 |
| `Item No_` | varchar(40) | 0 | 4,206 | id13 64% · digits_only 68% · len ~13 |
| `Item Desc_` | varchar(200) | 0 | 4,199 | thai 6% · len ~52 |
| `Serial` 🔒 | varchar(40) | 0 | 8,580 | digits_only 20% · len ~9 |
| `QTY` | int | 0 | 114 | 1 → 12400 |
| `Cost ก่อน Vat /หน่วย` | money | 0 | 2,067 | 0.0 → 196511.3 |
| `Cost หลัง Vat /หน่วย` | money | 0 | 2,023 | 0.0 → 210267.09 |
| `Cost รวมก่อน Vat` | money | 0 | 3,377 | 0.0 → 197326.8 |
| `Cost รวมหลัง Vat` | money | 0 | 3,225 | 0.0 → 211140.0 |
| `วันที่ซื้อสินค้า` | datetime | 0 | 10,158 | 2013-09-27 17:52:37 → 2026-11-17 21:42:31 |
| `จำนวนวันที่ซื้อสินค้า` | int | 0 | 809 | 0 → 4799 |
| `วันที่รับสินค้า (StockIn)` | datetime | 2 | 17,834 | 2013-09-30 17:39:23 → 2026-11-17 21:42:31 |
| `จำนวนวันที่รับสินค้า` | int | 0 | 1,046 | 0 → 4796 |
| `ประเภทสินค้า` | varchar(50) | 0 | 79 | len ~13 |
| `Sub Category` | varchar(100) | 0 | 336 | len ~14 |
| `Brand` | varchar(50) | 0 | 195 | len ~6 |
| `Model` | varchar(100) | 22 | 2,104 | len ~18 |
| `ใบโอนสินค้า` | int | 0 | 73 | 0 → 2925 |
| `โอนไปที่` | int | 0 | 132 | 0 → 3294 |
| `เวลาที่โอน` | datetime | 0 | 300 | 1900-01-01 00:00:00 → 2026-11-17 21:47:39 |

### `dbo.ITEC_Tender_Receive2`

แถว ~33,703,682 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `Create Time` | date | 0 | 1,417 | len ~10 |
| `Sales ID` | int | 0 | 274 | 75 → 59944 |
| `Sales Branch (ID)` | int | 0 | 1,394 | 56 → 3177 |
| `จำนวนเงินที่ได้รับ` | float | 0 | 4,824 | 0.0 → 335800.0 |
| `จำนวนเงินที่ลูกค้าผ่อน` | float | 0 | 558 | 0.0 → 64900.0 |
| `ประเภทการชำระ1` | varchar(216) | 2 | 341 | thai 59% · len ~14 |
| `ประเภทการชำระ2` | varchar(20) | 0 | 95 | len ~5 |
| `Sales_Status` | int | 0 | 2 | 0 (99%) / 1 (1%) |

### `dbo.ITEC_SELL_RETURN_SINCE_2016`

แถว ~844,842 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `Return_ID` | int | 0 | 2,539 | 1 → 47655 |
| `Return_Branch` | int | 0 | 1,534 | 5 → 3177 |
| `Return_ProductNo` | varchar(40) | 0 | 5,616 | id13 55% · digits_only 79% · len ~13 |
| `Return_SerialNo` 🔒 | varchar(40) | 0 | 7,906 | digits_only 25% · len ~8 |
| `Return_Number` | int | 0 | 47 | 1 → 509 |
| `Return_PricePerUnit` | money | 9 | 3,186 | -3027.79 → 158763.85 |
| `Return_TotalPriceBV` | money | 9 | 3,333 | -3027.79 → 1491588.0 |
| `Return_TotalPriceAV` | money | 9 | 3,294 | -3239.74 → 1596000.0 |
| `Cost_per_unit` | money | 0 | 3,323 | 0.0 → 141552.0 |
| `Return_TotalCostBV` | money | 0 | 3,482 | 0.0 → 177018.32 |
| `Staff_ID` | int | 0 | 3,517 | 1 → 36278 |
| `Staff_Name` 🔒 | varchar(201) | 0 | 3,420 | thai 99% · len ~16 |
| `ประเภทการรับเงิน` | varchar(20) | 0 | 223 | len ~6 |
| `From_Sell_ID` | int | 0 | 13,357 | 1 → 3134236 |
| `From_Sell_Branch` | int | 0 | 1,526 | 4 → 3177 |
| `Return_DateTime` | datetime | 0 | 19,460 | 2016-01-02 10:13:18 → 2026-11-17 21:17:47 |

## ตารางทั้งหมด (เรียงตามจำนวนแถว)

ตารางที่ไม่ได้ profile ดูคอลัมน์ได้ที่ `_data/columns.csv` · index ที่ `_data/indexes.csv` · ชื่อขึ้นต้น backup / tmp / test / log มักเป็นของชั่วคราว

| ตาราง | ชนิด | แถว | คอลัมน์ | PK |
|---|---|--:|--:|---|
| `dbo.Transaction_ITEC_tracking` | TABLE | 349,021,673 | 19 |  |
| `dbo.Transaction_ITEC` | TABLE | 348,880,475 | 8 |  |
| `dbo.Transaction_FO` | TABLE | 284,530,875 | 20 |  |
| `dbo.ITEC_SALES_TRANS_BY_SERIAL` | TABLE | 80,605,508 | 12 |  |
| `dbo.ITEC_Tender_Receive2` | TABLE | 33,703,682 | 8 |  |
| `dbo.ITEC_Tender_Receive` | TABLE | 32,584,945 | 7 |  |
| `dbo.BI_Itec_vs_FO_2025_SalesInvoice` | TABLE | 21,159,431 | 16 |  |
| `dbo.BI_Itec_vs_FO_2024_SalesInvoice` | TABLE | 20,629,310 | 16 |  |
| `dbo.BI_Itec_vs_FO_2023_SalesInvoice` | TABLE | 17,956,067 | 16 |  |
| `dbo.BI_Itec_vs_FO_2022_SalesInvoice` | TABLE | 15,727,115 | 16 |  |
| `dbo.BI_Itec_vs_FO_2021_SalesInvoice` | TABLE | 13,674,163 | 16 |  |
| `dbo.transfer_ref_itec` | TABLE | 12,459,965 | 6 |  |
| `dbo.BI_Itec_vs_FO_2020_SalesInvoice` | TABLE | 10,882,043 | 16 |  |
| `dbo._tmp_sales_header_itec` | TABLE | 10,067,736 | 6 |  |
| `dbo.iPhone_non_iPhone_Sales_by_Payment` | TABLE | 3,073,504 | 13 |  |
| `dbo.ITEC_Sales_tender_dec25_jan26` | TABLE | 1,947,955 | 7 |  |
| `dbo.ITEC_Onhand_as_of_2025-08-04` | TABLE | 1,930,676 | 13 |  |
| `dbo.ITEC_Onhand_as_of_2025-08-26` | TABLE | 1,885,866 | 21 |  |
| `dbo.ITEC_Onhand_as_of_2025-08-28` | TABLE | 1,884,063 | 23 |  |
| `dbo.ITEC_Onhand_as_of_2025-08-27` | TABLE | 1,876,883 | 21 |  |
| `dbo.ITEC_Onhand_as_of_2025-09-22` | TABLE | 1,829,142 | 24 |  |
| `dbo.ITEC_INVENT_ONHAND` | TABLE | 1,809,318 | 21 |  |
| `dbo.ITEC_Tender_receive3` | TABLE | 1,703,007 | 11 |  |
| `dbo.ITEC_Tender_receive_detial` | TABLE | 880,617 | 10 |  |
| `dbo.ITEC_SELL_RETURN_SINCE_2016` | TABLE | 844,842 | 16 |  |
| `dbo.ITEC_Tender_receive_detial2` | TABLE | 841,162 | 15 |  |
| `dbo.ITEC_CREDITNOTE_SINCE_2016` | TABLE | 742,725 | 12 |  |
| `dbo.FO_PRODUCT_MASTER` | TABLE | 449,296 | 15 |  |
| `dbo.FO_PRODUCT_MASTER_v3` | TABLE | 153,797 | 23 |  |
| `dbo.FO_PRODUCT_MASTER_v2` | TABLE | 153,797 | 14 |  |
| `dbo.ITEC_Account_AgingFIFO_2026-11-01` | TABLE | 28,418 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2024-12-01` | TABLE | 28,035 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2026-10-01` | TABLE | 28,024 | 7 |  |
| `dbo.ITEC_Onhand_as_of_2025-07-07` | TABLE | 27,666 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2026-05-01` | TABLE | 27,488 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2025-05-01` | TABLE | 27,471 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2025-06-01` | TABLE | 27,369 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2026-09-01` | TABLE | 27,359 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2025-04-01` | TABLE | 27,222 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2025-07-01` | TABLE | 27,109 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2025-03-01` | TABLE | 27,064 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2024-11-01` | TABLE | 27,057 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2025-02-01` | TABLE | 27,037 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2026-08-01` | TABLE | 27,026 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2026-07-01` | TABLE | 26,764 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2026-04-01` | TABLE | 26,726 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2025-12-01` | TABLE | 26,677 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2026-06-01` | TABLE | 26,651 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2024-10-01` | TABLE | 26,428 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2025-01-01` | TABLE | 26,385 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2025-11-01` | TABLE | 26,245 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2025-10-01` | TABLE | 26,066 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2024-06-01` | TABLE | 26,026 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2026-03-01` | TABLE | 26,023 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2025-09-01` | TABLE | 25,943 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2024-09-01` | TABLE | 25,835 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2026-02-01` | TABLE | 25,799 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2024-05-01` | TABLE | 25,704 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2024-04-01` | TABLE | 25,670 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2024-03-01` | TABLE | 25,660 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2025-08-01` | TABLE | 25,614 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2024-02-01` | TABLE | 25,487 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2024-07-01` | TABLE | 25,412 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2026-01-01` | TABLE | 25,288 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2024-08-01` | TABLE | 25,254 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2023-12-01` | TABLE | 25,133 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2023-11-01` | TABLE | 24,936 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2024-01-01` | TABLE | 24,935 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2023-08-01` | TABLE | 24,736 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2023-07-01` | TABLE | 24,610 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2023-06-01` | TABLE | 24,589 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2023-10-01` | TABLE | 24,577 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2023-05-01` | TABLE | 24,481 | 7 |  |
| `dbo.ITEC_Account_AgingFIFO_2023-09-01` | TABLE | 24,325 | 7 |  |
| `dbo.Exclude_item_not_change_Derived_dimension` | TABLE | 9,106 | 11 |  |
| `dbo.FO_SUBCATEGORY_MASTER` | TABLE | 3,924 | 4 |  |
| `dbo.FO_SUBCATEGORY_MASTER_v2` | TABLE | 3,735 | 4 |  |
| `dbo.ITEC_BRANCH` | TABLE | 3,394 | 11 |  |
| `dbo.FO_DerivedDimension_MASTER_v2` | TABLE | 3,011 | 7 |  |
| `dbo.FO_DerivedDimension_MASTER` | TABLE | 1,429 | 7 |  |
| `dbo.FO_CATEGORY_MASTER` | TABLE | 566 | 4 |  |
| `dbo.FO_CATEGORY_MASTER_v2` | TABLE | 512 | 4 |  |
| `dbo.FO_GROUPCATEGORY_MASTER` | TABLE | 237 | 4 |  |
| `dbo.FO_GROUPCATEGORY_MASTER_v2` | TABLE | 219 | 4 |  |
| `dbo.dow_itec_sales_cn_exc7273_daily` | TABLE | 78 | 3 |  |
| `dbo.FO_GROUPCATE_MASTER` | TABLE | 71 | 3 |  |
| `dbo.Exclude_not_add_Derived_dimension` | TABLE | 17 | 22 |  |
| `dbo.view_itec_payment` | VIEW | – | 8 |  |

[[DB Catalog]] · [[D365 PROJECT_1 - Query Guide]] · [[D365 PROJECT_1 - Lookups]]
