# Join Rules

**กฎการ join ทั้งหมด — ภายในแต่ละฐาน และข้ามระบบ** พร้อมอัตรา join ติดที่วัดจริง · ใช้คู่กับ [[Metric Dictionary]] (ตัวเลขเอาจากไหน) และ Query Guide ของแต่ละฐาน
ช่อง "วัดแล้ว" = % ที่ join ติดจริง + วันที่ / ที่มา · `[ยังไม่วัด]` = เส้นที่ควรถูกแต่ยังไม่ได้ทดสอบ · index ของทุกตาราง → `<BU - ฐาน>/_data/indexes.csv`

---

## 0 · กฎทั่วไป (ทุกฐาน)

| # | กฎ | ตัวอย่างที่เคยพลาด |
|---|---|---|
| 1 | **คีย์ผสมต้อง join ครบทุกคอลัมน์** | ITEC `ID` นับแยกต่อสาขา → ต้อง `ID + Branch` · D365 ทุกตารางต้องมี `SysCompanyId` |
| 2 | **ตาราง snapshot ต้องกรองวันก่อน join** | K2 `COLLECTION_OD` ไม่กรอง `EXTRACT_DATE` = สัญญาซ้ำ ~130 เท่า |
| 3 | **grain ไม่นิ่ง → `DISTINCT` / `ROW_NUMBER()` ก่อน join** | ITEC-MIS `dim_mem_itec` 1 บิลหลายแถว → ยอดถูกคูณ · D365 item master ซ้ำ 6 คีย์ |
| 4 | **`LEFT JOIN` แล้วกรองคอลัมน์ฝั่งขวาใน `WHERE` = กลายเป็น `INNER JOIN`** | D365 `FO_PRODUCT_MASTER` → สินค้าที่ไม่อยู่ใน master หายเงียบ · กรองใน `ON` แทน |
| 5 | **ชนิดข้อมูลต้องตรง** — cast ก่อน (ห้าม cast รหัสสินค้า/เลขบัตรเป็นตัวเลข) | K2 `OCCUPATION_CODE` ต้อง cast เป็นข้อความ · `INSTALL_OD_*` เป็น nvarchar · `[ITEC-ITEMNO]` ยาว 1–35 ตัว |
| 6 | **collation / ตัวพิมพ์** — ข้ามฐานใช้ `COLLATE DATABASE_DEFAULT` · เทียบตัวพิมพ์ใช้ `COLLATE Thai_BIN2` · D365 ฝั่ง BCLS ตัวใหญ่ → `UPPER()` | union K2 + ITOS error ถ้าไม่ COLLATE |
| 7 | **ค่าว่างปลอม** — `'NULL'` (ข้อความ) · `''` · `0` · `'PENDING'` · `xxxx` (masked) ต้องแปลงเป็น NULL ก่อน join | D365 `INVENTSERIALID = 'NULL'` 116M แถว |
| 8 | **ข้ามเซิร์ฟเวอร์ / linked server: อย่า join ตารางใหญ่ในฝั่งฐาน** — ดึงแยก (กรองแคบ) แล้ว join ใน pandas | ITOS remote nested loop ทีละแถว |
| 9 | **ชื่อคอลัมน์หลอก** — เชื่อข้อมูล ไม่เชื่อชื่อ | ITOS `ADDR_DISTRICT` = รหัสตำบล · K2 `CUSTOMER_CARD` = งวดผ่อน ไม่ใช่ลูกค้า · `PAY_*` = ที่ต้องจ่าย |
| 10 | **วัดอัตรา join ติดทุกครั้งที่ใช้เส้นใหม่** (นับแถวก่อน–หลัง · orphan) แล้วบันทึกลงโน้ตนี้ | – |

---

## 1 · ภายในแต่ละฐาน

### ITEC-Rep → [[ITEC-Rep - Query Guide]]

