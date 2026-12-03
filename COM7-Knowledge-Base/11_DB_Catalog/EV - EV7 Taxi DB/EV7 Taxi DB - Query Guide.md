# EV7 Taxi DB - Query Guide

แท็กซี่ EV7 หลังส่งมอบ — สัญญา · ตารางงวดรายวัน · รับเงิน/ธนาคาร · ติดตามหนี้ · GPS · ตัด/คืนการชาร์จ — SQL Server `EV7`
คอลัมน์เต็ม → [[EV7 Taxi DB - Schema Reference]] · รหัส (`MAS_STATUS`) → [[EV7 Taxi DB - Lookups]] · ภาพรวม → **[[EV7 Taxi DB Overview]]** · ต้นน้ำ → [[GI Core - Query Guide]]

| | |
|---|---|
| Dialect | SQL Server 2019 · `WITH (NOLOCK)` · schema `dbo` |
| ต่อ | profile `ev7` · env `EV7DB_USER` / `EV7DB_PWD` (ไม่ใช่ `EV7_USER`) |
| ⚠️ | นับแถวด้วย `sys.partitions` · **ห้ามสแกน** `EV7_SMARTTAXI_TRACKING` (42M) · **ห้าม `SELECT *`** `EV7_DOCUMENT_OPERATION` (6.8 GB ไฟล์ในตาราง) |

---

## ตารางหลัก

| ตาราง | 1 แถว = | คีย์ |
|---|---|---|
| `EV7_CUSTOMER_OPERATION` | ลูกค้าที่รับรถ | `id_taxi` (= GI Core `taxi.id_taxi`) · `identitycard` · `vin_no` · `status` |
| `EV7_ContractInformation` | สัญญา | `CONTRACT_ID` · `CONTRACT_NO` · `STATUS_ID` |
| `EV7_CUSTOMER_CARD` | งวดรายวันของสัญญา | `CONTRACT_NO, INSTALL_NO` · `DUE_DATE` · `TOTAL_AMT` · `STATUS_ID` |
| `EV7TobePaid` | ยอดที่ต้องจ่ายรายวัน | `ContractNo, Date` |
| `EV7_HISTORY_PAID` | ตัดชำระ (จับคู่รับเงิน ↔ งวด) | `PAID_ID` · `REF_REPAY_*` · `REF_PAY_*` |
| `EV7_BANK_IMPORT` · `…_SCB` · `EV7_SCB_INTRADAY_PAYMENT` · `EV7_KBANK_*` · `EV7_mflow_Payments` | รับเงินจากธนาคาร | – |
| `EV7_COLLECTION_HIST` · `EV7_HISTORY_COLLECTION` | ติดตามหนี้ | `STATUS_ID` · ฝั่ง `HISTORY_COLLECTION` ใช้ `CONTRACT_ID` + `COLLECT_STATUS_ID` / `COLLECT_STATUS_NAME` (type COLLECTION) |
| `EV7_SMARTTAXI_TRACKING` | จุด GPS | `SMARTTAXI_ID_CAR` · `SMARTTAXI_DATE` `SMARTTAXI_TIME` · lat/long · มิเตอร์ · แบต |
| `EV7_SMARTTAXI_HISTORY_STATUS_CHARGE` | คำสั่งตัด/คืนการชาร์จ | `CONTRACT_NO` · `SMARTTAXI_TYPE` (`CUT_CHARGE` / `RESTORE_CHARGE`) |
| `EV7_NOTIFY` · `EV7_SUSPENSE` · `EV7_INSURANCE_OPERATION` · `EV7_CONTRACT_RTO` | แจ้งเตือน · เงินรอตรวจ · ประกัน · RTO | `contractNo` / `CONTRACT_NO` |

## เส้น join

