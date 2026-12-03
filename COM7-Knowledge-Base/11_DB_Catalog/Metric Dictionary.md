# Metric Dictionary

**ตัวเลขที่ถูกถามบ่อย → เอาจากตารางไหน · กรองอะไร · สูตรอะไร · ระวังอะไร** — สกัดจากงานที่เคยทำจริงและตรวจกับฐานแล้ว
ทุกข้อมีช่อง **ที่มา** (สคริปต์ / โน้ต / วันที่ตรวจ) · ข้อที่ยังไม่ได้ยืนยันติด `[อนุมาน]` · โครงสร้างตาราง → [[DB Catalog]]

> กติกาอ่าน: **ใช้ตามนี้ก่อน** ถ้าได้ตัวเลขแปลก ให้ย้อนดูที่มา — กฎหลายข้อเคยถูกแก้หลังเทียบกับของจริง (มีบันทึกว่าแก้เพราะอะไร)

---

## ITEC — ยอดขายค้าปลีก

| อยากได้ | ตาราง | กรอง / สูตร | ระวัง | ที่มา |
|---|---|---|---|---|
| **ยอดขาย (บาท)** แบบเร็ว | ITEC-MIS `rpt.fact_sales_itec` | `Status = 0` · `SUM(SalesAmount)` · ตัด `SHOP_BRAND = 'Audit'` (join `ci.clean_branch`) | Status 1 มีบรรทัดเดียว 8.4 แสนล้าน · สาขา Audit = รายการบัญชี 1.9 หมื่นล้าน · กันแถว `ABS(SalesAmount) > 1,000,000` ไว้ตรวจก่อน (เช่น SOCIALCARE001 ต.ค. 2026 = 8.3 แสนล้าน 1 แถว) | [[ITEC-MIS - Query Cookbook]] · `scripts/itec/fact_sales_enriched.sql` |
| ยอดขายจากตารางดิบ | ITEC-Rep `Sell` / `SellItem` | `Sell.Status = 0` · หัวบิล `TotalPrice` · บรรทัด `PAV × Number` (รวม VAT) / `PBV × Number` (ก่อน VAT) | join `ID` + `Branch` คู่กันเสมอ · บรรทัดยังไม่ได้เทียบยอดกับหัวบิล `[อนุมาน]` | [[ITEC-Rep - Query Guide]] |
| **กำไรขั้นต้น / margin** | `fact_sales_itec` | `GPAmount` · margin% = (ขาย − ทุน) / ขาย × 100 · ขาย 0 + ทุน 0 = 0% · ขาย 0 แต่มีทุน = ไม่มีตัวหาร (NULL) | ขาดทุนวัดจาก margin หลังปัด 2 ตำแหน่ง | `fact_sales_enriched.sql` |
| **ยอดสุทธิหลังคืน** | `Sell` − `CNCus` / `CNCusItem` | คืนผูกบิลเดิมด้วย `CNCusItem.SellID + SellBranch + Product + Serial` | ช่วงเวลาของใบลดหนี้ ≠ วันขาย — ตัดสินใจก่อนว่าจะนับตามวันไหน | [[ITEC-Rep - Query Guide]] |
| **สินค้าขายจริง vs ไม่ใช่** | `dim_item` (`ci.dim_item` จาก `fact_sales_enriched.sql`) | `product_status`: `DEMO` (ชื่อขึ้นต้น `D7@` / หมวด Demo) · `SERVICE` (หมวด Service / Smile / ยี่ห้อ SERVICE) · `PROMO` (Promo Operator / Reserve) · `ACTIVE` | `item_id` ซ้ำ → เลือก ACTIVE > DEMO > SERVICE > PROMO แล้วแถวที่ข้อมูลครบกว่า · ตัด suffix `D7` `-FA` `-D` `D` เป็น base item | `fact_sales_enriched.sql` |
| ยอดขายตามหมวด | `dim_item_itec` | `GROUP BY CategoryName` **คู่ `GroupCategoryName` เสมอ** | ชื่อหมวดเดียวกันอยู่หลายกลุ่ม | [[D365 F&O - Query Cookbook]] |
| ยอดต่อจังหวัด | `dim_branch_itec` / `ci.clean_branch` | รวม `กรุงเทพฯ` `กรุงเทพ` `กรุงเทพมหานคร` → Bangkok | บางสาขาจังหวัดผิด (Studio 7 Mega Bangna = Trat) | `fact_sales_enriched.sql` · [[Data Standardization & Quality]] |
| ยอดซื้อของสมาชิก CRM | `fact_sales_itec` + `dim_mem_itec` | `SELECT DISTINCT salesid, salesbranch, crmid` ก่อน join | ไม่ DISTINCT = ยอดถูกคูณ · `memcode` เป็นช่องกรอกอิสระ ใช้ `crmid` | [[ITEC-MIS - Query Cookbook]] R4 |
| **ยอดจอง (pre-order) / วันวางขาย** | `rpt.booking_list` · `ci.npi_iphone` | วันขายจริง = **วันที่มีการรับเครื่องมากที่สุด** ไม่ใช่ `MIN(finish date)` | บางรายรับเครื่องวันจอง (รุ่นเก่ามีสต็อก) → MIN ให้ช่วงสั้นผิด · ตรวจทั้ง false positive และ iPhone ที่ตกหล่น | `scripts/itec/booking_launch2.py` · `booking_check.py` |
| สต็อกสิ้นเดือน | `rpt.onhandendmonth_itec` | `OnHandAsOf` · `Qty` | – | [[ITEC-MIS - Data Dictionary]] |

