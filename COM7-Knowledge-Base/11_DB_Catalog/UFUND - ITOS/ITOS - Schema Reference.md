# ITOS - Schema Reference

> **สร้างอัตโนมัติ** จาก `_data/` ในโฟลเดอร์นี้ · snapshot 2026-11-18 · profile 2026-11-18
> สร้างใหม่: `python scripts/dbdoc/catalog.py --db itos` → `profile.py --db itos` → `render_md.py` · **วิธี query / join / ข้อควรระวัง → [[ITOS - Query Guide]]**

| | |
|---|---|
| ฐาน | ITOS · UFUND new (ILOAN_DATASOURCE ผ่าน linked server ของ K2) |
| Engine | linked · Microsoft SQL Server 2017 (RTM-GDR) (KB5046857) - 14.0.2070.1 (X64)  |
| เข้าถึง | `scripts/db.py` profile `k2` · database `HPCOM7` |
| ขนาด | 301 ตาราง · 15 view · 7,637 คอลัมน์ · 0 FK · แถวรวม ~30,336,039 |
| Profile | 11 ตารางสำคัญ (ตัวอย่างแถวล่าสุด ≤ 20,000) · lookup 0 ตาราง → [[ITOS - Lookups]] |

**อ่านตารางคอลัมน์**: `null%` = % แถวในตัวอย่างที่ว่าง (NULL / '') · `distinct` = ค่าไม่ซ้ำในตัวอย่าง · ค่า = ค่าที่พบบ่อย (รหัส/สถานะ) หรือช่วง min → max หรือรูปแบบ (mobile / id13 / email / thai / masked = % ของค่าที่ไม่ว่าง) · 🔒 = ข้อมูลส่วนบุคคล (ไม่เก็บค่า)

## ตารางสำคัญ

### `dbo.M_CUST_CUSTOMER`

แถว ~0 · PK `–` · ตัวอย่าง 20,000 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `CUSTOMER_ID` | int | 0 | 20,000 | 63023 → 83023 |
| `USER_BRANCH_ID` | varchar(100) | 100 | 1 | 001 (100%) |
| `CUSTOMER_GROUP_ID` | varchar(50) | 0 | 1 | C001 (100%) |
| `CUSTOMER_TYPE_ID` | varchar(50) | 0 | 2 | CT1 (100%) / CT3 (0%) |
| `TITLE_ID` | varchar(50) | 0 | 4 | 3 (54%) / 1 (40%) / 2 (6%) / TITLE04 (0%) |
| `GENDER_ID` | varchar(50) | 0 | 2 | 2 (60%) / 1 (40%) |
| `IDENTITY_TYPE_ID` 🔒 | varchar(50) | 0 | 2 | len ~6 |
| `EDUCATION_ID` | varchar(50) | 0 | 8 | 1 (37%) / 6 (31%) / 7 (15%) / 5 (12%) / 4 (3%) / 8 (1%) / 2 (1%) / 3 (0%) |
| `MARITAL_STATUS_ID` | varchar(50) | 0 | 7 | 1 (74%) / 2 (20%) / 3 (5%) / 5 (1%) / 4 (0%) / 7 (0%) / 6 (0%) |
| `RACE_ID` | varchar(50) | 100 | 1 | R01 (100%) |
| `NATIONALITY_ID` | varchar(50) | 0 | 1 | 1 (100%) |
| `CUSTOMER_CODE` 🔒 | varchar(20) | 0 | 20,000 | len ~15 |
| `IDENTITY_NO` 🔒 | varchar(50) | 0 | 17,973 | id13 100% · digits_only 100% · len ~13 |
| `ID_CARD_NO` 🔒 | varchar(50) | 0 | 17,973 | id13 100% · digits_only 100% · len ~13 |
| `ISSUE_DATE` | date | 100 | 0 |  |
| `ISSUE_BY` | varchar(50) | 100 | 0 |  |
| `EXPIRE_DATE` | date | 100 | 0 |  |
| `FIRST_NAME` 🔒 | varchar(4000) | 0 | 8,021 | thai 100% · len ~7 |
| `LAST_NAME` 🔒 | varchar(4000) | 0 | 15,091 | thai 100% · len ~8 |
| `BIRTHDATE` 🔒 | date | 0 | 8,948 | len ~10 |
| `TAX_NO` 🔒 | varchar(50) | 0 | 17,973 | id13 100% · digits_only 100% · len ~13 |
| `REGISTRATION_NO` | varchar(50) | 100 | 0 |  |
| `REGISTRATION_DATE` | date | 100 | 0 |  |
| `EMPLOYEE_AMOUNT` | int | 100 | 1 | 0.0 (100%) |
| `REGISTERED_CAPITAL` | numeric | 100 | 0 |  |
| `ACTIVE` | bit | 0 | 1 | True (100%) |
| `CREATE_BY` | varchar(50) | 0 | 2 | SYSTEM (100%) / CJN2MM8n3Mk= (0%) |
| `CREATE_DATE` | datetime | 0 | 19,998 | 2025-04-02 18:42:40 → 2025-09-24 11:09:04 |
| `UPDATE_BY` | varchar(50) | 100 | 1 | CJN2MM8n3Mk= (100%) |
| `UPDATE_DATE` | datetime | 100 | 1 | 2025-04-02 18:42:40 → 2025-04-02 18:42:40 |
| `BUSINESS_TYPE_ID` | varchar(50) | 100 | 1 | 0787500008 (100%) |
| `DETAIL` 🔒 | varchar(200) | 100 | 0 |  |
| `EXECUTION_DATE` | datetime | 100 | 0 |  |
| `PAID_IN_CAPITAL` | numeric | 100 | 0 |  |
| `REMARK` 🔒 | varchar(100) | 100 | 0 |  |
| `COMP_CODE` | varchar(20) | 0 | 5 | 2 (77%) / 3 (22%) / 1 (1%) / 5 (0%) / TFF (0%) |
| `COMP_BRANCH_CODE` | varchar(20) | 0 | 723 | digits_only 100% · len ~3 |
| `NICK_NAME` 🔒 | varchar(50) | 100 | 0 |  |
| `LIFETIME_FLAG` | bit | 100 | 1 | False (100%) |
| `PHOTO_IN_CARD` | nvarchar | 100 | 0 |  |
| `RELIGIOUS` | varchar(50) | 100 | 0 |  |
| `CUSTOMER_VERSION` | int | 100 | 0 |  |
| `EDIT_REMARK` 🔒 | varchar(4000) | 100 | 0 |  |
| `CUSTOMER_STATUS` | varchar(20) | 100 | 0 |  |
| `EMAIL_ADDRESS` 🔒 | varchar(500) | 0 | 18,235 | email 100% · len ~23 |
| `LINE_ID` 🔒 | varchar(100) | 100 | 0 |  |
| `FACE_BOOK_ID` | varchar(100) | 100 | 0 |  |
| `NUMBER_OF_CHILDREN` | int | 0 | 12 | 0.0 (61%) / 1.0 (21%) / 2.0 (14%) / 3.0 (3%) / 4.0 (1%) / 5.0 (0%) / 6.0 (0%) / 8.0 (0%) |

### `dbo.M_CUST_PHONE_NO`

แถว ~0 · PK `–` · ตัวอย่าง 20,000 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `PHONE_NO_ID` 🔒 | int | 0 | 20,000 |  |
| `CUSTOMER_ID` | int | 0 | 20,000 | 63023 → 83024 |
| `PHONE_NO_TYPE_ID` 🔒 | varchar(50) | 0 | 1 | len ~3 |
| `NUMBER` | varchar(50) | 0 | 18,011 | mobile 100% · digits_only 100% · len ~10 |
| `EXT` | varchar(10) | 100 | 0 |  |
| `REMARK` 🔒 | varchar(255) | 100 | 0 |  |
| `ACTIVE` | bit | 0 | 2 | True (99%) / False (1%) |
| `CREATE_BY` | varchar(50) | 0 | 1 | SYSTEM (100%) |
| `CREATE_DATE` | datetime | 0 | 20,000 | 2025-08-20 10:46:09 → 2026-02-07 18:12:59 |
| `UPDATE_BY` | varchar(50) | 100 | 0 |  |
| `UPDATE_DATE` | datetime | 89 | 2,248 | 2025-09-20 09:17:49 → 2026-02-07 18:12:59 |
| `COMP_CODE` | varchar(20) | 0 | 4 | 2 (77%) / 3 (22%) / 1 (1%) / 5 (0%) |
| `COMP_BRANCH_CODE` | varchar(20) | 0 | 722 | digits_only 100% · len ~3 |

### `dbo.M_CUST_ADDRESS`