```
GI Core taxi.id_taxi ═ EV7_CUSTOMER_OPERATION.id_taxi
EV7_ContractInformation (CONTRACT_NO) ─┬─ EV7_CUSTOMER_CARD (CONTRACT_NO) ── EV7_HISTORY_PAID
                                       ├─ EV7TobePaid (ContractNo)
                                       ├─ EV7_SMARTTAXI_HISTORY_STATUS_CHARGE (CONTRACT_NO)
                                       └─ EV7_NOTIFY (contractNo)
STATUS_ID ทุกตาราง → MAS_STATUS (STATUS_ID · TYPE · NAME)
```
ลูกค้า ↔ สัญญา: `EV7_CUSTOMER_OPERATION` ไม่มี `CONTRACT_NO` โดยตรง — เชื่อมผ่าน VIN/ทะเบียน หรือเลขบัตร (`ContractInformation.CITIZEN_ID` มีแค่ 704) `[ยังไม่ได้วัด]`

## รหัสสถานะ (`MAS_STATUS`)

| TYPE | รหัส |
|---|---|
| CUST_CARD (งวด) | 4 รอชำระ · 5 ชำระ · 6 Waive · 7 Free Day · 16 Discount |
| CONTRACT | 14 ลูกหนี้ปกติ · 15 บอกเลิกสัญญา · 31 ยกเลิกสัญญา |
| COLLECTION | 17 ติดตามปกติ · 18 แจ้งคืนรถ (ค้าง 4 งวด) · 19 แจ้งตัดไฟ · 20 ตัดไฟแล้ว · 21 ต่อไฟแล้ว · 22 ได้รถคืน · 23–25 ซ่อม · 26 ตัดไฟไม่ได้ · 27 รอรับรถคืน · 28 เสี่ยง NPL · 29 ป่วย · 30 บอกเลิก |
| BANK_IMPORT | 8 Waiting · 9 Complete · 10 Not Contract Found · 11 Auto Bill · 32 · 33 |

## กับดัก

1. `EV7_CUSTOMER_OPERATION.status` (`delivery` 2,046 · `cancel` 648 · …) **ไม่ตรง** GI Core `taxi.status` (`delivery` 2,758) — สัญญาที่ยกเลิกหลังส่งมอบ GI ไม่ได้อัปเดตกลับ `[อนุมาน]`
2. เลขบัตรใช้ `EV7_CUSTOMER_OPERATION.identitycard` (100%) ไม่ใช่ `ContractInformation.CITIZEN_ID` (26%)
3. `EV7_CUSTOMER_CARD` เป็นงวด**รายวัน** (2.6M แถว / ~2.8k สัญญา) — รวมรายเดือนก่อนรายงาน
4. ตาราง `BACKUP_*` · `TEMP_*` · `TEST_SMART_TAXI` · `LOG_*` ซ้ำของจริง — ข้ามทุกครั้ง
5. GPS ดึงแบบ incremental เท่านั้น (`scripts/taxi/ev7_sync.py`)

```sql
-- สัญญาที่ถูกตัดไฟล่าสุด 7 วัน
SELECT CONTRACT_NO, SMARTTAXI_TYPE, MAX(CREATED_AT) last_cmd
FROM dbo.EV7_SMARTTAXI_HISTORY_STATUS_CHARGE WITH (NOLOCK)
WHERE CREATED_AT >= DATEADD(day, -7, GETDATE()) GROUP BY CONTRACT_NO, SMARTTAXI_TYPE;

-- ยอดงวดค้างชำระต่อสัญญา (สถานะ 4 = รอชำระ) ถึงวันนี้
SELECT CONTRACT_NO, COUNT(*) days_due, SUM(TOTAL_AMT) amt
FROM dbo.EV7_CUSTOMER_CARD WITH (NOLOCK)
WHERE STATUS_ID = 4 AND DUE_DATE < CAST(GETDATE() AS date) GROUP BY CONTRACT_NO;
```

[[DB Catalog]] · [[EV7 Taxi DB Overview]] · [[GI Core - Query Guide]] · [[EV7 Taxi Tracking Map]]