## CRM — สมาชิก

| อยากได้ | ตาราง | กรอง / สูตร | ระวัง | ที่มา |
|---|---|---|---|---|
| จำนวนสมาชิก | `members` | นับ `member_id` | 8.6M · รวมสมาชิกนักศึกษา (`is_student`) | [[CRM - Data Dictionary]] |
| **ลูกค้าไม่ซ้ำ** | `customer_master` (cleansing) | 21.0M → คน 20.4M → **ไม่ซ้ำ 17.9M** (ซ้ำ 12.3%) | ไม่นับ: บริษัท 513k · ร้าน 3k · ชื่อปลอม 86k · ไม่มีข้อมูลระบุตัว 30k · ชื่อมีคำนำหน้า | `Customer_Cleansing_SSOT_v9.pptx` · `scripts/crm/crm_cleansing.ipynb` (16 พ.ย.) |
| ยอดซื้อสะสมต่อลูกค้า | `customer_master` | `amount_yearly` / `amount_6months` / `amount_3months` / `amount_monthly` + ช่วง `period_*_at` | คำนวณโดยระบบ CRM — นิยามยังไม่ได้ตรวจเทียบ ITEC `[อนุมาน]` | [[CRM - Data Dictionary]] |
| ลูกค้าใช้ BU ไหน | `customer_master` | ธง `bnn` `studio7` `education` `caseclub` `tire` | – | – |
| พนักงานซื้อเอง | `customer_master.is_staff` · อีเมล `@comseven.com` · `orders.is_com7_staff` | ตัดออกจากยอดลูกค้า | – | cleansing |

## K2 — สินเชื่อ UFUND เดิม

