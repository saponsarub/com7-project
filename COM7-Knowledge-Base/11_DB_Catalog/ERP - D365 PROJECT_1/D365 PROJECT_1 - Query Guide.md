# D365 PROJECT_1 - Query Guide

ฐานเรียบเรียงแล้วของทีม MIS-ERP — ความเคลื่อนไหวสต็อก D365 ทุก BU (`Transaction_FO`) + ตารางเทียบ ITEC
คอลัมน์เต็ม → [[D365 PROJECT_1 - Schema Reference]] · หมวด FO → [[D365 PROJECT_1 - Lookups]] · พจนานุกรม → **[[D365 F&O - Transaction_FO Dictionary]]** · ต้นทาง → [[D365 syndpdev001 - Query Guide]]

| | |
|---|---|
| Dialect | SQL Server · `WITH (NOLOCK)` · ชื่อคอลัมน์มีขีด/จุด → `[FO-ITEMNO]` `[ITEC-ITEMNO]` `[Ref.DocNum]` |
| ต่อ | profile `fo` (database `PROJECT_1`) · env `FO_USER` / `FO_PWD` |
| ไม่มี PK / FK | |

---

## ตารางหลัก

| ตาราง | 1 แถว = | แถว | หมายเหตุ |
|---|---|--:|---|
| `Transaction_FO` | ความเคลื่อนไหวสต็อก 1 รายการ | 285M | `CompanyCode` · `[FO-ITEMNO]` · `[ITEC-ITEMNO]` · `INVENTSERIALID` · `INVENTLOCATIONID` · `DATEPHYSICAL` · `DATEFINANCIAL` · `Transaction_Type` · `QTY` · **`RealCost`** |
| `Transaction_ITEC` · `…_tracking` | ฝั่ง ITEC เทียบ | 349M | |
| `ITEC_SALES_TRANS_BY_SERIAL` | ขาย ITEC ราย serial | 81M | |
| `BI_Itec_vs_FO_<ปี>_SalesInvoice` | เทียบยอดขาย ITEC กับ FO รายปี | 11–21M/ปี | |
| `ITEC_INVENT_ONHAND` · `ITEC_Onhand_as_of_<วันที่>` | สต็อกคงเหลือ (snapshot) | ~1.8M | หลายสำเนาตามวัน |
| `transfer_ref_itec` | อ้างอิงการโอน | 12M | |
| `FO_GROUPCATEGORY_MASTER(_v2)` | หมวดสินค้า FO | เล็ก | ดู Lookups |
| `_tmp_*` · `ITEC_Onhand_as_of_*` | ตารางชั่วคราว / snapshot | – | ไม่ใช่ต้นทางหลัก |

## กับดัก

1. **BU ดูจาก `CompanyCode` เท่านั้น** — อย่าแกะจากรหัสสินค้า · ค่าเป็นตัวพิมพ์เล็ก
2. **ต้นทุนใช้ `RealCost`** — อย่าใช้ `COSTAMOUNTPOSTED` เดี่ยว ๆ · `Sales order` มี `RealCost = 0` 15.4M แถว (14.7%) ยังไม่รู้สาเหตุ
3. **`[ITEC-ITEMNO]` ไม่ใช่บาร์โค้ด EAN อย่างเดียว** — ยาว 1–35 ตัว · ห้ามสมมติความยาว · ห้าม `CAST` เป็นตัวเลข · ห้ามเปิดด้วย Excel
4. ไม่มีราคาขาย — ยอดขายเป็นเงินใช้ `syndpdev001.dbo.tb_SalesInvoice` → [[D365 syndpdev001 - Query Guide]]
5. แถวมากกว่าต้นทางฝั่ง FO ~70.9M แถว — ยังอธิบายไม่ได้
6. ขาโอนของ com7 ต้นทุนสองฝั่งไม่เท่ากัน (ตีราคาใหม่ตอนโอน `[อนุมาน]`) — อย่าสมมติว่าหักล้างกันพอดี
7. `DATEPHYSICAL` เริ่มจริงปี 2020 (ก่อนหน้ามีแค่ 4 แถวคีย์ย้อนหลัง) · มีวันอนาคตบางแถว — ระวัง `MAX()`
8. ห้าม `GROUP BY CategoryName` เดี่ยว ๆ — ต้องคู่ `GroupCategoryName`

```sql
SELECT CompanyCode, YEAR(DATEPHYSICAL) y, Transaction_Type, SUM(QTY) qty, SUM(RealCost) cost
FROM dbo.Transaction_FO WITH (NOLOCK)
WHERE DATEPHYSICAL >= '2026-01-01' AND DATEPHYSICAL < '2026-11-01' AND CompanyCode = 'com7'
GROUP BY CompanyCode, YEAR(DATEPHYSICAL), Transaction_Type;
```

[[DB Catalog]] · [[D365 F&O - Transaction_FO Dictionary]] · [[D365 F&O - Query Cookbook]]
