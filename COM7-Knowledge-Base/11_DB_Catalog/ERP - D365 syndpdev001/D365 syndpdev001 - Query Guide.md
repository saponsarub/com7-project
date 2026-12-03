# D365 syndpdev001 - Query Guide

D365 F&O ต้นทาง (สำเนาจาก Synapse) — ทุก BU ทุกบริษัทในตารางเดียวกัน แยกด้วย `SysCompanyId`
คอลัมน์เต็ม → [[D365 syndpdev001 - Schema Reference]] · สูตรงาน → **[[D365 F&O - Query Cookbook]]** · [[D365 F&O - Sales Invoice & Product Mapping]] · ภาพรวม → [[D365 F&O Overview]] · ฉบับเรียบเรียง → [[D365 PROJECT_1 - Query Guide]]

| | |
|---|---|
| Dialect | SQL Server · `WITH (NOLOCK)` · `LineNo` ชนคำสงวน → `[LineNo]` · คอลัมน์มีช่องว่าง (`[Search Name]`) |
| ต่อ | profile `fo_raw` (database `syndpdev001`) · env `FO_USER` / `FO_PWD` |
| คอลัมน์ระบบทุกตาราง | `SysCompanyId` (บริษัท · ตัวเล็ก) · `SysSourceRef` (`FO` …) · `SysCreatedDateTime` · `RecId` · **ไม่มี PK ประกาศ** |

---

## ตารางหลัก

| ตาราง | 1 แถว = | คีย์ใช้งาน | แถว |
|---|---|---|--:|
| `tb_SalesInvoice` | บรรทัดใบแจ้งหนี้ขาย | `SysCompanyId, InvoiceId, [LineNo]` · `ItemId` | 110M |
| `tm_Item` | สินค้าต่อบริษัท | `SysCompanyId, ItemId` · `ReferenceId` → ITEC | – |
| `tm_Customer` | ลูกค้าต่อบริษัท | `SysCompanyId, CustomerAccount` | ⚠️ ชื่อ/TaxId ถูก mask |
| `tm_Warehouse` | คลัง | `SysCompanyId, WarehouseId` · `SiteId` | 3.9k |
| `tb_InventTrans` · `tb_InventTransOrigin` | ความเคลื่อนไหวสต็อก | `RecId` | 211M · 175M |
| `tb_SalesPayment` · `tb_CustTrans` | รับชำระ · บัญชีลูกหนี้ | – | 5.6M · 69M |
| `tm_ItemSerial` | serial | – | 34M |
| `vtb_VoucherTransaction*` | voucher บัญชี (3 สำเนา) | – | ~650M ต่อสำเนา — ใช้ฉบับ `_monthly_partitioned` |
| `purchtable` · `vendtable` · `dirpartytable` | ใบสั่งซื้อ · ผู้ขาย · ชื่อ | – | ชื่อผู้ขายใช้ `dirpartytable.name` (ครบ 100%) |

## เส้น join

```
tb_SalesInvoice ─┬─ tm_Item      ON SysCompanyId + ItemId          ── ReferenceId ═ ITEC Product.Product
                 ├─ tm_Customer  ON SysCompanyId + CustomerAccount  (ชื่อ mask — ชื่อจริงอยู่ในบรรทัดใบแจ้งหนี้)
                 └─ tm_Warehouse ON SysCompanyId + WarehouseId
```
**ทุกเส้นต้องมี `SysCompanyId = SysCompanyId`** — ไม่งั้นข้อมูลข้ามบริษัทปนกัน

## บริษัท (`SysCompanyId`)

`com7` (ค้าปลีกหลัก) · `bnn` = **Adept** · `dou7` = **Double7** (B2B) · `gi`, `gi01`–`gi12` (GI) · `drph` `lor` `pss` `nov` … → ตารางเต็มใน [[D365 F&O Overview]] · SSOT ใช้ `SysCompanyId IN ('dou7','bnn')`

## กับดัก

1. **ยอดขายเป็นเงิน** = `tb_SalesInvoice.LineAmount` (ไม่รวม VAT) + `LineAmountTax` · `Quantity` · ใช้ `InvoiceDate`
2. **`tm_Customer` ชื่อถูก mask** แต่ `tb_SalesInvoice.CustomerName` / `DeliveryName` เป็นชื่อจริง — ข้อมูลลูกค้า ดึงเท่าที่จำเป็น
3. `SysCompanyId` ตัวเล็ก · ฝั่ง BCLS ใน `tb_InventTrans` ใช้ตัวใหญ่ (`DOU7` `LOR`) → `UPPER()` ทั้งสองฝั่ง
4. `tb_PurchOrder` **ไม่มี com7** — ใบสั่งซื้อ/ผู้ขายใช้ `purchtable` · `gi07` บางแถว `PurchId` เก็บชื่อบริษัท
5. ItemId ชื่อ `ห้ามใช้` / "Fixed asset" มีใน bnn และ dou7 — กรองออก
6. `(ItemId, SysCompanyId)` ใน item master ยังซ้ำ 6 คีย์ → ใช้ `ROW_NUMBER()` ไม่ใช่ `DISTINCT`
7. บางบริษัทข้อมูลมาช้า (gi06 16 วัน · pss 19 · nov 28) — เช็กวันล่าสุดก่อนสรุป
8. `vtb_VoucherTransaction` มี 3 สำเนา (ปกติ · monthly_partitioned · as_of_20261028) — อย่ารวมซ้ำ

```sql
-- ยอดขายรายเดือน Double7 + Adept ต่อกลุ่มสินค้า
SELECT si.SysCompanyId, FORMAT(si.InvoiceDate, 'yyyy-MM') ym, i.ItemGroupId,
       SUM(si.LineAmount) amount_ex_vat, SUM(si.Quantity) qty
FROM dbo.tb_SalesInvoice si WITH (NOLOCK)
JOIN dbo.tm_Item i WITH (NOLOCK) ON i.SysCompanyId = si.SysCompanyId AND i.ItemId = si.ItemId
WHERE si.SysCompanyId IN ('dou7', 'bnn') AND si.InvoiceDate >= '2026-01-01'
GROUP BY si.SysCompanyId, FORMAT(si.InvoiceDate, 'yyyy-MM'), i.ItemGroupId;
```

[[DB Catalog]] · [[D365 F&O - Query Cookbook]] · [[D365 PROJECT_1 - Query Guide]]
