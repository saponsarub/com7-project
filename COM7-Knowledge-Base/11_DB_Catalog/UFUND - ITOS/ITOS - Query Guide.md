# ITOS - Query Guide

สินเชื่อ UFUND ระบบใหม่ — ไม่มีฐานให้ต่อตรง ต้องผ่าน **linked server บนเครื่อง K2**: `ILOAN_DATASOURCE.ILOAN_DATASOURCE.<schema>.<table>`
คอลัมน์เต็ม → [[ITOS - Schema Reference]] · ลึก → **[[ITOS Overview]]** · [[ITOS - Query Cookbook]] · [[ITOS - Address & Geography]]

| | |
|---|---|
| Dialect | SQL Server 4-part name · **ใส่ `NOLOCK` ไม่ได้** · catalog ไม่มี PK (ต้องรู้คีย์เอง) |
| ต่อ | profile `k2` (เครื่อง K2) |
| schema | `dbo` = ตาราง staging/รายงานของ ITOS · `ext_collection` = external table ชี้ระบบ collection (`S_*`) |

---

## ตารางหลัก

| ตาราง | 1 แถว = | คีย์ | หมายเหตุ |
|---|---|---|---|
| `dbo.M_CUST_CUSTOMER` | ลูกค้า | `CUSTOMER_ID` · `CUSTOMER_CODE` | เลขบัตร `IDENTITY_NO` = `ID_CARD_NO` (13 หลัก) · ชื่อ · วันเกิด · อีเมล |
| `dbo.M_CUST_PHONE_NO` | เบอร์ (หลายเบอร์/คน) | `PHONE_NO_ID` (`CUSTOMER_ID`) | `NUMBER` · `PHONE_NO_TYPE_ID` · `ACTIVE` |
| `dbo.M_CUST_ADDRESS` | ที่อยู่ (หลายแบบ/คน) | `ADDRESS_ID` (`CUSTOMER_ID`) | รหัสจังหวัด/อำเภอ/ตำบล → [[ITOS - Address & Geography]] |
| `ext_collection.S_CONTRACT` | สัญญา | `CONTRACT_ID` · `CONTRACT_NO` | `CONTRACT_CUSTCODE` → ลูกค้า · สถานะหนี้ `CONTRACT_DEBTSTATUSCODE/NAME` · ร้าน `CONTRACT_DEALERCODE` |
| `ext_collection.S_ASSET` | สินค้าในสัญญา | `ASSET_ID` (`ASSET_CONTRACTNO`) | `ASSET_SERIALNO` · `ASSET_IMEI` · ยี่ห้อ/รุ่น · `ASSET_ASOFDATE` |
| `ext_collection.S_OUTSTANDING` | ยอดคงค้างต่อสัญญา | `OUTS_ID` (`OUTS_CONTRACTNO`) | งวดค้าง `OUTS_OVDTERM` · วันค้าง `OUTS_OVDDAY` · ยอด `OUTS_AMTTOTAL` |
| `ext_collection.S_CUSTOMER` · `S_CUSTTEL` | ลูกค้า / เบอร์ฝั่ง collection | `CUST_CODE` · `TEL_CUSTCODE` | → Cookbook |
| `dbo.ITOS_COLLECTION_DETAIL` | สถานะติดตามหนี้ **ณ วันนี้** (โหลดทับทั้งตารางทุกวัน) | `CONTRACT_ID` | `CONTRACT_STATUS_ID`: `OD1`–`OD6` ค้าง 1–6 งวด · `WO` · `CLS` · ⚠️ `CREATE_DATE` = วันโหลด snapshot · `EXTRACT_DATE` = **cohort วันเปิดสัญญา** |
| `dbo.ITOS_COLLECTION_DETAIL_EOM` · `_SNAPSHOT` | ภาพสิ้นเดือน / ย้อนหลัง | – | ดู [[ITOS - Query Cookbook]] |
| `dbo.COLLECTION_S_ADDRESS` + `HP_COMMON_PROVINCE/DISTRICT/SUBDISTRICT` | ที่อยู่แบบรหัส 4 ประเภทต่อสัญญา | สัญญา + `ADDR_TYPE` | ⚠️ `ADDR_DISTRICT` เก็บรหัส**ตำบล** 6 หลัก · `AD01` ปัจจุบัน `AD02` ทะเบียนบ้าน `AD03` ที่ทำงาน `AD04` จัดส่ง · ซ้ำได้ → เลือก `ADDR_ID` มากสุด |
| `dbo.ITOS_STAGE_CONTRACT_BASE` | ทั้งพอร์ต (+ `GENDER` `AGE`) | – | 402k |