แถว ~0 · PK `–` · ตัวอย่าง 20,000 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ADDRESS_ID` 🔒 | int | 0 | 20,000 |  |
| `CUSTOMER_ID` | int | 0 | 5,000 | 63023 → 68023 |
| `ADDRESS_TYPE_ID` 🔒 | varchar(50) | 0 | 4 | len ~4 |
| `PROVINCE_CODE` | varchar(50) | 0 | 77 | digits_only 100% · len ~2 |
| `DISTRICT_CODE` | varchar(50) | 0 | 861 | digits_only 100% · len ~4 |
| `SUBDISTRICT_CODE` | varchar(50) | 0 | 3,567 | digits_only 100% · len ~6 |
| `ZIPCODE_CODE` 🔒 | int | 0 | 905 | 10100 → 400140 |
| `LIVING_STATUS_ID` | varchar(50) | 0 | 7 | 11 (37%) / 0 (25%) / 13 (25%) / 14 (10%) / 16 (2%) / 12 (1%) / 15 (0%) |
| `HOUSE_NO` | varchar(50) | 0 | 3,912 | digits_only 53% · len ~4 |
| `VILLAGE_NO` | varchar(50) | 38 | 350 | digits_only 58% · thai 39% · len ~4 |
| `VILLAGE_NAME` 🔒 | varchar(250) | 85 | 983 | digits_only 11% · thai 66% · len ~8 |
| `FLOOR` | varchar(50) | 92 | 56 | digits_only 47% · len ~1 |
| `ROOM_NO` | varchar(50) | 100 | 0 |  |
| `SOI` 🔒 | varchar(50) | 86 | 939 | digits_only 15% · thai 55% · len ~7 |
| `ROAD` 🔒 | varchar(250) | 83 | 981 | thai 77% · len ~8 |
| `LIVING_AT` | varchar(10) | 100 | 0 |  |
| `LIVING_TIME` | varchar(10) | 75 | 62 | digits_only 100% · len ~2 |
| `HOUSE_REG_NO` | varchar(50) | 75 | 2,331 | digits_only 53% · len ~4 |
| `TEL` 🔒 | varchar(50) | 100 | 6 | mobile 50% · digits_only 100% · len ~10 |
| `FAX` 🔒 | varchar(50) | 100 | 0 |  |
| `REMARK` 🔒 | varchar(250) | 100 | 0 |  |
| `ACTIVE` | bit | 0 | 1 | True (100%) |
| `CREATE_BY` | varchar(50) | 0 | 1 | SYSTEM (100%) |
| `CREATE_DATE` | datetime | 0 | 19,999 | 2025-08-20 10:46:09 → 2026-02-07 18:12:59 |
| `UPDATE_BY` | varchar(50) | 0 | 1 | SYSTEM (100%) |
| `UPDATE_DATE` | datetime | 0 | 19,999 | 2025-08-20 10:46:09 → 2026-02-07 18:12:59 |
| `COMP_CODE` | varchar(20) | 0 | 4 | 2 (78%) / 3 (21%) / 1 (1%) / 5 (0%) |
| `COMP_BRANCH_CODE` | varchar(20) | 0 | 619 | digits_only 100% · len ~3 |
| `LATITUDE` 🔒 | varchar(30) | 100 | 0 |  |
| `LONGITUDE` 🔒 | varchar(30) | 100 | 0 |  |
| `LIVING_AT_MONTH` | int | 100 | 0 |  |
| `BUILDING` | varchar(100) | 92 | 381 | digits_only 7% · thai 31% · len ~5 |

### `ext_collection.S_CONTRACT`

แถว ~0 · PK `–` · ตัวอย่าง 20,000 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `CONTRACT_ID` | int | 0 | 20,000 | 5285998 → 5305997 |
| `CONTRACT_NO` | varchar(500) | 0 | 20,000 | len ~14 |
| `CONTRACT_DATE` | datetime | 0 | 53 | 2025-08-20 00:00:00 → 2025-10-11 00:00:00 |
| `CONTRACT_LOANTYPEID` | varchar(500) | 0 | 1 | HP (100%) |
| `CONTRACT_LOANPRODUCTID` | varchar(500) | 0 | 1 | HP6 (100%) |
| `CONTRACT_COSTREF` | varchar(500) | 100 | 0 |  |
| `CONTRACT_CONTREF` | varchar(500) | 100 | 0 |  |
| `CONTRACT_LEGALTYPE` | varchar(500) | 100 | 0 |  |
| `CONTRACT_LEGALSTATUS` | varchar(500) | 100 | 0 |  |
| `CONTRACT_STATUS` | varchar(500) | 0 | 3 | ACT (69%) / CLS (31%) / TEM (0%) |
| `CONTRACT_CUSTGROUP` | varchar(4000) | 0 | 1 | บุคคลทั่วไป (100%) |
| `CONTRACT_CUSTTYPE` | varchar(500) | 0 | 1 | บุคคลธรรมดา (100%) |
| `CONTRACT_CUSTCODE` | varchar(500) | 0 | 20,000 | len ~15 |
| `CONTRACT_CUSTNAME` 🔒 | varchar(4000) | 0 | 8,575 | thai 100% · len ~7 |
| `CONTRACT_CUSTLASTNAME` | varchar(4000) | 0 | 16,603 | thai 100% · len ~8 |
| `CONTRACT_CUSTPHONE` 🔒 | varchar(500) | 0 | 19,943 | mobile 100% · digits_only 100% · len ~10 |
| `CONTRACT_CUSTADDRESS` 🔒 | varchar(1000) | 0 | 19,832 | thai 100% · len ~64 |
| `CONTRACT_CUSTNATION` | varchar(500) | 0 | 1 | ไทย (100%) |
| `CONTRACT_CUSTCARDNO` 🔒 | varchar(500) | 0 | 19,943 | id13 100% · digits_only 100% · len ~13 |
| `CONTRACT_CUSTPROVINCE` | varchar(500) | 0 | 77 | thai 100% · len ~8 |
| `CONTRACT_CUSTAMPHUR` | varchar(500) | 0 | 4,889 | thai 100% · len ~7 |
| `CONTRACT_CUSTDISTRICT` | varchar(500) | 0 | 918 | thai 100% · len ~9 |
| `CONTRACT_GUARANTORCODE` 🔒 | varchar(500) | 100 | 0 |  |
| `CONTRACT_GUARANTORNAME` 🔒 | varchar(500) | 100 | 0 |  |
| `CONTRACT_GUARANTORLASTNAME` 🔒 | varchar(500) | 100 | 0 |  |
| `CONTRACT_COMPANYCODE` | varchar(500) | 0 | 5 | 2 (78%) / 3 (21%) / 1 (1%) / 6 (0%) / 5 (0%) |
| `CONTRACT_BRANCHCODE` | varchar(500) | 0 | 720 | digits_only 100% · len ~3 |
| `CONTRACT_DEBTSTATUSCODE` | varchar(500) | 0 | 1 | A (100%) |
| `CONTRACT_DEBTSTATUSNAME` | varchar(500) | 0 | 1 | Active (100%) |
| `CONTRACT_SUGGESTER` | varchar(500) | 100 | 0 |  |
| `CONTRACT_DEALERCODE` | varchar(500) | 100 | 0 |  |
| `CONTRACT_DEALERNAME` | varchar(500) | 100 | 0 |  |
| `CONTRACT_SALECODE` | varchar(500) | 100 | 0 |  |
| `CONTRACT_SALENAME` | varchar(500) | 100 | 0 |  |
| `CONTRACT_MARKETINGCODE` | varchar(500) | 100 | 0 |  |
| `CONTRACT_MARKETINGNAME` | varchar(500) | 100 | 0 |  |
| `CONTRACT_NPL` | char(1) | 100 | 0 |  |
| `CONTRACT_NPLDATE` | datetime | 100 | 0 |  |
| `CONTRACT_STOPVAT` | char(1) | 100 | 0 |  |
| `CONTRACT_STOPVATDATE` | datetime | 100 | 0 |  |
| `CONTRACT_STOPRECOGNIZE` | char(1) | 100 | 0 |  |
| `CONTRACT_STOPRECOGNIZEDATE` | datetime | 100 | 0 |  |
| `CONTRACT_STOPBOT` | char(1) | 100 | 0 |  |
| `CONTRACT_STOPBOTDATE` | datetime | 100 | 0 |  |
| `CONTRACT_CLOSINGDATE` | datetime | 100 | 0 |  |
| `CONTRACT_CLOSINGCONDITION` | varchar(500) | 100 | 0 |  |
| `CONTRACT_DEDUCTAMT` | float | 100 | 0 |  |
| `CONTRACT_NEWCONTRACTNO` | varchar(500) | 100 | 0 |  |
| `CONTRACT_NEWCUSTNAME` 🔒 | varchar(500) | 100 | 0 |  |
| `CONTRACT_OLDCONTRACTNO` | varchar(500) | 100 | 0 |  |
| `CONTRACT_OLDCUSTNAME` 🔒 | varchar(500) | 100 | 0 |  |
| `CONTRACT_REASSIGNSEQ` | bigint | 100 | 0 |  |
| `CONTRACT_REASSIGNDATE` | datetime | 100 | 0 |  |
| `CONTRACT_RESTRUCTURESEQ` | bigint | 100 | 0 |  |
| `CONTRACT_RESTRUCTUREDATE` | datetime | 100 | 0 |  |
| `CONTRACT_CABINETREF` | varchar(500) | 100 | 0 |  |
| `CONTRACT_STATUSCODE` | varchar(500) | 0 | 1 | A (100%) |
| `CONTRACT_STATUSNAME` | varchar(500) | 0 | 1 | Active (100%) |
| `CONTRACT_APPROVESTATUSCODE` | varchar(500) | 100 | 0 |  |
| `CONTRACT_APPROVESTATUSNAME` | varchar(500) | 100 | 0 |  |
| `CONTRACT_BATCHROUND` | bigint | 0 | 1 | 1079 (100%) |
| `CONTRACT_ASOFDATE` | datetime2 | 0 | 1 | 2026-01-27 00:00:00 → 2026-01-27 00:00:00 |
| `CONTRACT_NONSTARTER` | varchar(500) | 100 | 0 |  |
| `CONTRACT_CREATEBY` | varchar(500) | 0 | 867 | len ~6 |
| `CONTRACT_CREATEDATE` | datetime | 0 | 19,886 | 2025-08-20 04:57:10 → 2025-10-11 09:25:42 |
| `CONTRACT_UPDATEBY` | varchar(500) | 0 | 867 | len ~6 |
| `CONTRACT_UPDATEDATE` | datetime | 0 | 14,837 | 2025-08-20 05:21:27 → 2026-09-29 06:50:03 |
| `CONTRACT_BATCH_FLAG` | varchar(500) | 100 | 0 |  |
| `CONTRACT_SUBSTATUS` | varchar(500) | 0 | 5 | ปกติ (66%) / ปิดปกติ (29%) / ปิดหนี้สูญ (3%) / ปิดก่อนกำหนด (2%) / ยกเลิกสัญญา (0%) |
| `CONTRACT_RECEIVE_TYPE` | varchar(500) | 0 | 1 | INS (100%) |
| `CONTRACT_FIRST_PAYMENTDATE` | date | 0 | 52 | len ~10 |

### `ext_collection.S_ASSET`

แถว ~0 · PK `–` · ตัวอย่าง 20,000 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ASSET_ID` | int | 0 | 20,000 | 41361004 → 41381061 |
| `ASSET_CONTRACTNO` | varchar(50) | 0 | 20,000 | len ~14 |
| `ASSET_PRODUCTNAME` | varchar(100) | 0 | 323 | len ~19 |
| `ASSET_CATEGORYNAME` | varchar(100) | 0 | 3 | Smart Phone (89%) / Tablet (8%) / Laptop (2%) |
| `ASSET_REGISTERNO` | varchar(50) | 0 | 1 | - (100%) |
| `ASSET_GEAR` | varchar(100) | 0 | 1 | - (100%) |
| `ASSET_BRAND` | varchar(100) | 0 | 17 | Apple (60%) / OPPO (14%) / Vivo (11%) / XIAOMI (4%) / Honor (3%) / Infinix (2%) / iQOO (2%) / Realme (1%) |
| `ASSET_SERIALNO` 🔒 | varchar(200) | 3 | 12,396 | len ~6 |
| `ASSET_WEIGHT` | decimal | 100 | 0 |  |
| `ASSET_YEAR` | bigint | 100 | 0 |  |
| `ASSET_MODEL` | varchar(500) | 0 | 726 | len ~42 |
| `ASSET_CC` | decimal | 100 | 0 |  |
| `ASSET_REGISTERDATE` | datetime | 100 | 0 |  |
| `ASSET_COLOR` | varchar(100) | 0 | 236 | len ~8 |
| `ASSET_MILAGE` | decimal | 100 | 0 |  |
| `ASSET_DUTYEXPIREDATE` | datetime | 100 | 0 |  |
| `ASSET_REGISTERTYPE` | varchar(100) | 0 | 1 | - (100%) |
| `ASSET_TRANSFERDATE` | datetime | 100 | 0 |  |
| `ASSET_FUELTYPE` | varchar(100) | 0 | 1 | - (100%) |
| `ASSET_PROVINCE` | varchar(100) | 0 | 20 | กรุงเทพมหานคร (18%) / สมุทรสาคร (12%) / พระนครศรีอยุธยา (11%) / ปทุมธานี (9%) / นนทบุรี (8%) / นครปฐม (5%) / … |
| `ASSET_PARKINGPLACE` | varchar(200) | 0 | 1 | - (100%) |
| `ASSET_ROUTE` | varchar(200) | 0 | 1 | - (100%) |
| `ASSET_USER` | varchar(100) | 0 | 1 | - (100%) |
| `ASSET_FREEINSURANCE` | char(1) | 0 | 1 | - (100%) |
| `ASSET_FREEREGISTER` | char(1) | 0 | 1 | - (100%) |
| `ASSET_PURPOSEOFUSE` | varchar(200) | 0 | 1 | - (100%) |
| `ASSET_CHASSISNO` | varchar(50) | 0 | 1 | - (100%) |
| `ASSET_CATEGORYCODE` | varchar(100) | 0 | 3 | 01 (90%) / 02 (8%) / 03 (2%) |
| `ASSET_ENGINENO` | varchar(50) | 0 | 1 | - (100%) |
| `ASSET_SEQ` | bigint | 0 | 20,000 | 41360015 → 41380072 |
| `ASSET_CAROLDNEW` | varchar(100) | 0 | 1 | - (100%) |
| `ASSET_BATCHROUND` | bigint | 0 | 1 | 283368 (100%) |
| `ASSET_ASOFDATE` | datetime2 | 0 | 1 | 2026-08-20 00:00:00 → 2026-08-20 00:00:00 |
| `ASSET_REGISTERAMT` | decimal | 100 | 0 |  |
| `ASSET_COM_CODE` | varchar(20) | 0 | 2 | BaNANA (98%) / U-Store (2%) |
| `ASSET_COM_BRANCH_CODE` | varchar(20) | 0 | 69 | digits_only 100% · len ~3 |
| `ASSET_MORTGAGE_FLAG` | bit | 0 | 1 | False (100%) |
| `ASSET_NAMETH` 🔒 | varchar(100) | 0 | 1 | len ~1 |
| `ASSET_IMEI` 🔒 | varchar(200) | 57 | 8,674 | digits_only 96% · len ~15 |
| `ASSET_PHY_ID` | varchar(200) | 0 | 19,987 | len ~10 |
| `ASSET_PRODUCT_NO` | varchar(200) | 0 | 1,291 | id13 35% · digits_only 96% · len ~13 |
| `ASSET_STORAGE_SIZE` | varchar(30) | 0 | 11 | 256GB (67%) / 128GB (16%) / 512GB (14%) / 128 GB (1%) / 256 GB (1%) / 1TB (0%) / 512 GB (0%) / 64GB (0%) |
| `ASSET_NO` | varchar(30) | 0 | 20,000 | len ~19 |
| `ASSET_MODELCODE` | varchar(50) | 0 | 726 | id13 36% · digits_only 96% · len ~12 |

