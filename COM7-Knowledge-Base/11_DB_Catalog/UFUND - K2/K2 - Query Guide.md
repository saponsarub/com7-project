# K2 - Query Guide

สินเชื่อเช่าซื้อ UFUND ระบบเดิม (ปิดสิ้นปี 2026) — `HPCOM7` · ใบสมัคร → สัญญา → ตารางผ่อน → ชำระ → ติดตามหนี้
คอลัมน์เต็ม → [[K2 - Schema Reference]] · รหัส (MT_*) → [[K2 - Lookups]] · ลึก → **[[K2 Overview]]** · [[K2 - Query Cookbook]] · [[K2 - Contract & Account]] · [[K2 - Customer & Address]] · [[K2 - Collection & OD]] · [[K2 - Payment & Invoice]] · [[K2 - Business Rules]]

| | |
|---|---|
| Dialect | SQL Server · `WITH (NOLOCK)` · schema `dbo` · 545 ตาราง + 166 view |
| ต่อ | profile `k2` · env `K2_USER` / `K2_PWD` · เครื่องเดียวกันใช้เป็นทางเข้า ITOS (linked server) |
| FK | มีน้อยมาก (16 · ส่วนใหญ่ตาราง MEMBER/MT) — join ตามด้านล่าง |

---

## ตารางหลัก

| ตาราง | 1 แถว = | คีย์ | หมายเหตุ |
|---|---|---|---|
| `APPLICATION` | ใบสมัคร | `APP_ID` | `STATUS_ID` · `SCORING` · `PARTNER_ID` `P_BRANCH_ID` (ร้านที่ขาย) · `PROJECT_TYPE` |
| `PERSON` | ผู้กู้ / ผู้ค้ำ ต่อใบสมัคร | `PERSON_ID` (`APP_ID`) | ⚠️ ตาราง ~1.3 TB (คอลัมน์ไฟล์) **ห้าม `SELECT *`** · `FLAG_GUARANTOR = 1` = ผู้ค้ำ |
| `ADDRESS` | ที่อยู่ 3 ชุด (A1/A2/A3) | `ADDRESS_ID` (`PERSON_ID`) | |
| `CONTRACT` | สัญญา | `CONTRACT_ID` · `CONTRACT_NUMBER` | `APP_ID` `PERSON_ID` `PRODUDCT_ID` (สะกดผิด) · `STATUS_ID` |
| `PRODUCT` | สินค้า + เงื่อนไขผ่อน | `PRODUCT_ID` (`APP_ID`) | ราคา `PROD_SUM_PRICE` · ดาวน์ `DOWN_SUM_AMT` · ยอดจัด `HP_AMT` · งวด `INSTALL_NUM` · ค่างวด `INSTALL_SUM` |
| `CUSTOMER_CARD` | งวดผ่อนตามสัญญา | `ID` (`CONTRACT_ID` + `INSTALL_NUM`) | `DUEDATE` · ค้าง `SUM_OD_AMT` · ค่าปรับ `PENALTY_AMT` |
| `REPAYMENT` | การชำระ | `REPAY_ID` | `CONTRACT_ID` `CUSTOMER_CARD_ID` `INVOICE_ID` · `PAY_SUM_AMT` · `PAY_DATE` |
| `INVOICE` · `TAX_INVOICE` | ใบแจ้งหนี้ · ใบกำกับ | – | |
| `COLLECTION_OD` | **snapshot รายวัน** ของสัญญาที่ค้าง | `EXTRACT_DATE, CONTRACT_ID` | ยอดคงเหลือ · งวดค้าง · `CONTRACT_STATUS` |
| `ACCOUNT` · `TRANSACTION_REPAY` · `ACCOUNT_RECEIVABLE` | บัญชี / ลูกหนี้ | – | 27M · 10M · 6M |
| `SETUP_PARTNER` · `SETUP_PARTNER_BRANCH` | ร้านคู่ค้า / สาขา | – | |
| `CreditScrolling_Logs_Contract` | log | – | 264M — อย่าแตะ |