| อยากได้ | ตาราง | กรอง / สูตร | ระวัง | ที่มา |
|---|---|---|---|---|
| **งวดนี้จ่ายแล้วหรือยัง** | `CUSTOMER_CARD` | `RECEIPT_NUMBER IS NOT NULL` = จ่ายแล้ว | จ่ายแล้ว ≠ จ่ายตรงเวลา (จ่ายล่วงหน้า 30,810 งวด) | [[K2 - Business Rules]] ข้อ 2 (ตรวจ 26 ส.ค.) |
| **จ่ายล่าสุดเมื่อไหร่ / วันเงินเข้าจริง** | `REPAYMENT` join `CUSTOMER_CARD` ON `c.ID = r.CUSTOMER_CARD_ID` | `REPAY_TYPE = 2 AND STATUS_ID = 33` · วันเงินเข้า = **`REPAY_DATE`** · ล่าสุด = `MAX(REPAY_DATE)` ต่อสัญญา | **อย่าใช้ `PAY_DATE`** แทนวันครบกำหนด (ตรง `DUEDATE` แค่ 54%) · join `CUSTOMER_CARD_ID` ติด 99.9998% | [[K2 - Payment & Invoice]] (ตรวจ 1 ก.ย. / 12 ต.ค.) |
| **เงินที่รับจริง (ค่างวดเต็ม)** | `REPAYMENT` | `REPAY_TYPE = 2 AND STATUS_ID = 33` → `PAY_SUM_AMT` (= ค่างวด + VAT + เบี้ยปรับ + ค่าติดตาม − ส่วนลด) | `PAY_*` = ยอดที่ต้องชำระ · `REPAY_*` = ที่ชำระจริง (ตรงข้ามกับที่ชื่อชวนคิด) · `STATUS_ID 32` = ยังไม่จ่าย | [[K2 - Payment & Invoice]] |
| เฉพาะค่างวด | `REPAYMENT` | `PAY_AMT + PAY_VAT` ของแถวเดียวกัน | `PAY_AMT` อย่างเดียวคือก่อน VAT | 〃 |
| **เงินดาวน์** | `REPAYMENT` | `REPAY_TYPE = 1 AND STATUS_ID = 29` · `PAY_AMT + PAY_VAT` · ผูก `APP_ID` | กรอง 33 จะได้ 0 แถว | 〃 |
| ค่าติดตามทวงถาม | `REPAYMENT` | `REPAY_TYPE = 4 AND STATUS_ID = 33` → `REPAY_SUM_AMOUNT` (50 / 100 บาท) | เบี้ยปรับไม่มีแถวของตัวเอง อยู่ใน `PAY_PENALTY` ของ type 2 | 〃 · [[K2 - Fee Policy]] |
| **งวดค้าง / OD จริง** | `CUSTOMER_CARD` | นับ `RECEIPT_NUMBER IS NULL AND DUEDATE <= asof` ต่อสัญญา | **เลิกใช้ป้าย `COLLECTION_OD.CONTRACT_STATUS = 48`** (เหนียว · snapshot ช้า → รอบ 8/2026 ผิด 204 จาก 617 ราย) | [[K2 - OD6 Selection Logic]] v4 · `scripts/k2/k2_termination.py` |
| รายชื่อบอกเลิกสัญญา (OD6) | `CUSTOMER_CARD` | ค้าง ≥ 6 งวด **และครบ OD6 ในรอบเดือนนั้น** · วันที่เป็น OD6 = วันครบกำหนด + 1 วัน | รอบ 8/2026 = 547 สัญญา · 5,235,095.98 บาท | 〃 · [[K2 - Termination Letter How-To]] |
| ยอดคงค้าง / OD ภาพรวม | `COLLECTION_OD` | **ต้อง `EXTRACT_DATE = MAX(...)`** · `REMAINING_OUTSTANDING` · `NUMBER_OF_OD_INSTALLMENT` · `OD_AMOUNT` | ไม่กรองวัน = สัญญาซ้ำ ~130 เท่า · `INSTALL_OD_*` ใน `CUSTOMER_CARD` เป็น `nvarchar` ต้อง cast | [[K2 - Collection & OD]] |
| สถานะสัญญา | `CONTRACT.STATUS_ID` → `MT_STATUS` | 9 ปกติ · 40 ปิด · 43–48 OD1–6 · 53 ปิดก่อนกำหนด · 56 ขายหนี้ · 62 Write Off | `STATUS_HP` ตายแล้ว | [[K2 - Contract & Account]] |
| วันครบกำหนด | `CUSTOMER_CARD.DUEDATE` | มีแค่วันที่ **1** และ **16** | ภาระงานกระจุก 2 วัน/เดือน — อย่าตั้ง ETL ชนวันตัดยอด | [[K2 - Business Rules]] ข้อ 1 |
| ที่อยู่ส่งเอกสาร | `ADDRESS` | ใช้ชุด **A3** (A4 จัดส่งจริงกรอกแค่ 93 แถว) | master เรียก A3 ว่า "ติดต่อได้" — ระบุนิยามทุกครั้ง | [[K2 - Business Rules]] ข้อ 4 |
| ผู้กู้ไม่ซ้ำ | `PERSON` | นับ `TAX_ID` (เลขบัตร) | 412k แถว → 348k คน (สมัครซ้ำ) | cleansing 16 พ.ย. |