### `ext_collection.S_OUTSTANDING`

แถว ~0 · PK `–` · ตัวอย่าง 20,000 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `OUTS_ID` | int | 0 | 20,000 | 41144222 → 41171461 |
| `OUTS_CONTRACTNO` | varchar(50) | 0 | 20,000 | len ~14 |
| `OUTS_LOANTYPEID` | varchar(50) | 0 | 1 | HP (100%) |
| `OUTS_PAIDTERM` | bigint | 0 | 30 | 0 → 48 |
| `OUTS_PAIDAMTEXCVAT` | decimal | 0 | 7,622 | 0.0 → 78447.84 |
| `OUTS_PAIDAMTVAT` | decimal | 0 | 7,295 | 0.0 → 5491.2 |
| `OUTS_PAIDAMTTOTAL` | decimal | 0 | 7,415 | 0.0 → 83939.04 |
| `OUTS_TERM` | bigint | 0 | 15 | 0 (93%) / 13 (1%) / 1 (1%) / 14 (1%) / 2 (1%) / 4 (0%) / 6 (0%) / 12 (0%) |
| `OUTS_AMTEXCVAT` | decimal | 0 | 6,908 | 0.0 → 86679.72 |
| `OUTS_AMTVAT` | decimal | 0 | 6,759 | 0.0 → 6067.44 |
| `OUTS_AMTTOTAL` | decimal | 0 | 6,707 | 0.0 → 92747.16 |
| `OUTS_PRINCIPLE` | decimal | 0 | 1,520 | 2100.0 → 64900.0 |
| `OUTS_PRINCIPLEVAT` | decimal | 0 | 1,090 | 137.0 → 4245.0 |
| `OUTS_PRINCIPLETOTAL` | decimal | 0 | 1,510 | 1962.0 → 60654.0 |
| `OUTS_INTEREST` | decimal | 0 | 4,357 | 444.17 → 50164.38 |
| `OUTS_INTERESTVAT` | decimal | 0 | 4,275 | 31.11 → 3511.62 |
| `OUTS_INTERESTTOTAL` | decimal | 0 | 3,945 | 475.28 → 53676.0 |
| `OUTS_OVDTERM` | decimal | 0 | 15 | 0.0 (93%) / 1.0 (2%) / 11.0 (1%) / 2.0 (0%) / 12.0 (0%) / 13.0 (0%) / 9.0 (0%) / 10.0 (0%) |
| `OUTS_OVDDAY` | bigint | 0 | 370 | 0 → 424 |
| `OUTS_OVDAMTEXCVAT` | decimal | 0 | 1,224 | 0.0 → 42741.46 |
| `OUTS_OVDAMTVAT` | decimal | 0 | 1,220 | 0.0 → 2796.17 |
| `OUTS_OVDAMTTOTAL` | decimal | 0 | 1,224 | 0.0 → 42741.46 |
| `OUTS_OVDSTARTDATE` | datetime | 93 | 369 | 2025-09-20 00:00:00 → 2026-11-17 00:00:00 |
| `OUTS_OVDENDDATE` | datetime | 1 | 19,314 | 2025-09-09 00:00:00 → 2026-11-18 23:59:13 |
| `OUTS_PARTIALAMTEXCVAT` | decimal | 0 | 3,543 | 0.0 → 5170.17 |
| `OUTS_PARTIALAMTVAT` | decimal | 100 | 0 |  |
| `OUTS_PARTIALAMTTOTAL` | decimal | 0 | 335 | 0.0 → 3700.25 |
| `OUTS_WHTPCT` | decimal | 100 | 0 |  |
| `OUTS_DUEDATE` | datetime | 93 | 369 | 2025-09-20 00:00:00 → 2026-11-17 00:00:00 |
| `OUTS_LASTPAYMENTDATE` | datetime | 1 | 19,314 | 2025-09-09 00:00:00 → 2026-11-18 23:59:13 |
| `OUTS_PENDINGAMTEXCVAT` | decimal | 0 | 1,231 | 0.0 → 39945.29 |
| `OUTS_PENDINGAMTVAT` | decimal | 0 | 1,220 | 0.0 → 2796.17 |
| `OUTS_PENDINGAMTTOTAL` | decimal | 0 | 1,224 | 0.0 → 42741.46 |
| `OUTS_FOLLOWUPFEE` | decimal | 0 | 1 | 0.0 (100%) |
| `OUTS_LETTERFEE` | decimal | 0 | 23 | -200.0 → 600.0 |
| `OUTS_BATCHROUND` | bigint | 100 | 0 |  |
| `OUTS_ASOFDATE` | datetime2 | 100 | 0 |  |
| `OUTS_OVDLSTPRD` | char(1) | 100 | 0 |  |
| `OUTS_COM_CODE` | varchar(20) | 0 | 5 | 2 (79%) / 3 (20%) / 1 (1%) / 5 (0%) / 6 (0%) |
| `OUTS_COM_BRANCH_CODE` | varchar(20) | 0 | 751 | digits_only 100% · len ~3 |
| `OUTS_BATCH_FLAG` | varchar(1) | 0 | 1 | Y (100%) |
| `OUTS_PENALTY` | decimal | 100 | 0 |  |
| `OUTS_INTERESTATBILLING` | decimal | 100 | 0 |  |
| `OUTS_INTERESTATCURRENTCAL` | decimal | 100 | 0 |  |
| `OUTS_INTERESTATOFACCRUED` | decimal | 100 | 0 |  |
| `OUT_LETTER_FEE1` | decimal | 100 | 0 |  |
| `OUT_LETTER_FEE23` | decimal | 100 | 0 |  |
| `OUT_LASTPAID_ASOFDATE` | date | 100 | 0 |  |

### `dbo.ITOS_COLLECTION_DETAIL_EOM`