| จาก | ไป | เงื่อนไข | ความสัมพันธ์ | วัดแล้ว / index |
|---|---|---|---|---|
| `SellItem` | `Sell` | `ID = ID AND Branch = Branch` | n:1 | PK `Sell(ID, Branch)` |
| `Cus2Sell` | `Sell` | `SellID = ID AND SellBranch = Branch` | n:1 (บิลมีลูกค้าได้หลายคน) | index `Cus2Sell(SellID, SellBranch)` |
| `Cus2Sell` | `Customer2` | `CusCode` | n:1 | PK `Customer2(CusCode)` |
| `CNCusItem` | `SellItem` | `SellID = ID AND SellBranch = Branch AND Product AND Serial` | n:1 | – |
| `CNCusItem` | `CNCus` | `ID + Branch` | n:1 | – |
| `FullTaxInv` | `Sell` | `SellID = ID AND SellBranch = Branch` | n:1 | – |
| `SellItem` | `Product` | `Product` | n:1 | PK `Product(Product)` |
| `Product` | `Category` → `GroupCat` | `CategoryID = Category.ID` · `Category.GroupCatID` | n:1 | – |
| `Sell` | `Branch` → `Zone` | `Sell.Branch = Branch.ID` · `Branch.ZoneID` | n:1 | – |
| `Cost` | `SellItem` | `ID, Branch, Product, Serial` (+ `TType`, `TID`) | – | `[ยังไม่วัด]` |
| ❌ | | `Sell.CusCode` → `Customer2` | ไม่ใช่ลูกค้าจริง (รหัสทั่วไป) | ใช้ `Cus2Sell` |

### ITEC-MIS (view) → [[ITEC-MIS - Query Guide]] · [[ITEC-MIS - Data Dictionary]]

| จาก | ไป | เงื่อนไข | วัดแล้ว |
|---|---|---|---|
| `fact_sales_itec` | `dim_item_itec` | `ItemId` | ✅ 100% |
| `fact_sales_itec` | `dim_branch_itec` | `SalesBranch = Branch` | ✅ 100% |
| `fact_sales_itec` | `dim_officer_itec` | `SalesOfficerId = OfficerID` | ✅ ~100% |
| `fact_sales_itec` | `dim_mem_itec` | `SalesId + SalesBranch` (**DISTINCT ก่อน**) | ⚠️ 89.2% |
| `fact_sales_itec` | `dim_sales_header_itec` | `SalesId + SalesBranch` | ⚠️ 77.3% |
| `dim_branch_itec` | `ci.clean_branch` | `Branch = Branch_ID` | ✅ 100% |
| `ci.monthly_item_sale_itec` · `…_inventory_itec` | `dim_item_itec` | `PRODUCT_ID = ItemId` | ✅ 99.2% · 100% |
| `ci.integrated_sale_and_inventory` | `dim_item_itec` | `PRODUCT_ID_MAIN = ItemId` | ✅ 99.9% |
| `fact_sales_itec` | `fact_bank_itec` | `SalesId` | `[ยังไม่วัด]` |
| `fact_trans_fo` | `dim_item_itec` | `[ITEC-ITEMNO] = ItemId` | `[ยังไม่วัด]` |

### CRM → [[CRM - Query Guide]] · [[CRM - Data Dictionary]]

| จาก | ไป | เงื่อนไข | หมายเหตุ |
|---|---|---|---|
| `members` | `customer_master` | `customer_master_id = id` | n:1 |
| `member_auth` | `members` | `member_id = members.id` | ⚠️ **ไม่ใช่** `members.member_id` |
| `customers_order_ingestion` | `customer_master` | `crm_customer_master_id = id` | n:1 |
| `customers_order_items_ingestion` | `customers_order_ingestion` | `order_ref` | n:1 |
| `order_payment_info` | ITEC `Sell` | `sell_id + sell_branch_id` = `ID + Branch` | `[ยังไม่วัด]` |
| ไม่มี FK ประกาศ · index อยู่ที่ `_data/indexes.csv` | | | |

### K2 → [[K2 - Query Guide]] · [[K2 - Business Rules]] ข้อ 5