## ITOS — สินเชื่อ UFUND ใหม่

| อยากได้ | ตาราง | กรอง / สูตร | ระวัง | ที่มา |
|---|---|---|---|---|
| **หนี้คงค้าง / OD วันนี้** | `ITOS_COLLECTION_DETAIL` | ภาพทั้งพอร์ต ณ วันโหลด — **เช็ก `CREATE_DATE`** · `REMAINING_OUTSTANDING` · `NUMBER_OF_OD_INSTALLMENT` · `OD_AMOUNT` · `PENALTY_AMT` · `LAST_REPAY_DATE` | **ห้ามกรอง `EXTRACT_DATE` = วันล่าสุด** (เป็น cohort วันเปิดสัญญา → ได้แค่สัญญาใหม่ เบี้ยปรับ 0) · โหลดทับทุกวัน ดึงเช้าอาจเป็นของเมื่อวาน | `scripts/itos/flood_waiver.py` (ก.ย. 2026) |
| คนที่ต้องตามจริง | `ITOS_COLLECTION_DETAIL` | `CONTRACT_STATUS_DESC <> 'Write Off' AND CONTRACT_STATUS_ID <> 'CLS'` · OD1–OD6 | ภาษาไทยใน `_DESC` อาจเพี้ยนผ่าน pyodbc | [[ITOS - Query Cookbook]] · [[ITOS Flood Waiver 2026-09]] |
| ลูกหนี้ตามพื้นที่ | `COLLECTION_S_ADDRESS` + `HP_COMMON_*` | จับคู่ด้วย **รหัส**อำเภอ (ไม่ซ้ำทั้งประเทศ) ไม่ใช่ชื่อ | `ADDR_DISTRICT` = รหัสตำบล 6 หลัก · `AD01` ปัจจุบัน `AD02` ทะเบียน · ซ้ำ → `ADDR_ID` มากสุด · ไฟล์ K2 เดิมจับชื่ออำเภอไม่ดูจังหวัด (ผิด 21 แถว) | `flood_waiver.py` |
| รวม K2 + ITOS | view union | CAST + `COLLATE DATABASE_DEFAULT` ทุกคอลัมน์ · `SOURCE_SYSTEM` | ชื่อต่าง: K2 `CONTRACT_STATUS` / `PRODUDCT_ID` / `*_PRINCIPLE` ↔ ITOS `CONTRACT_STATUS_ID` / `PRODUCT_ID` / `*_PRINCIPAL` | [[Collection Union (K2 + ITOS)]] |
| ลูกค้าไม่ซ้ำ | `M_CUST_CUSTOMER` | นับ `IDENTITY_NO` | 1.11M → 921k (รวมผู้สมัคร · สมัครใหม่ได้รหัสใหม่) | cleansing 16 พ.ย. |

## D365 — ERP / คลัง