แถว ~181,658 · PK `AsOfDate, CONTRACT_ID` · ตัวอย่าง 20,000 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `AsOfDate` 🔑 | date | 0 | 5 | 2025-12-31 (46%) / 2025-11-30 (24%) / 2025-10-31 (14%) / 2026-01-31 (13%) / 2025-09-30 (3%) |
| `CONTRACT_ID` 🔑 | int | 0 | 10,536 | 1303 → 48884 |
| `CONTRACT_NUMBER` | varchar(50) | 0 | 10,536 | len ~14 |
| `CONTRACT_STATUS_ID` | varchar(50) | 0 | 2 | ACT (100%) / CLS (0%) |
| `CONTRACT_STATUS_DESC` | nvarchar(200) | 0 | 7 | Overdue 1 (75%) / เธฅเธนเธเธซเธเธตเนเธเธเธ•เธด (13%) / Overdue 2 (9%) / Overdue 3 (1%) / Overdue 4 (1%) … |
| `PRODUCT_ID` | varchar(50) | 0 | 1 | HP6 (100%) |
| `UPDATE_DATE` | date | 0 | 104 | len ~10 |
| `PRODUCT_TYPE` | varchar(50) | 0 | 1 | HP (100%) |
| `TOTAL_OUTSTANDING` | decimal | 0 | 3,281 | 2315.07 → 119416.32 |
| `TOTAL_PRINCIPAL` | decimal | 0 | 1,509 | 1869.15 → 60654.21 |
| `TOTAL_INTEREST` | decimal | 0 | 3,523 | 294.45 → 50949.64 |
| `TOTAL_VAT` | decimal | 0 | 3,002 | 151.47 → 7812.48 |
| `NUMBER_OF_PERIOD` | int | 0 | 6 | 24 (29%) / 12 (25%) / 18 (18%) / 48 (11%) / 36 (11%) / 9 (5%) |
| `INSTALLMENT_PER_PERIOD` | decimal | 0 | 3,275 | 126.74 → 7317.98 |
| `PAID_TOTAL_OUTSTANDING` | decimal | 0 | 5,510 | 0.0 → 49508.64 |
| `PAID_TOTAL_PRINCIPAL` | decimal | 0 | 1 | 0.0 (100%) |
| `PAID_TOTAL_INTEREST` | decimal | 0 | 1 | 0.0 (100%) |
| `PAID_TOTAL_VAT` | decimal | 0 | 5,416 | 0.0 → 3238.92 |
| `PAID_NUMBER_OF_PERIOD` | int | 0 | 16 | 0 → 48 |
| `PERIOD_DUE_DATE` | date | 0 | 124 | len ~10 |
| `LAST_REPAY_DATE` | date | 32 | 148 | len ~10 |
| `REMAINING_OUTSTANDING` | decimal | 0 | 7,766 | 0.0 → 119416.32 |
| `REMAINING_PRINCIPAL` | decimal | 0 | 1,509 | 1869.15 → 60654.21 |
| `REMAINING_INTEREST` | decimal | 0 | 3,523 | 294.45 → 50949.64 |
| `REMAINING_VAT` | decimal | 0 | 7,907 | 0.0 → 7812.48 |
| `REMAINING_PERIOD` | int | 0 | 40 | 0 → 48 |
| `INVOICE_NUMBER` | varchar(50) | 100 | 0 |  |
| `INVOICE_DATE` | date | 100 | 0 |  |
| `NUMBER_OF_OD_INSTALLMENT` | int | 0 | 6 | 1 (75%) / 0 (13%) / 2 (9%) / 3 (1%) / 4 (1%) / 5 (0%) |
| `OD_AMOUNT` | decimal | 0 | 4,453 | 0.0 → 14792.25 |
| `PENALTY_AMT` | decimal | 0 | 6 | 100.0 (76%) / 0.0 (13%) / 200.0 (9%) / 300.0 (1%) / 400.0 (1%) / 500.0 (0%) |
| `PENALTY_RECEIVED` | decimal | 0 | 39 | 0.0 → 300.0 |
| `COLLECT_AMT` | decimal | 0 | 10 | 50.0 (45%) / 0.0 (43%) / 100.0 (5%) / 150.0 (4%) / 200.0 (1%) / 250.0 (1%) / 300.0 (0%) / 350.0 (0%) |
| `COLLECT_RECEIVED` | decimal | 0 | 13 | 0.0 (74%) / 50.0 (23%) / 100.0 (2%) / 150.0 (1%) / 200.0 (0%) / 250.0 (0%) / 0.58 (0%) / 99.42 (0%) |
| `TOTAL_FOLLOW_UP_AMOUNT` | decimal | 0 | 7,110 | 152.95 → 22353.94 |
| `IS_FIRST_DUE` | bit | 0 | 2 | False (67%) / True (33%) |
| `IS_LAST_DUE` | bit | 0 | 2 | False (100%) / True (0%) |
| `PAID_TOTAL_OUTSTANDING_TO_DUE` | decimal | 0 | 5,483 | 0.0 → 25850.85 |
| `PAID_TOTAL_PRINCIPAL_TO_DUE` | decimal | 0 | 1 | 0.0 (100%) |
| `PAID_TOTAL_INTEREST_TO_DUE` | decimal | 0 | 1 | 0.0 (100%) |
| `PAID_TOTAL_VAT_TO_DUE` | decimal | 0 | 5,387 | 0.0 → 1691.2 |
| `ASSIGN_TO_TEAM` | varchar(50) | 100 | 0 |  |
| `ASSIGN_TO_TEAM_DESC` | nvarchar(200) | 100 | 0 |  |
| `EMP_CODE` | varchar(50) | 100 | 0 |  |
| `EMP_NAME` 🔒 | nvarchar(250) | 100 | 0 |  |
| `ASSIGN_SNAP_DATE` | date | 100 | 0 |  |
| `CUSTOMER_BIRTH_DATE` 🔒 | date | 0 | 6,997 | len ~10 |
| `CUSTOMER_PHONE_NUM` 🔒 | varchar(100) | 0 | 10,506 | mobile 100% · digits_only 100% · len ~10 |
| `CUSTOMER_NAME` 🔒 | nvarchar(1000) | 0 | 10,506 | thai 100% · len ~16 |
| `CUSTOMER_OCCUPATION` | nvarchar(800) | 0 | 2,049 | thai 95% · len ~10 |
| `PRODUCT_NAME` 🔒 | nvarchar(500) | 0 | 152 | len ~18 |
| `PRODUCT_MODEL` | nvarchar(500) | 0 | 389 | len ~42 |
| `PRODUCT_SERIAL_NO` 🔒 | varchar(200) | 0 | 8,949 | digits_only 11% · len ~10 |
| `GUARANTOR_NAME` 🔒 | nvarchar(1000) | 100 | 0 |  |
| `GUARANTOR_RELATION` 🔒 | nvarchar(200) | 100 | 0 |  |
| `GUARANTOR_PHONE_NUM` 🔒 | varchar(100) | 100 | 0 |  |
| `WRITEOFF_DATE` | date | 100 | 0 |  |
| `WRITEOFF_AMOUNT` | decimal | 100 | 0 |  |
| `CREATE_DATE` | datetime2 | 0 | 5 | 2026-10-20 06:04:24 → 2026-10-20 06:08:42 |
| `DPD` | int | 0 | 127 | 0 → 133 |
| `PENALTY_RECEIVED_SUM` | decimal | 0 | 33 | 0.0 → 500.0 |
| `COLLECT_RECEIVED_SUM` | decimal | 0 | 14 | 0.0 (68%) / 50.0 (20%) / 100.0 (8%) / 150.0 (3%) / 200.0 (1%) / 250.0 (0%) / 300.0 (0%) / 350.0 (0%) |
| `PENALTY_RECEIVED_INST` | decimal | 100 | 0 |  |
| `COLLECT_RECEIVED_INST` | decimal | 100 | 0 |  |
| `PENALTY_RECEIVED_SUM_INST` | decimal | 100 | 0 |  |
| `COLLECT_RECEIVED_SUM_INST` | decimal | 100 | 0 |  |

### `dbo.ITOS_COLLECTION_DETAIL`