| จาก | ไป | เงื่อนไข | วัดแล้ว |
|---|---|---|---|
| `CONTRACT` | `PRODUCT` | `PRODUDCT_ID = PRODUCT_ID` (สะกดผิด) — เส้นตรงไปหาเครื่อง | ✅ 288,197 / 288,207 |
| `CONTRACT` | `PERSON` / `ADDRESS` | `PERSON_ID` | ✅ 288,195 / 403,278 |
| `CONTRACT` | `APPLICATION` | `APP_ID` | ✅ |
| `CONTRACT` | `INVOICE` / `CUSTOMER_CARD` / `GUARANTOR` | `CONTRACT_ID` | ✅ |
| `REPAYMENT` | `CUSTOMER_CARD` | `CUSTOMER_CARD_ID = ID` | ✅ **99.9998%** (แน่นที่สุด) · `INSTALL = INSTALL_NUM` ทุกแถว |
| `REPAYMENT` | `CONTRACT` | **`CONTRACT_ID`** (ใช้เป็นหลัก · มี index) | ⚠️ `CONTRACT_NUMBER` ให้ผลต่างกัน 33 แถว |
| `REPAYMENT` (ดาวน์) | `APPLICATION` | `APP_ID` | เงินดาวน์ผูกใบสมัคร ไม่ใช่สัญญา |
| `INVOICE` | `CUSTOMER_CARD` | `CUSTOMER_CARD_ID` | 1 ใบต่อ 1 งวด |
| `COLLECTION_OD` | `CONTRACT` | `CONTRACT_ID` **+ `EXTRACT_DATE`** | ต้องกรองวัน |
| `CONTRACT.STATUS_ID` | `MT_STATUS` | `= HP_STA_ID` | ✅ |
| `PERSON.OCCUPATION_CODE` | `MT_OCCUPATION` | `= Ocpt_ID` (cast เป็นข้อความ) | ⚠️ 87.9% |

### ITOS → [[ITOS - Query Guide]] · [[ITOS - Query Cookbook]]

| จาก | ไป | เงื่อนไข | วัดแล้ว |
|---|---|---|---|
| `ext_collection.S_CONTRACT` | `dbo.M_CUST_CUSTOMER` | `CONTRACT_CUSTCODE = CUSTOMER_CODE` | ✅ 100% (16 พ.ย.) |
| `S_CONTRACT` | `ext_collection.S_CUSTOMER` | `CONTRACT_CUSTCODE = CUST_CODE` | ✅ orphan 0 |
| `S_CONTRACT` | `S_CUSTTEL` | `TEL_CUSTCODE = CONTRACT_CUSTCODE` | – |
| `S_ASSET` · `S_OUTSTANDING` | `S_CONTRACT` | `ASSET_CONTRACTNO` · `OUTS_CONTRACTNO` = `CONTRACT_NO` | – |
| `M_CUST_PHONE_NO` · `M_CUST_ADDRESS` | `M_CUST_CUSTOMER` | `CUSTOMER_ID` | 1:n |
| `COLLECTION_S_ADDRESS` | `HP_COMMON_PROVINCE / DISTRICT / SUBDISTRICT` | **รหัส** 2 / 4 / 6 หลัก (`ADDR_DISTRICT` = รหัส**ตำบล**) | join ด้วยชื่อได้ NULL ทั้งหมด · ซ้ำ → `ADDR_ID` มากสุด |
| ไม่มี PK/FK/index ใน catalog · ใส่ `NOLOCK` ไม่ได้ | | | |

### D365 → [[D365 syndpdev001 - Query Guide]] · [[D365 PROJECT_1 - Query Guide]]

| จาก | ไป | เงื่อนไข | หมายเหตุ |
|---|---|---|---|
| ทุกตาราง `syndpdev001` | กันเอง | **`+ SysCompanyId`** ทุกเส้น | ขาด = ข้อมูลข้ามบริษัทปน |
| `tb_SalesInvoice` | `tm_Item` | `SysCompanyId + ItemId` | item master ซ้ำ 6 คีย์ → `ROW_NUMBER()` |
| `tb_SalesInvoice` | `tm_Customer` | `SysCompanyId + CustomerAccount` | ชื่อใน tm_Customer ถูก mask |
| `tb_SalesInvoice` | `tm_Warehouse` | `SysCompanyId + WarehouseId` | – |
| `Transaction_FO` | คลัง | `CompanyCode + INVENTLOCATIONID` | คู่กันเสมอ |
| `Transaction_FO` | `tb_InventTrans` | `InventTrans_RECID = RecId` `[อนุมาน จากชื่อ · ยังไม่วัด]` · บริษัท `UPPER()` ทั้งสองฝั่ง | ฝั่ง BCLS ตัวใหญ่ |
| `purchtable` | `vendtable` → `dirpartytable` | ชื่อผู้ขายใช้ `dirpartytable.name` | `tb_PurchOrder` ไม่มี com7 |

