# ITEC-Rep - Query Guide

ระบบค้าปลีก BaNANA · Studio7 (POS) — replica ตารางดิบ `SSSynced50` · เกือบ real-time · บิลตั้งแต่ 2007
คอลัมน์เต็ม → [[ITEC-Rep - Schema Reference]] · รหัส → [[ITEC-Rep - Lookups]] · ภาพรวม → [[ITEC-Rep Overview]] · เทียบ view สรุป → [[ITEC-MIS - Query Guide]]

| | |
|---|---|
| Dialect | SQL Server 2017 · `WITH (NOLOCK)` ทุกตาราง · schema `dbo` |
| ต่อ | profile `itec` · env `ITEC_USER` / `ITEC_PWD` |
| FK | **ไม่มีประกาศเลย** — join ตามธรรมเนียมด้านล่าง |
| คอลัมน์ระบบทุกตาราง | `CrOff` `CrTime` (สร้าง) · `UOff` `UTime` (แก้ล่าสุด → ใช้เป็น watermark) · `RepTime` (เวลา replicate) · `Counter` |

---

## ตารางหลักและ grain

| ตาราง | 1 แถว = | คีย์ | แถว |
|---|---|---|--:|
| `Sell` | หัวบิลขาย | `ID, Branch` (**ID นับแยกต่อสาขา**) | 53.5M |
| `SellItem` | บรรทัดสินค้าในบิล (ต่อชิ้น/serial) | 14 คอลัมน์ เริ่มด้วย `ID, Branch, Product, Serial` | 143M |
| `CNCus` · `CNCusItem` | ใบลดหนี้ (คืนสินค้า) หัว · บรรทัด | `ID, Branch` · บรรทัดมี `SellID, SellBranch` ชี้บิลเดิม | – |
| `Cus2Sell` | ลูกค้า ↔ บิล | `CusCode, SellID, SellBranch` (+ `InvNo`) | 42M |
| `Customer2` | ลูกค้า | `CusCode` | 24.9M |
| `Cus2Address` | ที่อยู่ลูกค้า | – | 6.9M |
| `FullTaxInv` · `…Item` | ใบกำกับภาษีเต็มรูป | `InvNo` · มี `SellID, SellBranch` | 28M |
| `Product` | สินค้า | `Product` | 221k |
| `Category` → `GroupCat` | หมวด → กลุ่มหมวด | `Category.ID` · `GroupCatID` | 167 |
| `Branch` → `Zone` | สาขา (BU · Channel · Region · Province · lat/long · เปิด/ปิด) | `Branch.ID` · `ZoneID` | 3,394 |
| `Cost` | ต้นทุนรายชิ้น | `ID, Branch, TType, TID, Product, Serial` | 66M |
| `Receipt` · `CreditCardRev` | รับเงิน · รับบัตรเครดิต | – | 59M · 38M |
| `Officer` | พนักงาน | `ID` (ชี้จาก `Sell.OfficerID`) | – |

---

## เส้น join

```
Customer2 (CusCode) ── Cus2Sell (CusCode, SellID, SellBranch) ── Sell (ID, Branch) ── SellItem (ID, Branch) ── Product ── Category ── GroupCat
                                                                   │                       └─ Cost (ID, Branch, Product, Serial)
                                                                   ├─ Branch (Sell.Branch = Branch.ID) ── Zone
                                                                   ├─ FullTaxInv (SellID, SellBranch)
                                                                   └─ CNCusItem (SellID, SellBranch, Product, Serial) ── CNCus (ID, Branch)
```

| จาก | ไป | เงื่อนไข |
|---|---|---|
| `SellItem` | `Sell` | `si.ID = s.ID AND si.Branch = s.Branch` — **ต้องทั้งคู่เสมอ** |
| `Cus2Sell` | `Sell` | `cs.SellID = s.ID AND cs.SellBranch = s.Branch` |
| `Customer2` | `Cus2Sell` | `CusCode` |
| `SellItem` | `Product` | `si.Product = p.Product` |
| `Product` | `Category` | `p.CategoryID = c.ID` |
| `Sell` | `Branch` | `s.Branch = b.ID` |
| `CNCusItem` | `SellItem` | `cn.SellID = si.ID AND cn.SellBranch = si.Branch AND cn.Product = si.Product AND cn.Serial = si.Serial` |
| `Customer2` | CRM `members` | `Customer2.CRMID = members.member_id` (หรือ `CusCode = members.itec_cuscode`) |

---

## ตัวกรองมาตรฐาน

- **บิลที่ใช้ได้**: `Sell.Status = 0` (≈ 98%) — SSOT และ view ของ MIS ใช้เฉพาะ 0 · `Status = 1` ห้ามรวม (ใน ITEC-MIS ยอด Status 1 สูงผิดปกติหลายล้านล้านบาท · ความหมายแน่ชัดยังไม่ได้ยืนยัน `[อนุมาน: ยกเลิก]`)
- **ช่วงเวลา**: `Sell.DocDate` (วันที่ขาย) · SSOT ใช้ `DocDate >= '2023-01-01'`
- **บรรทัด**: `SellItem.Status = 0`
- ยอดสุทธิ = ขาย − คืน: บิล `Sell` ลบด้วยใบลดหนี้ `CNCus` / `CNCusItem` ช่วงเดียวกัน