แถว ~16,742 · PK `EXTRACT_DATE, CONTRACT_ID` · ตัวอย่าง 16,742 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `EXTRACT_DATE` 🔑 | date | 0 | 1 | 2026-11-16 (100%) |
| `CONTRACT_ID` 🔑 | int | 0 | 16,742 | 1308 → 356346 |
| `CONTRACT_NUMBER` | varchar(50) | 0 | 16,742 | len ~14 |
| `CONTRACT_STATUS_ID` | varchar(50) | 0 | 7 | OD1 (67%) / WO (9%) / OD2 (9%) / OD3 (5%) / OD4 (4%) / OD5 (3%) / OD6 (3%) |
| `CONTRACT_STATUS_DESC` | varchar(200) | 0 | 7 | Overdue 1 (67%) / Write Off (9%) / Overdue 2 (9%) / Overdue 3 (5%) / Overdue 4 (4%) / Overdue 5 (3%) / Overdu… |
| `PRODUCT_ID` | varchar(50) | 0 | 1 | HP6 (100%) |
| `UPDATE_DATE` | date | 0 | 422 | len ~10 |
| `PRODUCT_TYPE` | varchar(50) | 0 | 1 | HP (100%) |
| `TOTAL_OUTSTANDING` | decimal | 0 | 6,001 | 2314.92 → 133216.32 |
| `TOTAL_PRINCIPAL` | decimal | 0 | 2,555 | 1933.74 → 88691.59 |
| `TOTAL_INTEREST` | decimal | 0 | 6,212 | 229.74 → 56837.89 |
| `TOTAL_VAT` | decimal | 0 | 5,320 | 151.44 → 8714.88 |
| `NUMBER_OF_PERIOD` | int | 0 | 6 | 24 (30%) / 18 (29%) / 12 (21%) / 36 (12%) / 48 (8%) / 9 (0%) |
| `INSTALLMENT_PER_PERIOD` | decimal | 0 | 5,982 | 92.0 → 6730.31 |
| `PAID_TOTAL_OUTSTANDING` | decimal | 0 | 10,466 | 0.0 → 57374.2 |
| `PAID_TOTAL_PRINCIPAL` | decimal | 5 | 10,030 | 0.0 → 44179.29 |
| `PAID_TOTAL_INTEREST` | decimal | 5 | 9,679 | 0.0 → 18904.33 |
| `PAID_TOTAL_VAT` | decimal | 0 | 9,769 | 0.0 → 3753.5 |
| `PAID_NUMBER_OF_PERIOD` | int | 0 | 15 | 0 (16%) / 1 (11%) / 2 (10%) / 4 (9%) / 3 (9%) / 5 (8%) / 6 (8%) / 7 (5%) |
| `PERIOD_DUE_DATE` | date | 0 | 418 | len ~10 |
| `LAST_REPAY_DATE` | date | 14 | 395 | len ~10 |
| `REMAINING_OUTSTANDING` | decimal | 5 | 11,490 | 0.16 → 133216.32 |
| `REMAINING_PRINCIPAL` | decimal | 5 | 9,399 | 237.75 → 77457.79 |
| `REMAINING_INTEREST` | decimal | 5 | 9,931 | 7.27 → 56837.89 |
| `REMAINING_VAT` | decimal | 5 | 11,295 | 0.01 → 7643.46 |
| `REMAINING_PERIOD` | int | 0 | 49 | 0 → 48 |
| `INVOICE_NUMBER` | varchar(50) | 27 | 12,272 | digits_only 100% · len ~14 |
| `INVOICE_DATE` | date | 27 | 294 | len ~10 |
| `NUMBER_OF_OD_INSTALLMENT` | int | 0 | 14 | 1 (67%) / 2 (9%) / 3 (5%) / 4 (4%) / 5 (3%) / 6 (3%) / 7 (2%) / 8 (2%) |
| `OD_AMOUNT` | decimal | 0 | 9,545 | 0.16 → 54709.32 |
| `PENALTY_AMT` | decimal | 5 | 152 | 0.0 → 1000.0 |
| `COLLECT_AMT` | decimal | 0 | 44 | -200.0 → 600.0 |
| `TOTAL_FOLLOW_UP_AMOUNT` | decimal | 0 | 11,426 | 242.26 → 59718.43 |
| `IS_FIRST_DUE` | bit | 0 | 2 | False (84%) / True (16%) |
| `IS_LAST_DUE` | bit | 0 | 2 | False (98%) / True (2%) |
| `PAID_TOTAL_OUTSTANDING_TO_DUE` | decimal | 16 | 5,598 | 0.0 → 6484.2 |
| `PAID_TOTAL_PRINCIPAL_TO_DUE` | decimal | 16 | 7,817 | 0.0 → 5179.85 |
| `PAID_TOTAL_INTEREST_TO_DUE` | decimal | 16 | 7,769 | 0.0 → 2110.43 |
| `PAID_TOTAL_VAT_TO_DUE` | decimal | 16 | 4,695 | 0.0 → 424.2 |
| `ASSIGN_TO_TEAM` | varchar(50) | 10 | 5 | NC (54%) / CC (35%) / MPP (6%) / PP (5%) / PDV (0%) |
| `EMP_CODE` | varchar(50) | 10 | 27 | len ~9 |
| `EMP_NAME` 🔒 | nvarchar(250) | 10 | 27 | thai 65% · len ~13 |
| `CUSTOMER_BIRTH_DATE` 🔒 | date | 0 | 9,035 | len ~10 |
| `CUSTOMER_PHONE_NUM` 🔒 | varchar(100) | 0 | 16,719 | mobile 100% · digits_only 100% · len ~10 |
| `CUSTOMER_NAME` 🔒 | nvarchar(1000) | 0 | 16,726 | thai 100% · len ~16 |
| `CUSTOMER_ADDRESS_REGISTER` 🔒 | nvarchar(2000) | 0 | 16,662 | thai 100% · len ~51 |
| `CUSTOMER_ADDRESS_CURRENT` 🔒 | nvarchar(2000) | 0 | 16,684 | thai 100% · len ~55 |
| `CUSTOMER_ADDRESS_DELIVERY` 🔒 | nvarchar(2000) | 0 | 16,684 | thai 100% · len ~55 |
| `CUSTOMER_OCCUPATION` | nvarchar(800) | 0 | 2,930 | thai 96% · len ~10 |
| `PRODUCT_NAME` 🔒 | nvarchar(500) | 0 | 361 | len ~19 |
| `PRODUCT_MODEL` | nvarchar(500) | 0 | 812 | len ~42 |
| `PRODUCT_SERIAL_NO` 🔒 | varchar(200) | 0 | 11,683 | len ~7 |
| `GUARANTOR_NAME` 🔒 | nvarchar(1000) | 100 | 0 |  |
| `GUARANTOR_RELATION` 🔒 | nvarchar(200) | 100 | 0 |  |
| `GUARANTOR_PHONE_NUM` 🔒 | varchar(100) | 100 | 0 |  |
| `CREATE_DATE` | datetime2 | 0 | 1 | 2026-11-16 23:18:03 → 2026-11-16 23:18:03 |
| `MODIFY_DATE` | datetime2 | 100 | 0 |  |
| `ASSIGN_TO_TEAM_DESC` | nvarchar(200) | 10 | 5 | งานติดต่อไม่ได้ (54%) / ปกติ (35%) / งานผิดนัดชำระ (6%) / งานนัดชำระ (5%) / ชำระแล้ว (0%) |
| `CONTRACT_DATE` | date | 0 | 422 | len ~10 |
| `MODEL_NUMBER` | varchar(100) | 0 | 813 | id13 32% · digits_only 96% · len ~12 |
| `ACCESSORIES` | nvarchar(500) | 94 | 22 | Pencil (84%) / OPPO Watch S (7%) / OPPO Enco Air5s (1%) / Enco Air5 Pro (1%) / OPPO Bubble Sliver (1%) / Enco… |
| `ASSIGN_DATE` | date | 10 | 31 | len ~10 |
| `PRODUCT_BRAND` | nvarchar(200) | 0 | 19 | Apple (65%) / OPPO (12%) / Vivo (10%) / XIAOMI (4%) / Honor (3%) / Realme (1%) / Infinix (1%) / TECNO (1%) |
| `MAX_PERIOD_DUE_DATE` | date | 0 | 1,428 | len ~10 |
| `PAID_DATE_TO_DUE` | date | 24 | 394 | len ~10 |

### `dbo.ITOS_STAGE_CONTRACT_BASE`

แถว ~401,696 · PK `EXTRACT_DATE, CONTRACT_ID` · ตัวอย่าง 20,000 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `EXTRACT_DATE` 🔑 | date | 0 | 1 | 2026-01-27 (100%) |
| `CONTRACT_ID` 🔑 | int | 0 | 20,000 | 1300 → 21299 |
| `CONTRACT_NUMBER` | varchar(50) | 0 | 20,000 | len ~14 |
| `CONTRACT_CUSTCODE` | varchar(20) | 0 | 20,000 | len ~15 |
| `CONTRACT_STATUS_ID` | varchar(50) | 0 | 1 | A (100%) |
| `CONTRACT_STATUS_DESC` | varchar(200) | 0 | 1 | Active (100%) |
| `PRODUCT_ID` | varchar(50) | 0 | 1 | HP6 (100%) |
| `PRODUCT_TYPE` | varchar(50) | 0 | 1 | HP (100%) |
| `UPDATE_DATE` | date | 0 | 54 | len ~10 |
| `TOTAL_OUTSTANDING` | decimal | 0 | 4,397 | 2315.07 → 119416.32 |
| `TOTAL_PRINCIPAL` | decimal | 0 | 1,547 | 1869.15 → 60654.2 |
| `TOTAL_INTEREST` | decimal | 0 | 4,393 | 294.45 → 50949.64 |
| `TOTAL_VAT` | decimal | 0 | 4,046 | 151.47 → 7812.48 |
| `NUMBER_OF_PERIOD` | int | 0 | 6 | 24 (30%) / 12 (22%) / 18 (19%) / 36 (12%) / 48 (11%) / 9 (6%) |
| `INSTALLMENT_PER_PERIOD` | decimal | 0 | 4,382 | 92.0 → 7853.63 |
| `PAID_TOTAL_OUTSTANDING` | decimal | 10 | 6,553 | 0.0 → 85008.0 |
| `PAID_TOTAL_VAT` | decimal | 10 | 6,655 | 0.0 → 5561.28 |
| `PAID_NUMBER_OF_PERIOD` | int | 10 | 30 | 0.0 → 48.0 |
| `PERIOD_DUE_DATE` | date | 94 | 350 | len ~10 |
| `LAST_REPAY_DATE` | date | 11 | 340 | len ~10 |
| `REMAINING_VAT` | decimal | 10 | 1,072 | 0.0 → 2754.72 |
| `REMAINING_PERIOD` | int | 10 | 49 | 0.0 → 48.0 |
| `NUMBER_OF_OD_INSTALLMENT` | int | 10 | 15 | 0.0 (93%) / 1.0 (2%) / 2.0 (1%) / 13.0 (0%) / 11.0 (0%) / 14.0 (0%) / 12.0 (0%) / 6.0 (0%) |
| `OD_AMOUNT` | decimal | 10 | 1,072 | 0.0 → 42108.0 |
| `PENALTY_AMT` | decimal | 100 | 0 |  |
| `COLLECT_AMT` | decimal | 10 | 23 | -200.0 → 600.0 |
| `TOTAL_FOLLOW_UP_AMOUNT` | decimal | 10 | 4,866 | 124.25 → 46067.0 |
| `IS_FIRST_DUE` | bit | 10 | 2 | False (99%) / True (1%) |
| `IS_LAST_DUE` | bit | 10 | 2 | False (76%) / True (24%) |
| `CUSTOMER_ID` | int | 0 | 20,000 | 63025 → 94790 |
| `CUSTOMER_BIRTH_DATE` 🔒 | date | 0 | 9,487 | len ~10 |
| `CUSTOMER_PHONE_NUM` 🔒 | varchar(100) | 0 | 19,943 | mobile 100% · digits_only 100% · len ~10 |
| `CUSTOMER_NAME` 🔒 | nvarchar(1000) | 0 | 19,941 | thai 100% · len ~16 |
| `GENDER` | nvarchar(50) | 0 | 2 | หญิง (59%) / ชาย (41%) |
| `AGE` | int | 0 | 41 | 20 → 60 |
| `BIRTH_DATE` 🔒 | date | 0 | 9,487 | len ~10 |
| `OCCUPATION_ID` | nvarchar(100) | 0 | 35 | digits_only 100% · len ~1 |
| `OCCUPATION_DESC` | nvarchar(800) | 0 | 3,523 | thai 94% · len ~10 |
| `MARITAL_STATUS` | nvarchar(100) | 0 | 6 | โสด (73%) / สมรส (21%) / สมรสไม่จดทะเบียน (5%) / หย่า (1%) / หม้าย (0%) / แยกกันอยู่ (0%) |
| `INCOME` | decimal | 0 | 770 | 1.0 → 3000000.0 |
| `GUARANTOR_NAME` 🔒 | nvarchar(1000) | 100 | 0 |  |
| `CREATE_DATE` | datetime2 | 0 | 2 | 2026-09-15 15:09:31 → 2026-09-30 14:49:22 |
| `MODIFY_DATE` | datetime2 | 0 | 1 | 2026-11-17 23:11:02 → 2026-11-17 23:11:02 |
| `CONTRACT_STATUS_RAW` | varchar(10) | 0 | 3 | ACT (74%) / CLS (26%) / TEM (0%) |
| `CREDIT_SCORING` | decimal | 0 | 1,051 | 0.0 → 70800.0 |

### `dbo.ITOS_STAGE_INVOICE`

แถว ~1,414,385 · PK `CONTRACT_NUMBER, DUE_DATE` · ตัวอย่าง 20,000 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `CONTRACT_NUMBER` 🔑 | varchar(50) | 0 | 1,939 | len ~14 |
| `DUE_DATE` 🔑 | date | 0 | 153 | len ~10 |
| `INVOICE_NUMBER` | varchar(50) | 0 | 20,000 | digits_only 100% · len ~14 |
| `INVOICE_DATE` | date | 0 | 131 | len ~10 |
| `CACHE_MODIFY_DATE` | datetime2 | 0 | 1 | 2026-11-17 23:04:57 → 2026-11-17 23:04:57 |