### GI Core → [[GI Core - Query Guide]] (FK ประกาศจริง 304 เส้น — `_data/fks.csv`)

| จาก | ไป | เงื่อนไข |
|---|---|---|
| `interesting` · `testdrive` · `booking` | `customers` | `id_customer_2 = id_customer` (✅ orphan 0) |
| `lead` → `interesting` · `follow_lead` → `lead` | | `id_in_2 = id_in` · `id_lead_2 = id_lead` (หลุด 2 แถว) |
| `booking_contract` · `booking_slip` · `booking_gift` · … | `booking` | `id_booking_2 = id_booking` |
| `booking` | `cars_colors` → `cars_series` | `id_car_color = id_color` · `id_serie_2 = id_serie` |
| `taxi` | `customers` | `id_cus_2 = id_customer` ⚠️ ว่าง 72% (lead ยังไม่ผูก) |
| `taxi_*` | `taxi` | `id_taxi_2 = id_taxi` |
| `customers` | `districts → amphures → provinces → geographies` | `id_district_2` · `amphure_id_2` · `province_id_2` · `geography_id_2` |
| ทุกตาราง | `locations` · `user` | `id_location_2` · `id_user_2` |

### EV7 Taxi DB → [[EV7 Taxi DB - Query Guide]]

| จาก | ไป | เงื่อนไข | หมายเหตุ |
|---|---|---|---|
| `EV7_CUSTOMER_CARD` · `EV7_SMARTTAXI_HISTORY_STATUS_CHARGE` | `EV7_ContractInformation` | `CONTRACT_NO` | – |
| `EV7TobePaid` · `EV7_NOTIFY` | 〃 | `ContractNo` / `contractNo` | – |
| `EV7_HISTORY_COLLECTION` | 〃 | `CONTRACT_ID` | – |
| `STATUS_ID` ทุกตาราง | `MAS_STATUS` | `STATUS_ID` (แยกตาม `TYPE`) | – |
| `EV7_CUSTOMER_OPERATION` | สัญญา | ไม่มี `CONTRACT_NO` ตรง — ผ่าน VIN / ทะเบียน / เลขบัตร | `[ยังไม่วัด]` |
| GPS `EV7_SMARTTAXI_TRACKING` | รถ | **VIN** (ไม่ใช่ `car_id`) · dedupe `(vin, gps_time)` | `car_id` ซ้ำข้ามศูนย์ |

---

## 2 · ข้ามระบบ

| จาก | ไป | คีย์ | วัดแล้ว |
|---|---|---|---|
| CRM `members.member_id` | ITEC `Customer2.CRMID` | `M` + 12 หลัก | ✅ 98.7% (sample 20k · 13 พ.ย.) · ITEC มี CRMID 36% |
| CRM `members.itec_cuscode` | ITEC `Customer2.CusCode` | ตรง (ใช้คู่กับ member_id) | ✅ 100% ในคู่ที่เจอ · `IN` บน itec_cuscode ตรงๆ แทบไม่เจอ |
| ITEC-MIS `dim_mem_itec.crmid` | CRM `members.member_id` | 〃 | มีค่า 57% |
| ITEC `SellItem.Product` | D365 `tm_Item.ReferenceId` | รหัสสินค้า | ✅ com7 97% · bnn 76% · dou7 56% |
| D365 `Transaction_FO.[ITEC-ITEMNO]` | ITEC `Product` | รหัสสินค้า (ห้าม cast) | 64 รหัสไม่ติด = `ITEC-ITEMNO` เท่ากับ `FO-ITEMNO` |
| K2 `PERSON.TAX_ID` | ITOS `M_CUST_CUSTOMER.IDENTITY_NO` | เลขบัตร (checksum) | ✅ 40,260 คนอยู่ทั้งสอง (16 พ.ย.) |
| CRM `member_auth.identity_no` | K2 / ITOS | เลขบัตร | 5,090 / 13,360 (CRM เห็นเลขบัตรแค่ ~150k) |
| CRM มือถือ | K2 / ITOS มือถือ | มือถือ + **ต้องเช็กชื่อ** | ≤ 159k / ≤ 416k (เพดาน ก่อนเช็กชื่อ) |
| ITEC `Customer2` เลขบัตร | K2 / ITOS | เลขบัตร | ⛔ รอ UNMASK |
| ITOS `S_ASSET.ASSET_SERIALNO` / `ASSET_IMEI` | ITEC `SellItem.Serial` | serial / IMEI | `[ยังไม่วัด]` |
| CRM `order_payment_info.sell_id + sell_branch_id` | ITEC `Sell.ID + Branch` | – | `[ยังไม่วัด]` |
| GI Core `taxi.id_taxi` | EV7 `EV7_CUSTOMER_OPERATION.id_taxi` | id | ✅ 2,843 / 2,844 (18 พ.ย.) |
| GI Core `customers.IdentityCard` | EV7 `identitycard` | เลขบัตร | ✅ 2,839 / 2,840 |
| D365 `SysCompanyId` (`dou7` `bnn`) | CRM / ITEC บริษัท | ชื่อบริษัทที่ทำความสะอาด | 1,609 บริษัท vs 513k ระเบียนบริษัทใน CRM · ภาษีถูก mask |