## เส้น join

```
M_CUST_CUSTOMER (CUSTOMER_ID, CUSTOMER_CODE) ─┬─ M_CUST_PHONE_NO (CUSTOMER_ID)
                                              ├─ M_CUST_ADDRESS (CUSTOMER_ID)
                                              └─ S_CONTRACT.CONTRACT_CUSTCODE = CUSTOMER_CODE  (100% · 16 พ.ย.)
S_CONTRACT (CONTRACT_NO) ─┬─ S_ASSET.ASSET_CONTRACTNO
                          └─ S_OUTSTANDING.OUTS_CONTRACTNO
ITOS_COLLECTION_DETAIL (CONTRACT_ID · ภาพ ณ วันโหลด CREATE_DATE)
เชื่อม K2: เลขบัตร (40,260 คนอยู่ทั้งสองระบบ) · เชื่อม ITEC: S_ASSET serial/IMEI ↔ SellItem.Serial [ยังไม่วัด]
```

## กับดัก

1. **ห้าม join ตารางใหญ่หลายตัวผ่าน linked server ในทีเดียว** — SQL Server ทำ remote nested loop ทีละแถว ช้ามาก · ดึงแยกทีละตาราง (กรองให้แคบ) แล้ว join ใน pandas
2. **ไม่มี PK ใน catalog** — คีย์ที่ใช้: `CUSTOMER_ID` · `PHONE_NO_ID` · `ADDRESS_ID` · `CONTRACT_ID` · `ASSET_ID` · `OUTS_ID`
3. **ลูกค้าคนเดิมสมัครใหม่ได้รหัสใหม่** (`CUSTOMER_CODE` ใหม่) — นับคนด้วยเลขบัตร (921k คนจาก 1.11M แถว · รวมผู้สมัครที่ไม่ได้ทำสัญญา)
4. ภาษาไทยใน `CONTRACT_STATUS_DESC` อ่านผ่าน pyodbc อาจเพี้ยน — ใช้รหัส `CONTRACT_STATUS_ID`
5. กรองคนที่ต้องตามจริง: `CONTRACT_STATUS_DESC <> 'Write Off' AND CONTRACT_STATUS_ID <> 'CLS'`
6. `S_OUTSTANDING.OUTS_ASOFDATE` ว่างในตัวอย่าง — วันที่ข้อมูลดูจาก `S_ASSET.ASSET_ASOFDATE` / batch `[ยังไม่ชัด]`
7. ช้า: ~60 วินาทีต่อ 50k แถว (เทียบ ~4 วินาทีของฐานอื่น)
8. **`ITOS_COLLECTION_DETAIL` โหลดทับทุกวัน** — กรองวันด้วย `CREATE_DATE` (วันโหลด) ไม่ใช่ `EXTRACT_DATE` (= cohort วันเปิดสัญญา · กรองวันล่าสุดจะได้แค่สัญญาเปิดใหม่ที่ยังไม่ถึงงวดแรก) · ดึงตอนเช้าอาจยังเป็นภาพเมื่อวาน → เช็ก `CREATE_DATE` ทุกครั้ง (ที่มา `scripts/itos/flood_waiver.py` · ก.ย. 2026)
9. **ใส่ `WITH (NOLOCK)` ไม่ได้** — external table ผ่าน linked server → error 46915

```sql
-- ลูกค้า + เบอร์ (ดึงแยก แล้ว join ใน pandas)
SELECT TOP (50000) CUSTOMER_ID, CUSTOMER_CODE, IDENTITY_NO, CREATE_DATE
FROM ILOAN_DATASOURCE.ILOAN_DATASOURCE.dbo.M_CUST_CUSTOMER WHERE CUSTOMER_ID > ? ORDER BY CUSTOMER_ID;

SELECT CONTRACT_ID, CONTRACT_NO, CONTRACT_DATE, CONTRACT_CUSTCODE, CONTRACT_DEBTSTATUSCODE
FROM ILOAN_DATASOURCE.ILOAN_DATASOURCE.ext_collection.S_CONTRACT WHERE CONTRACT_DATE >= '2026-01-01';
```

[[DB Catalog]] · [[K2 - Query Guide]] · [[Collection Union (K2 + ITOS)]] · [[K2 + ITOS Integration]]