## เส้น join

```
APPLICATION (APP_ID) ─┬─ PERSON (APP_ID / PERSON_ID) ── ADDRESS (PERSON_ID)
                      ├─ PRODUCT (APP_ID)
                      └─ CONTRACT (APP_ID, PERSON_ID, PRODUDCT_ID → PRODUCT.PRODUCT_ID)
                              ├─ CUSTOMER_CARD (CONTRACT_ID) ── REPAYMENT (CUSTOMER_CARD_ID)
                              ├─ REPAYMENT (CONTRACT_ID)
                              ├─ COLLECTION_OD (CONTRACT_ID + EXTRACT_DATE)
                              └─ MT_STATUS (STATUS_ID = HP_STA_ID)
```

## กับดัก

1. **เลขบัตร = `PERSON.TAX_ID`** (13 หลัก 100%) — `CARD_CODE` เป็นรหัสประเภทบัตร (= 1) · `CITIZEN_CODE` ว่าง
2. **`COLLECTION_OD` ต้องใส่ `EXTRACT_DATE`** ไม่งั้นสัญญาเดียวซ้ำ ~130 ครั้ง · ล่าสุด: `WHERE EXTRACT_DATE = (SELECT MAX(EXTRACT_DATE) FROM dbo.COLLECTION_OD)` · join ใช้ทั้ง `EXTRACT_DATE` และ `CONTRACT_ID`
3. **`CONTRACT.STATUS_HP` ตายแล้ว** (NULL เกือบทั้งหมด) — ใช้ `STATUS_ID` → `MT_STATUS`: `9` ลูกหนี้ปกติ · `40` ปิดสัญญา · `43`–`46` Overdue 1–4 · `53` ปิดบัญชีก่อนกำหนด · `56` ขายหนี้ · `62` Write Off
4. **`CONTRACT.PROJECT_TYPE` ว่าง ~75%** (UFUND · UFICON · PARTNER · SolarCell) — แบ่งกลุ่มใช้ `COLLECTION_OD.PRODUCT_TYPE` แทน
5. ผู้กู้คนเดิมสมัครหลายครั้ง = หลาย `PERSON_ID` → นับคนไม่ซ้ำด้วยเลขบัตร (348k คนจาก 412k แถว)
6. K2 อาจรับงานใบแจ้งหนี้ของธุรกิจ EV ด้วย — ยังไม่ได้ยืนยันว่าแยกด้วยคอลัมน์ไหน → [[EV System Landscape]]
7. ตาราง `*_BACKUP` / `Temp_*` / `Report_*` / `TTP_*` เป็นงานชั่วคราว/รายงาน — อย่าใช้เป็นต้นทางหลัก

```sql
-- สัญญาที่ยังค้าง ณ วันล่าสุด + ผู้กู้
WITH od AS (SELECT * FROM dbo.COLLECTION_OD WITH (NOLOCK) WHERE EXTRACT_DATE = (SELECT MAX(EXTRACT_DATE) FROM dbo.COLLECTION_OD WITH (NOLOCK)))
SELECT c.CONTRACT_NUMBER, s.STA_NAME, od.NUMBER_OF_OD_INSTALLMENT, od.REMAINING_OUTSTANDING, p.TAX_ID
FROM od
JOIN dbo.CONTRACT c WITH (NOLOCK) ON c.CONTRACT_ID = od.CONTRACT_ID
JOIN dbo.MT_STATUS s WITH (NOLOCK) ON s.HP_STA_ID = c.STATUS_ID
JOIN dbo.PERSON p WITH (NOLOCK) ON p.PERSON_ID = c.PERSON_ID;   -- เลือกคอลัมน์เท่านั้น ห้าม p.*
```

[[DB Catalog]] · [[ITOS - Query Guide]] · [[UFUND in Customer 360]] · [[Collection Union (K2 + ITOS)]]