กติกาจับคู่ "คน" ข้ามระบบ (L1 เลขบัตร → Link → ชื่อ + มือถือ / อีเมล / วันเกิด · ชื่ออย่างเดียวห้ามรวม · เลขบัตรต่างกันห้ามรวม · เบอร์ที่ ≥ 5 ชื่อใช้ร่วมห้ามใช้) → [[Master Customer - Profile & Matching]]

---

## 3 · ทำความสะอาดคีย์ก่อน join

**เลขบัตร 13 หลัก + checksum** (หลักที่ 13 = (11 − Σ หลัก i × (14 − i)) mod 11 mod 10)

```python
import re
def thai_id(v):
    d = re.sub(r"\D", "", str(v or ""))
    if len(d) != 13 or d[0] == "0":          # ขึ้นต้น 0 = เลขผู้เสียภาษีนิติบุคคล
        return None
    return d if int(d[12]) == (11 - sum(int(d[i]) * (13 - i) for i in range(12)) % 11) % 10 else None
```
```sql
-- MySQL 8 (ดู scripts/evgi/verify_gicore.py)
REGEXP_REPLACE(col, '[^0-9]', '')  → แล้วตรวจ SUBSTRING(...,13,1) = MOD(11 - MOD(Σ SUBSTRING(...,i,1) * (14-i), 11), 10)
```

**มือถือ**: ตัดอักขระที่ไม่ใช่ตัวเลข · `66xxxxxxxxx` → `0xxxxxxxxx` · ต้องตรง `^0[689]\d{8}$` · ตัดเบอร์ที่ masked (`0xxxxxx`)
**อีเมล**: ตัวเล็ก + trim · ตัดโดเมนบริษัท/placeholder (GI Core `@goldintegrate.com` · CRM `@comseven.com` = พนักงาน)
**ชื่อ**: แยกคำนำหน้า (คุณ · นาย · นาง · น.ส. · Mr. · Ms.) ออกจากชื่อที่ใช้เทียบ แต่**เก็บไว้**ในคอลัมน์ `title` (ได้เพศ/สถานะสมรส) · แยกชื่อ/นามสกุล · กฎเต็มใน `D:\SSOT_TEST\02_code\ssot\cleanse.py`
**วันเกิด**: ไม่ clean — เก็บตามที่กรอก (แปลงแค่ พ.ศ. → ค.ศ.) · 1 ม.ค. ไม่ใช้เป็นคีย์จับคู่ (มติ review 2026-11-20 → [[Master Customer - Profile & Matching]])
**รหัสสินค้า / serial**: trim · **ห้าม cast เป็นตัวเลข** · `'NULL'` / `'PENDING'` / `''` → NULL
**ที่อยู่**: join ด้วยรหัสพื้นที่ ไม่ใช่ชื่อ (ชื่ออำเภอซ้ำข้ามจังหวัด เช่น เฉลิมพระเกียรติ · จอมทอง) → [[Thai Administrative Dimension]]

[[DB Catalog]] · [[Metric Dictionary]] · [[Master Customer - Profile & Matching]] · [[Customer Identity]]