| อยากได้ | ตาราง | กรอง / สูตร | ระวัง | ที่มา |
|---|---|---|---|---|
| **ยอดขายเป็นเงิน** | `syndpdev001.tb_SalesInvoice` | `SysCompanyId = '<บริษัท>'` · `LineAmount` (ไม่รวม VAT) + `LineAmountTax` · `InvoiceDate` | join ทุกตารางต้องมี `SysCompanyId` · ItemId `ห้ามใช้` / Fixed asset ตัดออก | [[D365 F&O - Query Cookbook]] · [[D365 F&O - Sales Invoice & Product Mapping]] |
| **ต้นทุน / ความเคลื่อนไหวสต็อก** | `PROJECT_1.Transaction_FO` | `RealCost` (= POSTED + ADJUSTMENT) · `DATEPHYSICAL >= '2020-01-01'` · **ตัด `REFERENCECATEGORY = 7`** · BU = `CompanyCode` | `INVENTSERIALID` มีข้อความ `'NULL'` 116M แถว (`IS NULL` จับไม่ได้) · `'PENDING'` = serial ปลอม · com7 โอนใช้ `Transfer` · BU อื่น `shipment` + `receive` · `Sales order` RealCost = 0 14.7% | [[D365 F&O - Transaction_FO Dictionary]] "กฎ 10 ข้อ" |
| **ของออกจากคลังกลาง** | `Transaction_FO` (ปี 2026) / ITEC (ปี 2025 ของ com7) | นับทั้ง **Sales และ Transfer-Out** (สคริปต์แยกเป็นคอลัมน์ผลลัพธ์ `MovementType`) | คลังกลางไม่ได้ขายลูกค้า แต่โอนไปสาขา — ITEC สาขา 4 มี Transfer-Out 8.4M แต่ Sales 0 | `scripts/fo/wh_movement.py` · [[Warehouse Consultant Data Request]] |
| คลังที่ใช้ในรายงานคลัง | – | com7 `4` (HQ) · `77` (E-Commerce) · dou7 `79001` · bnn `72008` `72006` | join คลังต้อง `CompanyCode` + `INVENTLOCATIONID` | `scripts/fo/wh_common.py` (ยืนยัน 24 ก.ย.) |
| ความสดของข้อมูล | `Transaction_FO` | `MAX(Transorigin_Sinkdate)` ต่อบริษัท ก่อนส่งรายงาน | drph ช้า 78 วัน · gi06 / pss / nov ช้า 16–28 วัน | กฎ 10 ข้อ ข้อ 10 |
| เทียบยอด ITEC กับ D365 | – | ตั้งแต่ เม.ย. 2025 ต่างกัน ≤ 1% | 2024 D365 ต่ำกว่า ITEC ~6% · ก.พ. 2026 มียอดผิดปกติ ~27,000 ล้านทั้งสองระบบ | `SSOT_Customer_Master_v4.pptx` หน้า 13 |

## GI Core — ขายรถ EV

| อยากได้ | ตาราง | กรอง / สูตร | ระวัง | ที่มา |
|---|---|---|---|---|
| ยอดจองรถ | `booking` | นับแถว · ยกเลิก = `is_cancel IS NOT NULL` (เป็นข้อความเหตุผล) · fleet = `order_type = 'fleet'` | เวลาเป็น UTC (+7) · `status_match` ใช้กับ booking ใหม่เท่านั้น | [[GI Core Overview]] (18 พ.ย.) |
| ยอดจองต่อรุ่น | `booking` → `cars_colors` → `cars_series` | `b.id_car_color = cc.id_color` · `cc.id_serie_2 = s.id_serie` | – | 〃 |
| มัดจำ / สัญญา | `booking.deposit` · `booking_contract` | leasing: ราคา `price_car` · ดาวน์ `down_payment` · `borrow_month` | มัดจำ 0 = 9,764 booking | 〃 |
| funnel ลูกค้า | `customers` → `interesting` → `testdrive` → `booking` | `EXISTS` ต่อ `id_customer_2` | lead แท็กซี่ 72% ไม่ผูก `customers` | 〃 |
| แท็กซี่ส่งมอบแล้ว | `taxi` | `status = 'delivery'` | ไม่ตรงสถานะในฐาน EV7 (ยกเลิกหลังส่งมอบไม่อัปเดตกลับ) | 〃 |