**เงินในบรรทัด** (จาก profile + view `vw_ITEC SELL ITEM SUMMARY`):
- `Number` = จำนวน (99% = 1)
- `PAV` = `Price` = ราคาต่อหน่วย**รวม VAT** · `PBV` = **ก่อน VAT**
- ยอดบรรทัด ≈ `PAV × Number` `[อนุมาน — ตรวจกับยอดหัวบิล TotalPrice ก่อนใช้]`

หัวบิล: `TotalPrice` · `SumPrice` · `VATValue` · `DiscountValue`

---

## กับดัก

1. **ID ซ้ำข้ามสาขา** — join ด้วย `ID` อย่างเดียวจะได้ผลผิดเงียบ ต้องคู่ `Branch` ทุกครั้ง
2. **`Sell.CusCode` ไม่ใช่ลูกค้าจริง** (ส่วนใหญ่เป็นรหัสเดินเข้า/ทั่วไป · ในตัวอย่างมีแค่ 113 ค่า) — ลูกค้าจริงอยู่ที่ `Cus2Sell`
3. **`Customer2` ถูก mask อีกครั้งตั้งแต่ 2026-11-16** — `Tel` = `0xxxxxx` · `Email`/`TaxNo` = `xxxx` · `CitizenNo` ว่าง · ตัวเลขคุณภาพข้อมูลที่ unmask อยู่ใน [[ITEC-Rep Overview]] (13 พ.ย.)
4. **`CusCode` ไม่ใช่คีย์คน** — มักเป็นเบอร์โทร · รหัสที่มี suffix (`.` `a` `_1`) ไม่ตรงกับเบอร์ · ใช้เป็น source id เท่านั้น
5. **เลขบัตร** = `CitizenNo` ถ้าผ่าน checksum ไม่งั้น `TaxNo` (เท่ากัน 100% เมื่อมีทั้งคู่) · `TaxNo` ขึ้นต้น `0` = นิติบุคคล
6. `SellItem` ใหญ่ 143M — กรองผ่าน `Sell` ด้วย `EXISTS` + ช่วง `DocDate` · แบ่งหน้า `TOP n` ตาม `(ID, Branch)` ไม่ใช่ `OFFSET`
7. `Sell.Chanel` (สะกดผิด) ว่างเกือบทั้งหมด — ช่องทางขายดูจาก `Branch.Channel` / `Branch.BU`
8. `PMTPToPP` 5.9B แถว · `SetCheckStockProduct` 321M — อย่าแตะถ้าไม่จำเป็น
9. `CreditCardRev` · `Receipt` อาจมีข้อมูลบัตร → PCI — ดึงเฉพาะยอด

---

## ตัวอย่าง

```sql
-- ยอดขายรายวันต่อ BU (บิลปกติ · ยังไม่หักคืน)
SELECT CAST(s.DocDate AS date) d, b.BU, COUNT(*) bills, SUM(s.TotalPrice) amount
FROM dbo.Sell s WITH (NOLOCK)
JOIN dbo.Branch b WITH (NOLOCK) ON b.ID = s.Branch
WHERE s.Status = 0 AND s.DocDate >= '2026-11-01' AND s.DocDate < '2026-11-18'
GROUP BY CAST(s.DocDate AS date), b.BU;

-- สินค้าที่ขาย + หมวด (บรรทัด) ช่วง 7 วัน
SELECT si.ID, si.Branch, si.Product, p.Name, c.Name category, si.Number, si.PAV
FROM dbo.Sell s WITH (NOLOCK)
JOIN dbo.SellItem si WITH (NOLOCK) ON si.ID = s.ID AND si.Branch = s.Branch AND si.Status = 0
JOIN dbo.Product p WITH (NOLOCK) ON p.Product = si.Product
LEFT JOIN dbo.Category c WITH (NOLOCK) ON c.ID = p.CategoryID
WHERE s.Status = 0 AND s.DocDate >= DATEADD(day, -7, CAST(GETDATE() AS date));

-- บิลของลูกค้า (ผ่าน Cus2Sell) · ลูกค้าที่เป็นสมาชิก CRM
SELECT c.CusCode, c.CRMID, s.ID, s.Branch, s.DocDate, s.TotalPrice
FROM dbo.Customer2 c WITH (NOLOCK)
JOIN dbo.Cus2Sell cs WITH (NOLOCK) ON cs.CusCode = c.CusCode
JOIN dbo.Sell s WITH (NOLOCK) ON s.ID = cs.SellID AND s.Branch = cs.SellBranch AND s.Status = 0
WHERE c.CRMID IS NOT NULL AND s.DocDate >= '2026-01-01';
```

[[DB Catalog]] · [[ITEC-Rep Overview]] · [[ITEC-MIS - Query Guide]] · [[CRM - Query Guide]] · [[ITEC Issues]]
