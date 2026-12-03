# ITEC-MIS - Query Guide

view สรุปของทีม MIS บนเครื่อง 250 (`_db1_…`) — star schema `rpt.*` + ชั้นทำความสะอาด `ci.*` · สร้างจาก ITEC และ D365
คอลัมน์เต็ม → [[ITEC-MIS - Schema Reference]] · สูตรงาน 11 แบบ → **[[ITEC-MIS - Query Cookbook]]** · พจนานุกรม → [[ITEC-MIS - Data Dictionary]] · ตารางดิบ → [[ITEC-Rep - Query Guide]]

| | |
|---|---|
| Dialect | SQL Server 2025 · ชื่อคอลัมน์มีช่องว่าง / `%` / `/` → ครอบ `[ ]` (`[GP %]` `[Model/Series]` `[TRANS DATE]`) |
| ต่อ | profile `itec_mis` · env `MIS_USER` / `MIS_PWD` (สิทธิ์อ่าน view อย่างเดียว) |
| นิยาม view | อ่านได้เฉพาะ `ci.*` → `11_DB_Catalog/Retail - ITEC-MIS/_data/views.sql` · `rpt.*` อ่านนิยามไม่ได้ |

---

## view หลัก

| view | 1 แถว = | คีย์ / คอลัมน์สำคัญ |
|---|---|---|
| `rpt.fact_sales_itec` | บรรทัดขายต่อ serial | `SalesId, SalesBranch, ItemId, SerialNo` · `SalesQty` `SalesAmount` `CostAmount` `GPAmount` `[GP %]` `Status` `SalesCrDatetime` `SalesOfficerId` |
| `rpt.dim_sales_header_itec` | หัวบิล | `SalesID, SalesBranch` · `DocRef` `TAX_Invoice` `Invoice_Name` `Sales_Officer` |
| `rpt.dim_mem_itec` | บิล ↔ สมาชิก | `salesid, salesbranch` · `memcode` (ช่องกรอกอิสระ) · `crmid` · `Name` |
| `rpt.dim_item_itec` | สินค้า | `ItemId` · `ItemName` `CategoryName` `SubCategoryName` `[Model/Series]` `Brand` |
| `rpt.dim_branch_itec` | สาขา | `Branch` · `BranchName` `BranchType` `Province` `Region` lat/long `OpenedDate` `ClosedDate` `Status` |
| `rpt.dim_officer_itec` | พนักงาน | – |
| `rpt.fact_trans_fo` | ความเคลื่อนไหวสต็อก D365 | = `PROJECT_1.dbo.Transaction_FO` → [[D365 PROJECT_1 - Query Guide]] |
| `rpt.onhandendmonth_itec` | สต็อกสิ้นเดือน | `OnHandAsOf, Branch, Product, Serial` · `Qty` |
| `rpt.fact_bank_itec` · `rpt.raw_bank_trans` | รายการบัตร | ⚠️ `raw_bank_trans.[CC NO_]` = **เลขบัตรเครดิต (PCI)** |
| `rpt.booking_list` (ตาราง) | การจอง | `booking_id, booking_branch` · `FinishSalesId, FinishSalesBranch` ชี้บิลที่ขายจริง |
| `ci.clean_branch` | สาขาทำความสะอาด | `Branch_ID` · `SHOP_BRAND` `SALE_CHANNEL` `SHOP_TYPE` `CLEAN_PROVINCE` `BRANCH_STATUS` |
| `ci.clean_item_category_itec` | สินค้า + ธงหมวด `IS_*` | ⚠️ **ช้ามาก** (TOP 20,000 ใช้ 113 วินาที) |
| `ci.monthly_item_sale_itec` · `…_inventory_itec` | สรุปรายเดือน | GROUP BY ภายใน — ใส่ช่วงเดือนเสมอ |
| `ci.creditcard_trn_*` | reconcile บัตร | ⚠️ `BANK_CC_NO` `BANK_CREDIT_CARD_NO*` = เลขบัตร (PCI) |

---

## เส้น join

```
fact_sales_itec (SalesId, SalesBranch, ItemId)
   ├─ dim_item_itec        ItemId
   ├─ dim_branch_itec      SalesBranch = Branch      (+ ci.clean_branch Branch_ID สำหรับ SHOP_BRAND)
   ├─ dim_sales_header     SalesId+SalesBranch = SalesID+SalesBranch   (เจอ 77.3%)
   └─ dim_mem_itec         SalesId+SalesBranch = salesid+salesbranch   (เจอ 89.2% · ต้อง DISTINCT ก่อน)
```

## กฎ 4 ข้อ (จาก Cookbook)

1. **`WHERE Status = 0`** ใน `fact_sales_itec` เสมอ — Status 1 มีบรรทัดเดียว 8.4 แสนล้านบาท
2. **`SELECT DISTINCT` ก่อน join `dim_mem_itec`** — grain ไม่นิ่ง 1 บิลมีหลายแถว → ยอดถูกคูณ
3. **ตัด `SHOP_BRAND = 'Audit'`** (สาขา `(73) FBI RETAIL- Cost` ยอด 1.9 หมื่นล้านจาก 10k บิล — รายการบัญชี ไม่ใช่การขาย)
4. ครอบชื่อคอลัมน์แปลกด้วย `[ ]`

## กับดักเพิ่ม

- `memcode` ใน `dim_mem_itec` พนักงานกรอกอิสระ (เบอร์ / รหัสสมาชิก / อื่นๆ) — ไม่ใช่คีย์ลูกค้า · ใช้ `crmid`
- `dim_branch` บางสาขาจังหวัดผิด (เช่น Studio 7 Mega Bangna = Trat) → [[Data Standardization & Quality]]
- `BRANCH_STATUS` Active แค่ 50 สาขา — ความหมายยังไม่ชัด อย่าใช้กรองสาขาที่เปิดอยู่
- view สรุป (`ci.monthly_*`, `ci.clean_item_category_itec`) คำนวณทั้งก้อนทุกครั้ง — กรองให้แคบที่สุด หรือใช้ตารางดิบ

```sql
-- ยอดขายรายเดือนต่อแบรนด์ร้าน (ไม่รวม Audit)
SELECT FORMAT(f.SalesCrDatetime, 'yyyy-MM') ym, cb.SHOP_BRAND, SUM(f.SalesAmount) amt, SUM(f.GPAmount) gp
FROM rpt.fact_sales_itec f
JOIN ci.clean_branch cb ON cb.Branch_ID = f.SalesBranch
WHERE f.Status = 0 AND f.SalesCrDatetime >= '2026-01-01' AND cb.SHOP_BRAND <> 'Audit'
GROUP BY FORMAT(f.SalesCrDatetime, 'yyyy-MM'), cb.SHOP_BRAND;
```

[[DB Catalog]] · [[ITEC-MIS - Query Cookbook]] · [[ITEC-Rep - Query Guide]]