## EV7 Taxi — สัญญา · งวด · GPS

| อยากได้ | ตาราง | กรอง / สูตร | ระวัง | ที่มา |
|---|---|---|---|---|
| งวดค้างชำระ | `EV7_CUSTOMER_CARD` | `STATUS_ID = 4` (รอชำระ) `AND DUE_DATE < วันนี้` · `SUM(TOTAL_AMT)` | งวด**รายวัน** · 5 ชำระ · 6 Waive · 7 Free Day · 16 Discount | `MAS_STATUS` · [[EV7 Taxi DB - Query Guide]] |
| เงินเข้า | `EV7_BANK_IMPORT` · `EV7_SCB_INTRADAY_PAYMENT` · `EV7_KBANK_*` | `BANK_AMOUNT` · `BANK_DATETIME` · `STATUS_ID` 9 Complete · 10 ไม่เจอสัญญา | ตัดชำระจริงดู `EV7_HISTORY_PAID` · เงินรอตรวจ `EV7_SUSPENSE` | 〃 |
| ตัด / คืนการชาร์จ | `EV7_SMARTTAXI_HISTORY_STATUS_CHARGE` | `SMARTTAXI_TYPE` `CUT_CHARGE` / `RESTORE_CHARGE` · `CREATED_AT` | เริ่มจริง 11 พ.ย. 2026 | [[EV7 Taxi DB Overview]] |
| **รถจริงกี่คัน** | GPS | นับ **VIN** | `car_id` ใช้ซ้ำข้ามศูนย์ (รถจริง 4,162 ไม่ใช่ 2,615) · ทะเบียนซ้ำ 4 ป้าย | `scripts/taxi/build_dashboard.py` |
| มีผู้โดยสาร / วิ่ง / จอด | GPS `SMARTTAXI_CM_METER` · `_CM_ENGINE` | meter `F` = มีผู้โดยสาร · `E` = ว่าง · engine `0` ทำงาน · `1` ดับ/จอด `[อนุมาน จากความเร็ว]` · signal `A` ใช้ได้ · `V` ไม่มีสัญญาณ | API poll ทุก ~4:40 นาที คืนจุดล่าสุดทุกคัน → **dedupe ด้วย (vin, gps_time)** · ~650k แถว/วัน | `build_dashboard.py` · `ev7_sync.py` |
| รถออกนอกเขต | GPS + ขอบเขต กทม. + ปริมณฑล | นอกเขตติดต่อกัน **> 120 ชม. (5 วัน)** → แจ้งเตือน | – | `scripts/taxi/outzone.py` · [[EV7 Taxi - Out-of-Zone Alert]] |
| คำถามที่ตอบได้ / ยังไม่ได้ | – | – | – | [[EV7 Taxi - Business Questions]] |

---

## ใช้กับคำถามใหม่ยังไง

1. หาคำถามในตารางข้างบน → ใช้ตาราง + กรองตามนั้น
2. ไม่มี → เปิด `<ระบบ> - Query Guide` ดูตารางหลัก · เส้น join · กับดัก
3. ต้องรู้ค่าของคอลัมน์ → `<ระบบ> - Schema Reference` (ค่าที่พบ / ช่วง) · รหัส → `<ระบบ> - Lookups`
4. หาโค้ดเก่าที่ทำเรื่องคล้ายกัน: `scripts/<ระบบ>/` (docstring บนสุดของทุกไฟล์บอกว่าทำอะไร · มีหัวข้อ "กับดัก")
5. ได้กฎใหม่ที่ตรวจแล้ว → เพิ่มแถวในโน้ตนี้ พร้อมที่มาและวันที่

[[DB Catalog]] · [[ITEC-Rep - Query Guide]] · [[K2 - Query Guide]] · [[ITOS - Query Guide]] · [[D365 syndpdev001 - Query Guide]] · [[GI Core - Query Guide]] · [[EV7 Taxi DB - Query Guide]]