### `dbo.ITOS_STAGE_PRODUCT_ASSET`

แถว ~401,696 · PK `CONTRACT_NUMBER` · ตัวอย่าง 20,000 แถว (first rows (unordered))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `CONTRACT_NUMBER` 🔑 | varchar(50) | 0 | 20,000 | len ~14 |
| `PRODUCT_NAME` 🔒 | nvarchar(500) | 0 | 136 | len ~18 |
| `PRODUCT_MODEL` | nvarchar(500) | 0 | 376 | len ~41 |
| `PRODUCT_SERIAL_NO` 🔒 | varchar(200) | 0 | 19,068 | digits_only 9% · len ~11 |
| `ASSET_ASOFDATE` | datetime2 | 0 | 1 | 2026-08-20 00:00:00 → 2026-08-20 00:00:00 |
| `SOURCE_ASSET_ID` | int | 0 | 20,000 | 41361004 → 41639034 |
| `CREATE_DATE` | datetime2 | 0 | 1 | 2026-11-17 23:11:37 → 2026-11-17 23:11:37 |
| `MODIFY_DATE` | datetime2 | 100 | 0 |  |

## ตารางทั้งหมด (เรียงตามจำนวนแถว)

ตารางที่ไม่ได้ profile ดูคอลัมน์ได้ที่ `_data/columns.csv` · index ที่ `_data/indexes.csv` · ชื่อขึ้นต้น backup / tmp / test / log มักเป็นของชั่วคราว

| ตาราง | ชนิด | แถว | คอลัมน์ | PK |
|---|---|--:|--:|---|
| `dbo.ITOS_EOM_INSTALLMENT_WORK` | TABLE | 8,882,067 | 18 | CONTRACT_NUMBER, PERIOD |
| `dbo.ITOS_STAGE_CASH_INSTALLMENT_DETAIL_CACHE` | TABLE | 8,175,297 | 21 | InsD_Id |
| `dbo.IFRS9_EAD_STAGING` | TABLE | 5,163,171 | 14 |  |
| `dbo.ITOS_STAGE_REPAY_DATE` | TABLE | 2,109,815 | 4 | CONTRACT_NUMBER, PERIOD_NO |
| `dbo.IFRS9_LGD_STAGING` | TABLE | 1,618,470 | 24 |  |
| `dbo.ITOS_STAGE_INVOICE` | TABLE | 1,414,385 | 5 | CONTRACT_NUMBER, DUE_DATE |
| `dbo.ITOS_STAGE_ADDRESS` | TABLE | 401,696 | 7 | CONTRACT_NUMBER |
| `dbo.ITOS_STAGE_CONTRACT_BASE` | TABLE | 401,696 | 45 | EXTRACT_DATE, CONTRACT_ID |
| `dbo.ITOS_STAGE_PRODUCT_ASSET` | TABLE | 401,696 | 8 | CONTRACT_NUMBER |
| `dbo.ITOS_STAGE_CASH_INSTALLMENT_CACHE` | TABLE | 377,152 | 15 | Ins_Id |
| `dbo.ITOS_STAGE_CASH_SUMMARY` | TABLE | 330,015 | 27 | CONTRACT_NUMBER |
| `dbo.ITOS_EOM_RECEIPT_WORK` | TABLE | 319,430 | 5 | CONTRACT_NUMBER, RECEIPT_DATE |
| `dbo.IFRS9_PD_STAGING` | TABLE | 292,624 | 31 |  |
| `dbo.ITOS_COLLECTION_DETAIL_SNAPSHOT` | TABLE | 218,252 | 65 | CONTRACT_ID, SNAPSHOT_DATE |
| `dbo.ITOS_COLLECTION_DETAIL_EOM` | TABLE | 181,658 | 66 | AsOfDate, CONTRACT_ID |
| `dbo.ITOS_COLLECTION_DETAIL` | TABLE | 16,742 | 65 | EXTRACT_DATE, CONTRACT_ID |
| `dbo.ITOS_COLLECTION_PORTFOLIO` | TABLE | 16,742 | 19 | EXTRACT_DATE, CONTRACT_ID |
| `dbo.ITOS_STAGE_ASSIGNMENT` | TABLE | 15,031 | 9 | CONTRACT_NUMBER |
| `dbo.CONTRACT_LIST_STAGING` | TABLE | 100 | 22 |  |
| `dbo.CASH_RECEIVE_INSTALLMENT_DETAIL` | TABLE | 0 | 69 |  |
| `dbo.CASH_RECEIVE_INSTALLMENT_EFDETAIL` | TABLE | 0 | 33 |  |
| `dbo.CASH_RECEIVE_M_PENALTY_CONFIG` | TABLE | 0 | 7 |  |
| `dbo.CASH_RECEIVE_SCHEDULE` | TABLE | 0 | 33 |  |
| `dbo.CASH_RECEIVE_STATEMENT` | TABLE | 0 | 47 |  |
| `dbo.CASH_RECEIVE_S_CONTRACT` | TABLE | 0 | 50 |  |
| `dbo.CASH_RECEIVE_TEMPLATE` | TABLE | 0 | 22 |  |
| `dbo.CASH_RECEIVE_T_ASOFMONTH_FORMULA` | TABLE | 0 | 48 |  |
| `dbo.CASH_RECEIVE_T_BillPay_Invoice` | TABLE | 0 | 24 |  |
| `dbo.CASH_RECEIVE_T_CONTRACT` | TABLE | 0 | 80 |  |
| `dbo.T_PromotionSendMailHistory` | TABLE | 0 | 7 |  |
| `dbo.CM_ASSETS_INFORMATION_PFUND` | TABLE | 0 | 27 |  |
| `dbo.T_SNAP_REPORT_SEND_BOT_PLO` | TABLE | 0 | 22 |  |
| `dbo.CASH_RECEIVE_INSTALLMENT` | TABLE | 0 | 45 |  |
| `dbo.T_Quotation` | TABLE | 0 | 19 |  |
| `dbo.T_RESCHEDULE_APP_LOG` | TABLE | 0 | 17 |  |
| `dbo.T_RESCHEDULE_TRACK` | TABLE | 0 | 19 |  |
| `dbo.T_RES_APP_LOG` | TABLE | 0 | 11 |  |
| `dbo.T_RES_COST` | TABLE | 0 | 20 |  |
| `dbo.T_RES_LOGDATA_UPDATE` | TABLE | 0 | 5 |  |
| `dbo.T_RES_OSB` | TABLE | 0 | 26 |  |
| `dbo.T_RES_OSB_DETAIL` | TABLE | 0 | 5 |  |
| `dbo.T_RES_TRACK` | TABLE | 0 | 9 |  |
| `dbo.T_RES_TRACK_DETAIL` | TABLE | 0 | 17 |  |
| `dbo.T_SMART_CARD_TMP` | TABLE | 0 | 24 |  |
| `dbo.T_SNAP_MDM_AUTO` | TABLE | 0 | 5 |  |
| `dbo.T_SNAP_REPORT_SEND_BOT_PLC` | TABLE | 0 | 45 |  |
| `dbo.T_SNAP_REPORT_SEND_BOT_PLD` | TABLE | 0 | 18 |  |
| `dbo.CASH_RECEIVE_T_COST` | TABLE | 0 | 23 |  |
| `dbo.CM_M_COMPANY` | TABLE | 0 | 31 |  |
| `dbo.CM_M_COMPANY_BRANCH` | TABLE | 0 | 34 |  |
| `dbo.COLLECTION_ORCL_M_COLLECTOR` | TABLE | 0 | 51 |  |
| `dbo.COLLECTION_ORCL_M_MASTERINFO` | TABLE | 0 | 9 |  |
| `dbo.COLLECTION_ORCL_M_NOTE` | TABLE | 0 | 10 |  |
| `dbo.COLLECTION_ORCL_M_RESULT` | TABLE | 0 | 13 |  |
| `dbo.COLLECTION_ORCL_S_COLELCTIONFEE` | TABLE | 0 | 15 |  |
| `dbo.COLLECTION_ORCL_S_COLLECTION` | TABLE | 0 | 21 |  |
| `dbo.COLLECTION_ORCL_T_NOTE` | TABLE | 0 | 109 |  |
| `dbo.COLLECTION_S_ADDRESS` | TABLE | 0 | 27 |  |
| `dbo.COLLECTION_S_COLELCTION_FEE` | TABLE | 0 | 15 |  |
| `dbo.COL_M_COLLECTOR` | TABLE | 0 | 51 |  |
| `dbo.COL_M_MASTERINFO` | TABLE | 0 | 9 |  |
| `dbo.COL_M_NOTE` | TABLE | 0 | 10 |  |
| `dbo.COL_M_RESULT` | TABLE | 0 | 13 |  |
| `dbo.COL_T_NOTE` | TABLE | 0 | 109 |  |
| `dbo.COMMON_M_ADDR_GEOGRAPHY` | TABLE | 0 | 8 |  |
| `dbo.COMMON_M_APPROVEL_TYPE` | TABLE | 0 | 4 |  |
| `dbo.COMMON_M_APPROVE_CUSTOMER` | TABLE | 0 | 5 |  |
| `dbo.COMMON_M_APPROVE_CUSTOMER_SUB_LEVEL` | TABLE | 0 | 15 |  |
| `dbo.COMMON_M_ASSETS_INFORMATION_PFUND` | TABLE | 0 | 27 |  |
| `dbo.COMMON_M_FACULTY` | TABLE | 0 | 12 |  |
| `dbo.COMMON_M_INSURE_ICARE` | TABLE | 0 | 17 |  |
| `dbo.COMMON_M_MAP_DEFAULT_FEE_ONETIME` | TABLE | 0 | 9 |  |
| `dbo.COMMON_M_MAP_DEFAULT_TRANS_CAL_EIR` | TABLE | 0 | 9 |  |
| `dbo.COMMON_M_MAP_EF_INS_RECEIVE` | TABLE | 0 | 9 |  |
| `dbo.COMMON_M_MAP_LOANPRODUCT_BOT_REPORT` | TABLE | 0 | 5 |  |
| `dbo.COMMON_M_MAP_LOANPRODUCT_CONFIG` | TABLE | 0 | 24 |  |
| `dbo.COMMON_M_MATCH_REPORT_PERSONAL_LOAN` | TABLE | 0 | 11 |  |
| `dbo.COMMON_M_OCCU_GROUP_TYPE` | TABLE | 0 | 2 |  |
| `dbo.COMMON_M_ORDER_BY_ADDRESS` | TABLE | 0 | 8 |  |
| `dbo.COMMON_M_SOURCE_INCOME` | TABLE | 0 | 3 |  |
| `dbo.COMMON_M_UNIVERSITY` | TABLE | 0 | 13 |  |
| `dbo.CR_UfundInstallment` | TABLE | 0 | 15 |  |
| `dbo.FN_R_CONTRACT` | TABLE | 0 | 69 |  |
| `dbo.HP_COMMON_BRANCH` | TABLE | 0 | 35 |  |
| `dbo.HP_COMMON_CAMPAIGN` | TABLE | 0 | 38 |  |
| `dbo.HP_COMMON_CA_STATUS_APPROVE` | TABLE | 0 | 5 |  |
| `dbo.HP_COMMON_CA_STATUS_DESC` | TABLE | 0 | 15 |  |
| `dbo.HP_COMMON_CA_STATUS_REASON` | TABLE | 0 | 19 |  |
| `dbo.HP_COMMON_COLLECTION` | TABLE | 0 | 13 |  |
| `dbo.HP_COMMON_COLLECTION_D` | TABLE | 0 | 11 |  |
| `dbo.HP_COMMON_COMPANY` | TABLE | 0 | 31 |  |
| `dbo.HP_COMMON_DISTRICT` | TABLE | 0 | 10 |  |
| `dbo.HP_COMMON_MASTER` | TABLE | 0 | 15 |  |
| `dbo.HP_COMMON_M_BANK` | TABLE | 0 | 11 |  |
| `dbo.HP_COMMON_M_BANK_BRANCH` | TABLE | 0 | 11 |  |
| `dbo.HP_COMMON_M_INSTALLMENT` | TABLE | 0 | 4 |  |
| `dbo.HP_COMMON_M_NCB_STATUS` | TABLE | 0 | 9 |  |
| `dbo.HP_COMMON_M_OCCUPATION` | TABLE | 0 | 10 |  |
| `dbo.HP_COMMON_M_RATE` | TABLE | 0 | 11 |  |
| `dbo.HP_COMMON_M_REASON` | TABLE | 0 | 9 |  |
| `dbo.HP_COMMON_M_STATUS_MAPPING` | TABLE | 0 | 16 |  |
| `dbo.HP_COMMON_PROVINCE` | TABLE | 0 | 10 |  |
| `dbo.HP_COMMON_SALARY_RANGE` | TABLE | 0 | 4 |  |
| `dbo.HP_COMMON_SUBDISTRICT` | TABLE | 0 | 12 |  |
| `dbo.HP_COMMON_SYSCONFIG` | TABLE | 0 | 13 |  |
| `dbo.HP_COMMON_TRANS_CODE` | TABLE | 0 | 41 |  |
| `dbo.INF_STATEMENT_FILE_PASSWORDS` | TABLE | 0 | 9 |  |
| `dbo.INTERFACE_CONTRACTTOKENS` | TABLE | 0 | 9 |  |
| `dbo.INTERFACE_QUOTATIONS` | TABLE | 0 | 167 |  |
| `dbo.MDM_HISTORY_ANDROID` | TABLE | 0 | 14 |  |
| `dbo.MDM_HISTORY_IOS` | TABLE | 0 | 14 |  |
| `dbo.MT_CATEGORY` | TABLE | 0 | 6 |  |
| `dbo.MT_DOWN_TYPE` | TABLE | 0 | 4 |  |
| `dbo.M_ASSET_OTHER` | TABLE | 0 | 66 |  |
| `dbo.M_ASSET_PROPERTY` | TABLE | 0 | 40 |  |
| `dbo.M_ASSET_VEHICLE` | TABLE | 0 | 60 |  |
| `dbo.M_ASSET_VEHICLE_READ` | TABLE | 0 | 50 |  |
| `dbo.M_ATTACH_FILE` | TABLE | 0 | 20 |  |
| `dbo.M_BLACKLIST` | TABLE | 0 | 22 |  |
| `dbo.M_BRAND` | TABLE | 0 | 13 |  |
| `dbo.M_BRAND_TMP` | TABLE | 0 | 13 |  |
| `dbo.M_CAMPAIGN_INSTALLMENT` | TABLE | 0 | 23 |  |
| `dbo.M_CAMPAIGN_INSTALLMENT_BRANCH` | TABLE | 0 | 4 |  |
| `dbo.M_CAMPAIGN_INSTALLMENT_LOAN_TYPE` | TABLE | 0 | 3 |  |
| `dbo.M_CAMPAIGN_INSTALLMENT_NOTI_EMAIL` | TABLE | 0 | 4 |  |
| `dbo.M_CONFIG_EGG_DOWN` | TABLE | 0 | 3 |  |
| `dbo.M_CONFIG_UPDATE_RESTRUCTURE` | TABLE | 0 | 6 |  |
| `dbo.M_CUST_ADDRESS` | TABLE | 0 | 32 |  |
| `dbo.M_CUST_ADDRESS_BK030426` | TABLE | 0 | 32 |  |
| `dbo.M_CUST_ADDRESS_READ` | TABLE | 0 | 39 |  |
| `dbo.M_CUST_ADDRESS_READ_BK030426` | TABLE | 0 | 39 |  |
| `dbo.M_CUST_BANK_BOOK` | TABLE | 0 | 7 |  |
| `dbo.M_CUST_BLACKLIST` | TABLE | 0 | 11 |  |
| `dbo.M_CUST_CREDIT_LINE` | TABLE | 0 | 23 |  |
| `dbo.M_CUST_CUSTOMER` | TABLE | 0 | 48 |  |
| `dbo.M_CUST_CUSTOMER_APPROVE` | TABLE | 0 | 14 |  |
| `dbo.M_CUST_CUSTOMER_HISTORY` | TABLE | 0 | 42 |  |
| `dbo.M_CUST_CUSTOMER_READ` | TABLE | 0 | 64 |  |
| `dbo.M_CUST_EMAIL_HISTORY` | TABLE | 0 | 6 |  |
| `dbo.M_CUST_FINANCIAL_STATEMENT` | TABLE | 0 | 24 |  |
| `dbo.M_CUST_MAPPING_EDIT_CUSTOMER` | TABLE | 0 | 6 |  |
| `dbo.M_CUST_NAME_HISTORY` | TABLE | 0 | 18 |  |
| `dbo.M_CUST_OCCUPATION` | TABLE | 0 | 47 |  |
| `dbo.M_CUST_OCCUPATION_READ` | TABLE | 0 | 46 |  |
| `dbo.M_CUST_PHONE_NO` | TABLE | 0 | 13 |  |
| `dbo.M_CUST_SHAREHOLDER` | TABLE | 0 | 16 |  |
| `dbo.M_CUST_SPOUSE` | TABLE | 0 | 20 |  |
| `dbo.M_DEALER` | TABLE | 0 | 9 |  |
| `dbo.M_DEALER_PAYMENT_INFO` | TABLE | 0 | 13 |  |
| `dbo.M_GROUP_APPROVE` | TABLE | 0 | 14 |  |
| `dbo.M_GROUP_HEAD_MARKETING` | TABLE | 0 | 12 |  |
| `dbo.M_MASTER_VENDOR` | TABLE | 0 | 7 |  |
| `dbo.M_MODEL` | TABLE | 0 | 25 |  |
| `dbo.M_MODEL_COLOR` | TABLE | 0 | 3 |  |
| `dbo.M_MODEL_RATE` | TABLE | 0 | 16 |  |
| `dbo.M_MODEL_REDBOOK` | TABLE | 0 | 10 |  |
| `dbo.M_MODEL_STORAGE` | TABLE | 0 | 3 |  |
| `dbo.M_PREFIX` | TABLE | 0 | 6 |  |
| `dbo.M_PREFIX_CUSTCODE` | TABLE | 0 | 6 |  |
| `dbo.M_PREFIX_MATCH` | TABLE | 0 | 10 |  |
| `dbo.M_PRODUCT_PROMOTION` | TABLE | 0 | 17 |  |
| `dbo.M_PROMOTION_SIM` | TABLE | 0 | 19 |  |
| `dbo.M_SALESMAN` | TABLE | 0 | 8 |  |
| `dbo.M_SELLER` | TABLE | 0 | 8 |  |
| `dbo.M_SUBMODEL` | TABLE | 0 | 14 |  |
| `dbo.M_TRANS_CODE_FRONTEND` | TABLE | 0 | 40 |  |
| `dbo.M_TRANS_CODE_RPS` | TABLE | 0 | 19 |  |
| `dbo.M_ZONE` | TABLE | 0 | 9 |  |
| `dbo.M_ZONE_AREA` | TABLE | 0 | 9 |  |
| `dbo.M_ZONE_CHECKER` | TABLE | 0 | 11 |  |
| `dbo.PAYMENT_CASH_PAYMENT_D` | TABLE | 0 | 20 |  |
| `dbo.PAYMENT_CASH_PAYMENT_H` | TABLE | 0 | 40 |  |
| `dbo.PAYMENT_R_CONT_PAYMENT_H` | TABLE | 0 | 60 |  |
| `dbo.PAYMENT_TRANS_PAYMENT_D` | TABLE | 0 | 22 |  |
| `dbo.PAYMENT_TRANS_PAYMENT_H` | TABLE | 0 | 31 |  |
| `dbo.PAYMENT_T_CONT_PAYMENT_D` | TABLE | 0 | 27 |  |
| `dbo.PAYMENT_T_CONT_PAYMENT_H` | TABLE | 0 | 60 |  |
| `dbo.R_ACC_REALIZE` | TABLE | 0 | 17 |  |
| `dbo.R_APPLICATION` | TABLE | 0 | 99 |  |
| `dbo.R_APPLICATION_LOG` | TABLE | 0 | 6 |  |
| `dbo.R_APPLICATION_TRACK` | TABLE | 0 | 23 |  |
| `dbo.R_APP_APPROVEL` | TABLE | 0 | 11 |  |
| `dbo.R_APP_APPROVEL_DETAIL` | TABLE | 0 | 14 |  |
| `dbo.R_APP_ASSET` | TABLE | 0 | 21 |  |
| `dbo.R_APP_CALL_EGG` | TABLE | 0 | 11 |  |
| `dbo.R_APP_COMMISSION` | TABLE | 0 | 34 |  |
| `dbo.R_APP_CREDIT_LIMIT` | TABLE | 0 | 16 |  |
| `dbo.R_APP_FEE_ONETIME` | TABLE | 0 | 19 |  |
| `dbo.R_APP_GUARANTOR` | TABLE | 0 | 13 |  |
| `dbo.R_APP_HP` | TABLE | 0 | 63 |  |
| `dbo.R_APP_HP_INST_DETAIL` | TABLE | 0 | 27 |  |
| `dbo.R_APP_LIABILITY` | TABLE | 0 | 14 |  |
| `dbo.R_APP_LOAN` | TABLE | 0 | 27 |  |
| `dbo.R_APP_LOAN_FEE` | TABLE | 0 | 13 |  |
| `dbo.R_APP_LOAN_RATE` | TABLE | 0 | 15 |  |
| `dbo.R_APP_LOAN_YEARLY` | TABLE | 0 | 34 |  |
| `dbo.R_APP_NCB_COMM` | TABLE | 0 | 12 |  |
| `dbo.R_APP_NCB_TUEF` | TABLE | 0 | 12 |  |
| `dbo.R_APP_PAYMENT_DETAIL` | TABLE | 0 | 18 |  |
| `dbo.R_APP_PAYMENT_HEADER` | TABLE | 0 | 43 |  |
| `dbo.R_APP_PERSONAL_DATA_PROTEC` | TABLE | 0 | 16 |  |
| `dbo.R_APP_RECEIVE_CHANNEL` | TABLE | 0 | 14 |  |
| `dbo.R_APP_RECEIVE_DOWN` | TABLE | 0 | 15 |  |
| `dbo.R_APP_RECOMMEND` | TABLE | 0 | 26 |  |
| `dbo.R_APP_SCHEDULE` | TABLE | 0 | 36 |  |
| `dbo.R_APP_SCHEDULE_DISPLAY` | TABLE | 0 | 35 |  |
| `dbo.R_APP_SCORING` | TABLE | 0 | 16 |  |
| `dbo.R_ASSIGN_CHECKER` | TABLE | 0 | 12 |  |
| `dbo.R_ASSIGN_CHECKER_JOB` | TABLE | 0 | 33 |  |
| `dbo.R_CONTRACT` | TABLE | 0 | 69 |  |
| `dbo.R_CONTRACT_READ` | TABLE | 0 | 17 |  |
| `dbo.R_CONTRACT_RELATIONS` | TABLE | 0 | 5 |  |
| `dbo.R_CONT_ASSET` | TABLE | 0 | 21 |  |
| `dbo.R_CONT_COMMISSION` | TABLE | 0 | 35 |  |
| `dbo.R_CONT_DEFAULT_CAL_EIRR` | TABLE | 0 | 16 |  |
| `dbo.R_CONT_DUTY_STAMP` | TABLE | 0 | 25 |  |
| `dbo.R_CONT_FEE_ONETIME` | TABLE | 0 | 19 |  |
| `dbo.R_CONT_GUARANTOR` | TABLE | 0 | 11 |  |
| `dbo.R_CONT_HP` | TABLE | 0 | 62 |  |
| `dbo.R_CONT_HP_INST_DETAIL` | TABLE | 0 | 27 |  |
| `dbo.R_CONT_LOAN` | TABLE | 0 | 26 |  |
| `dbo.R_CONT_LOAN_FEE` | TABLE | 0 | 14 |  |
| `dbo.R_CONT_LOAN_RATE` | TABLE | 0 | 16 |  |
| `dbo.R_CONT_LOAN_YEARLY` | TABLE | 0 | 35 |  |
| `dbo.R_CONT_PAYMENT_DETAIL` | TABLE | 0 | 18 |  |
| `dbo.R_CONT_PAYMENT_HEADER` | TABLE | 0 | 42 |  |
| `dbo.R_CONT_RECEIVE_CHANNEL` | TABLE | 0 | 15 |  |
| `dbo.R_CONT_RECOMMEND` | TABLE | 0 | 27 |  |
| `dbo.R_CONT_SCHEDULE` | TABLE | 0 | 37 |  |
| `dbo.R_CONT_SCHEDULE_DISPLAY` | TABLE | 0 | 36 |  |
| `dbo.R_CONT_SCHEDULE_TMP` | TABLE | 0 | 37 |  |
| `dbo.R_CONT_SCORING` | TABLE | 0 | 12 |  |
| `dbo.R_REPORTBOT1` | TABLE | 0 | 24 |  |
| `dbo.R_REPORTBOT2` | TABLE | 0 | 24 |  |
| `dbo.R_REPORTBOT3` | TABLE | 0 | 22 |  |
| `dbo.R_REPORTBOT4` | TABLE | 0 | 25 |  |
| `dbo.R_REPORTBOT5` | TABLE | 0 | 29 |  |
| `dbo.R_REPORTBOT6` | TABLE | 0 | 29 |  |
| `dbo.R_REPORTBOT6_SUB` | TABLE | 0 | 29 |  |
| `dbo.R_REPORTBOT7` | TABLE | 0 | 32 |  |
| `dbo.R_TRANSFER` | TABLE | 0 | 5 |  |
| `dbo.SEC_M_BRANCH` | TABLE | 0 | 15 |  |
| `dbo.SEC_M_COMPANY` | TABLE | 0 | 22 |  |
| `dbo.SEC_M_USER` | TABLE | 0 | 33 |  |
| `dbo.SEC_T_CURRENTLOGIN` | TABLE | 0 | 9 |  |
| `dbo.SEC_T_GROUPPERMISSION` | TABLE | 0 | 13 |  |
| `dbo.SEC_T_GROUPUSER` | TABLE | 0 | 5 |  |
| `dbo.SEC_User_CA` | TABLE | 0 | 4 |  |
| `dbo.TEMP_ILOAN_APPROVE_DATA` | TABLE | 0 | 11 |  |
| `dbo.T_APPLICATION_HISTORY_DATA` | TABLE | 0 | 11 |  |
| `dbo.T_CALL_API_LOG` | TABLE | 0 | 8 |  |
| `dbo.T_COLLATERAL_D` | TABLE | 0 | 22 |  |
| `dbo.T_COLLATERAL_H` | TABLE | 0 | 19 |  |
| `dbo.T_CONTRACT_LEGAL` | TABLE | 0 | 8 |  |
| `dbo.T_CONTRACT_LEGAL_DETAIL` | TABLE | 0 | 17 |  |
| `dbo.T_DATA_FROM_ITEC` | TABLE | 0 | 10 |  |
| `dbo.T_Data_Logs` | TABLE | 0 | 24 |  |
| `dbo.T_EGG_MT_BRAND` | TABLE | 0 | 6 |  |
| `dbo.T_EGG_MT_COLOR` | TABLE | 0 | 5 |  |
| `dbo.T_EGG_MT_SERIES` | TABLE | 0 | 6 |  |
| `dbo.T_EGG_Temp_History_OD` | TABLE | 0 | 30 |  |
| `dbo.T_GROUP_APPROVE` | TABLE | 0 | 10 |  |
| `dbo.T_GROUP_MARKETING` | TABLE | 0 | 9 |  |
| `dbo.T_LOG_SEND_MESSAGE` | TABLE | 0 | 9 |  |
| `dbo.T_MDM_AUTO` | TABLE | 0 | 5 |  |
| `dbo.T_MDM_AUTO_LOG` | TABLE | 0 | 13 |  |
| `dbo.T_MDM_HEADER` | TABLE | 0 | 24 |  |
| `dbo.T_MDM_HISTORY` | TABLE | 0 | 16 |  |
| `dbo.T_PURCHASE_ORDER` | TABLE | 0 | 14 |  |
| `dbo.T_SNAP_REPORT_SEND_BOT_PLI` | TABLE | 0 | 12 |  |
| `dbo.T_SNAP_REPORT_SEND_BOT_PLU` | TABLE | 0 | 15 |  |
| `dbo.T_Snap_Cust_Installment` | TABLE | 0 | 21 |  |
| `dbo.Tmp_SerialNoupdate` | TABLE | 0 | 2 |  |
| `ext_cash_receive.H_Contract` | TABLE | 0 | 87 |  |
| `ext_cash_receive.T_SnapShort_Report_OutStanding_Hp` | TABLE | 0 | 103 |  |
| `ext_collection.M_COLLECTOR` | TABLE | 0 | 50 |  |
| `ext_collection.M_MASTERINFO` | TABLE | 0 | 9 |  |
| `ext_collection.R_SNAP` | TABLE | 0 | 48 |  |
| `ext_collection.S_ASSET` | TABLE | 0 | 44 |  |
| `ext_collection.S_CONTRACT` | TABLE | 0 | 71 |  |
| `ext_collection.S_CUSTOMER` | TABLE | 0 | 67 |  |
| `ext_collection.S_CUSTTEL` | TABLE | 0 | 13 |  |
| `ext_collection.S_OUTSTANDING` | TABLE | 0 | 48 |  |
| `ext_collection.S_PMTSCHDLE` | TABLE | 0 | 16 |  |
| `dbo.CASH_RECEIVE_H_INSTALLMENTEF` | TABLE | 0 | 26 |  |
| `ext_collection.T_JOBTRANS` | TABLE | 0 | 61 |  |
| `dbo.CASH_RECEIVE_T_COSTDETAILS` | TABLE | 0 | 18 |  |
| `dbo.CASH_RECEIVE_T_COST_DETAILS` | TABLE | 0 | 18 |  |
| `dbo.CASH_RECEIVE_T_INDIRECTFEE` | TABLE | 0 | 17 |  |
| `dbo.CASH_RECEIVE_T_INVOICE` | TABLE | 0 | 25 |  |
| `dbo.CASH_RECEIVE_T_INVOICE_DETAILS` | TABLE | 0 | 14 |  |
| `dbo.CASH_RECEIVE_T_REALIZE` | TABLE | 0 | 44 |  |
| `dbo.CASH_RECEIVE_T_REALIZEINDIRECTFEE` | TABLE | 0 | 31 |  |
| `dbo.CASH_RECEIVE_T_RECEIPT` | TABLE | 0 | 56 |  |
| `dbo.CASH_RECEIVE_T_RECEIPTDETAILS` | TABLE | 0 | 23 |  |
| `dbo.CASH_RECEIVE_T_SNAPSHORT_BALANCEEFASOFMONTH` | TABLE | 0 | 13 |  |
| `dbo.CASH_RECEIVE_T_SNAPSHORT_PENALTY` | TABLE | 0 | 4 |  |
| `dbo.CASH_RECEIVE_T_SNAP_PENALTY_ASOFMONTH` | TABLE | 0 | 9 |  |
| `dbo.CASH_RECEIVE_T_STATEMENTHEADER` | TABLE | 0 | 22 |  |
| `dbo.CASH_RECEIVE_T_WAVE_FINANCECIAL` | TABLE | 0 | 16 |  |
| … อีก 16 ตาราง (แถวน้อย) | | | | ดู `tables.csv` |

[[DB Catalog]] · [[ITOS - Query Guide]] · [[ITOS - Lookups]]
