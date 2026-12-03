# K2 - Schema Reference

> **สร้างอัตโนมัติ** จาก `_data/` ในโฟลเดอร์นี้ · snapshot 2026-11-18 · profile 2026-11-18
> สร้างใหม่: `python scripts/dbdoc/catalog.py --db k2` → `profile.py --db k2` → `render_md.py` · **วิธี query / join / ข้อควรระวัง → [[K2 - Query Guide]]**

| | |
|---|---|
| ฐาน | K2 · UFUND legacy (HPCOM7) |
| Engine | mssql · Microsoft SQL Server 2017 (RTM-GDR) (KB5046857) - 14.0.2070.1 (X64)  |
| เข้าถึง | `scripts/db.py` profile `k2` · database `HPCOM7` |
| ขนาด | 545 ตาราง · 166 view · 12,909 คอลัมน์ · 16 FK · แถวรวม ~529,800,446 |
| Profile | 22 ตารางสำคัญ (ตัวอย่างแถวล่าสุด ≤ 20,000) · lookup 118 ตาราง → [[K2 - Lookups]] |

**อ่านตารางคอลัมน์**: `null%` = % แถวในตัวอย่างที่ว่าง (NULL / '') · `distinct` = ค่าไม่ซ้ำในตัวอย่าง · ค่า = ค่าที่พบบ่อย (รหัส/สถานะ) หรือช่วง min → max หรือรูปแบบ (mobile / id13 / email / thai / masked = % ของค่าที่ไม่ว่าง) · 🔒 = ข้อมูลส่วนบุคคล (ไม่เก็บค่า)

## ตารางสำคัญ

### `dbo.PERSON`

แถว ~411,879 · PK `PERSON_ID` · ตัวอย่าง 8,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `PERSON_ID` 🔑 | int | 0 | 8,000 | 226 → 411338 |
| `APP_ID` | int | 0 | 8,000 | 100225 → 517355 |
| `PRODUCT_ID` | int | 86 | 1,133 | 134274.0 → 311926.0 |
| `CIF_PERSON_ID` | int | 100 | 0 |  |
| `JURISTIC_ID` | int | 100 | 0 |  |
| `FLAG_GUARANTOR` 🔒 | int | 99 | 1 | 1.0 → 1.0 |
| `PREFIX` 🔒 | nvarchar(3) | 0 | 4 | digits_only 100% · len ~1 |
| `PREFIX_OTHER` 🔒 | nvarchar(30) | 100 | 7 | thai 100% · len ~11 |
| `FIRST_NAME` 🔒 | nvarchar(100) | 0 | 4,919 | thai 100% · len ~7 |
| `LAST_NAME` 🔒 | nvarchar(100) | 0 | 7,281 | thai 100% · len ~8 |
| `CARD_CODE` | nvarchar(2) | 6 | 1 | 1 (100%) |
| `TAX_ID` 🔒 | nvarchar(13) | 0 | 7,944 | id13 100% · digits_only 100% · len ~13 |
| `STUDENT_ID` | nvarchar(20) | 14 | 6,813 | id13 9% · digits_only 90% · len ~10 |
| `BIRTHDAY` 🔒 | date | 0 | 3,694 | len ~10 |
| `AGE` | nvarchar(3) | 0 | 46 | digits_only 100% · len ~2 |
| `CUSTOMER_TYPE` | nvarchar(3) | 100 | 0 |  |
| `SEX` | nvarchar(3) | 14 | 2 | 2 (71%) / 1 (29%) |
| `IDCARD_REGIS_DATE` 🔒 | date | 100 | 17 | len ~10 |
| `IDCARD_EXPIRE_DATE` 🔒 | date | 100 | 17 | len ~10 |
| `IDCARD_REGIS_BY` 🔒 | nvarchar(40) | 100 | 0 |  |
| `NATIONALITY_CODE` | nvarchar(4) | 0 | 1 | 1 (100%) |
| `CITIZEN_CODE` 🔒 | nvarchar(4) | 100 | 0 |  |
| `MARITAL_STATUS` | nvarchar(2) | 10 | 5 | 1 (98%) / 2 (2%) / 3 (0%) / 5 (0%) / 6 (0%) |
| `NUMBER_CHILDREN` | int | 100 | 0 |  |
| `STUDY_CHILD` | int | 100 | 0 |  |
| `PHONE` 🔒 | nvarchar(12) | 0 | 7,955 | mobile 100% · digits_only 100% · len ~10 |
| `EMAIL` 🔒 | nvarchar(50) | 0 | 7,956 | email 100% · len ~23 |
| `LINEID` 🔒 | nvarchar(50) | 0 | 7,758 | mobile 28% · digits_only 27% · len ~10 |
| `FACEBOOK` | nvarchar(150) | 11 | 6,853 | thai 19% · len ~14 |
| `OCCUPATION_CODE` | nvarchar(3) | 10 | 19 | 1 (96%) / 5 (2%) / 38 (0%) / 41 (0%) / 3 (0%) / 2 (0%) / 37 (0%) / 19 (0%) |
| `OCCUPATION_CODE_OTHER` | nvarchar | 100 | 0 |  |
| `UNIVERSITY_PROVINCE` | int | 24 | 74 |  |
| `UNIVERSITY_DISTRICT` | int | 82 | 38 | 1001.0 → 1050.0 |
| `UNIVERSITY_NAME` 🔒 | int | 14 | 535 | 0.0 → 1127.0 |
| `UNIVERSITY_OTHER` | nvarchar | 100 | 0 |  |
| `CAMPUS_NAME` 🔒 | int | 100 | 0 |  |
| `FACULTY_NAME` 🔒 | int | 14 | 1,972 | 0.0 → 38697.0 |
| `FACULTY_OTHER` | nvarchar | 100 | 0 |  |
| `SUBJECT` | int | 100 | 0 |  |
| `LEVEL_TYPE` | nvarchar(20) | 11 | 11 | ปริญญาตรี (87%) / เทียบเท่าปริญญาตรี (8%) / ปริญญาโท (1%) / 1 (1%) / 6 (1%) / 5 (1%) / 7 (1%) / ปริญญาเอก (0%) |
| `U_LEVEL` | int | 14 | 8 | 1.0 (31%) / 2.0 (26%) / 3.0 (23%) / 4.0 (18%) / 5.0 (2%) / 6.0 (0%) / 7.0 (0%) / 8.0 (0%) |
| `LOAN_KYS` | nvarchar(20) | 14 | 2 | Yes (52%) / No (48%) |
| `OFFICE_NAME` 🔒 | nvarchar(150) | 96 | 287 | thai 87% · len ~21 |
| `BUSINESS_TYPE` | nvarchar(60) | 100 | 0 |  |
| `OFFICE_POSITION` | nvarchar(10) | 100 | 0 |  |
| `OFFICE_LEVEL` | nvarchar(10) | 100 | 0 |  |
| `OFFICE_YEAR` | int | 86 | 28 | 0.0 → 40.0 |
| `OFFICE_MONTH` | int | 86 | 12 | 9.0 (76%) / 0.0 (5%) / 5.0 (4%) / 4.0 (3%) / 6.0 (3%) / 3.0 (3%) / 2.0 (2%) / 1.0 (2%) |
| `OFFICE_PHONE` 🔒 | nvarchar(15) | 96 | 272 | mobile 48% · digits_only 88% · len ~9 |
| `OFFICE_PHONE_EXTEN` 🔒 | nvarchar(15) | 100 | 0 |  |
| `INCOME_TYPE` | nvarchar(50) | 100 | 0 |  |
| `MAIN_INCOME` | float | 0 | 163 | 0.0 → 200000.0 |
| `EXPENSE` | float | 100 | 0 |  |
| `OTHER_INCOME` | float | 99 | 22 | 0.0 → 90000.0 |
| `SOURCE_INCOME` | nvarchar(100) | 100 | 0 |  |
| `SOURCE_OTHER_INCOME` | nvarchar(100) | 100 | 0 |  |
| `SPOUSE_TITLE` | nvarchar(3) | 100 | 0 |  |
| `SPOUSE_FIRSTNAME` 🔒 | nvarchar(100) | 100 | 0 |  |
| `SPOUSE_LASTNAME` 🔒 | nvarchar(100) | 100 | 0 |  |
| `SPOUSE_OCCUPATION` | nvarchar(3) | 100 | 0 |  |
| `SPOUSE_OFFICE_NAME` 🔒 | nvarchar(60) | 100 | 0 |  |
| `SPOUSE_BUSINESS_SIZE` | nvarchar(10) | 100 | 0 |  |
| `SPOUSE_OFFICE_POSITION` | nvarchar(50) | 100 | 0 |  |
| `SPOUSE_OFFICE_LEVEL` | nvarchar(10) | 100 | 0 |  |
| `SPOUSE_OFFICE_YEAR` | int | 100 | 0 |  |
| `SPOUSE_MAIN_INCOME` | float | 100 | 0 |  |
| `SPOUSE_EXPENSE` | float | 100 | 0 |  |
| `SPOUSE_OTHER_INCOME` | float | 100 | 0 |  |
| `S_SOURCE_OTHER_INCOME` | nvarchar(60) | 100 | 0 |  |
| `RELATION_REFERENCE` | nvarchar(3) | 15 | 5 | 1 (84%) / 2 (10%) / 3 (4%) / 5 (2%) / 4 (0%) |
| `RELATION_REF_DES` | nvarchar(100) | 15 | 5 | บิดา / มารดา (84%) / ญาติ (10%) / เพื่อน (4%) / พี่/น้อง (2%) / ครูที่ปรึกษา (0%) |
| `REF_TAX_ID` 🔒 | nvarchar(13) | 25 | 5,982 | id13 100% · digits_only 100% · len ~13 |
| `REF_TITLE` | nvarchar(50) | 14 | 4 | 3 (36%) / 2 (35%) / 1 (27%) / 4 (2%) |
| `REF_TITLE_OTHER` | nvarchar(30) | 99 | 37 | thai 96% · len ~7 |
| `REF_FIRSTNAME` 🔒 | nvarchar(100) | 15 | 4,134 | thai 100% · len ~6 |
| `REF_LASTNAME` 🔒 | nvarchar(100) | 15 | 6,282 | thai 100% · len ~8 |
| `REF_BIRTHDAY` 🔒 | date | 33 | 4,080 | len ~10 |
| `REF_AGE` | nvarchar(3) | 15 | 66 | digits_only 100% · len ~2 |
| `REF_OCCUPATION` | nvarchar | 72 | 23 | 41 (62%) / 5 (12%) / 0 (11%) / 2 (7%) / 38 (2%) / 40 (2%) / 37 (1%) / 1 (1%) |
| `REF_OFFICE_NAME` 🔒 | nvarchar(60) | 100 | 0 |  |
| `REF_BUSINESS_SIZE` | nvarchar(10) | 100 | 0 |  |
| `REF_OFFICE_POSITION` | nvarchar(50) | 100 | 0 |  |
| `REF_OFFICE_LEVEL` | nvarchar(10) | 100 | 0 |  |
| `REF_OFFICE_YEAR` | int | 100 | 0 |  |
| `REF_MAIN_INCOME` | float | 100 | 0 |  |
| `REF_EXPENSE` | float | 100 | 0 |  |
| `REF_OTHER_INCOME` | float | 100 | 0 |  |
| `REF_SOURCE_OTHER_INCOME` | nvarchar(60) | 100 | 0 |  |
| `REF_PHONE` 🔒 | nvarchar(12) | 15 | 6,763 | mobile 100% · digits_only 100% · len ~10 |
| `REF_EMAIL` 🔒 | nvarchar(50) | 100 | 0 |  |
| `REF_LINEID` 🔒 | nvarchar(50) | 100 | 0 |  |
| `REF_FACEBOOK` | nvarchar(50) | 100 | 0 |  |
| `CARD_CODE_FILE` 🔒 | nvarchar | 86 | 911 | len ~100 |
| `STUDENT_CARD_FILE` 🔒 | nvarchar | 100 | 0 |  |
| `FACE_PERSON` | nvarchar | 86 | 914 | len ~100 |
| `CONSENT_FILE` 🔒 | nvarchar | 100 | 0 |  |
| `STATEMENT_FILE` 🔒 | nvarchar | 96 | 127 | masked 7% · len ~78 |
| `BANK_STATE_FILE` 🔒 | nvarchar | 86 | 1,021 | len ~100 |
| `SLIP_FILE` 🔒 | nvarchar | 100 | 0 |  |
| `ADR_MAP` | nvarchar | 73 | 2,095 | email 15% · thai 31% · len ~62 |
| `DS_FILE` 🔒 | nvarchar | 0 | 7,991 | digits_only 100% · len ~6 |
| `DS_IMAGE` 🔒 | nvarchar | 100 | 0 |  |
| `DS_PDPA` | nvarchar | 0 | 7,975 | digits_only 100% · len ~6 |
| `DS_MKR` | nvarchar | 0 | 7,991 | digits_only 100% · len ~6 |
| `DS_GUAR` | nvarchar | 13 | 6,940 | digits_only 100% · len ~6 |
| `CONFIRM_INFOR` | nchar(10) | 0 | 2 | <collectio (100%) / 0 (0%) |
| `CONFIRM_PDPA` | nchar(10) | 0 | 2 | <collectio (100%) / 0 (0%) |
| `CREATE_DATE` | datetime | 0 | 7,981 | 2020-08-23 13:17:23 → 2026-10-29 16:05:18 |
| `UPDATE_DATE` | datetime | 70 | 2,432 | 2020-08-24 14:30:35 → 2026-10-29 16:14:30 |
| `NAME_MAKE` 🔒 | nvarchar(200) | 0 | 651 | digits_only 99% · len ~5 |
| `PHONE_SECOND` 🔒 | nvarchar(12) | 100 | 11 | mobile 64% · digits_only 71% · len ~7 |
| `REF_PHONE_SECOND` 🔒 | nvarchar(12) | 100 | 5 | mobile 80% · digits_only 100% · len ~10 |
| `Disease_ID` | int | 53 | 7 | 1.0 (96%) / 9.0 (3%) / 5.0 (0%) / 2.0 (0%) / 6.0 (0%) / 0.0 (0%) / 4.0 (0%) |
| `Narcotic_ID` | int | 53 | 3 | 1.0 (100%) / 0.0 (0%) / 2.0 (0%) |
| `Acknowledge_ID` | int | 56 | 15 | 1.0 (28%) / 13.0 (25%) / 14.0 (13%) / 9.0 (13%) / 4.0 (4%) / 5.0 (3%) / 6.0 (3%) / 2.0 (3%) |
| `PREFIX_ENG` 🔒 | nvarchar(3) | 100 | 2 | digits_only 100% · len ~1 |
| `FIRST_NAME_ENG` 🔒 | nvarchar(100) | 100 | 16 | len ~8 |
| `LAST_NAME_ENG` 🔒 | nvarchar(100) | 100 | 16 | len ~9 |
| `OCCUPATION_TYPE_CODE` | nvarchar(3) | 100 | 7 | 37 (41%) / 30 (18%) / 34 (18%) / 21 (6%) / 33 (6%) / 22 (6%) / 9 (6%) |
| `BUSINESSTYPE_CODE` | nvarchar(3) | 100 | 11 | 115 (24%) / 6 (12%) / 106 (12%) / 82 (12%) / 57 (6%) / 97 (6%) / 94 (6%) / 69 (6%) |
| `AMOUNT_INCOME` | float | 86 | 71 | 1100.0 → 200000.0 |
| `CARD_CODE_FILE_SECOND` 🔒 | nvarchar | 100 | 0 |  |
| `STUDENT_CARD_FILE_SECOND` 🔒 | nvarchar | 100 | 0 |  |
| `FACE_PERSON_SECOND` | nvarchar | 86 | 1 | <file><name>scnull</name><content>scnull</content></file> (100%) |
| `STATEMENT_FILE_SECOND` 🔒 | nvarchar | 96 | 49 | len ~67 |
| `STATEMENT_FILE_THIRD` 🔒 | nvarchar | 96 | 30 | len ~64 |
| `BANK_STATE_FILE_SECOND` 🔒 | nvarchar | 86 | 328 | len ~71 |
| `BANK_STATE_FILE_THIRD` 🔒 | nvarchar | 86 | 179 | len ~64 |
| `BANK_STATE_FILE_FOURTH` 🔒 | nvarchar | 86 | 85 | len ~60 |
| `APPROVE_CUSTOMER` | nvarchar(20) | 86 | 5 | 2 (76%) / 10 (21%) / 7 (2%) / 9 (0%) / 1 (0%) |
| `FINANCIAL_AMOUNT` | float | 86 | 345 | 0.0 → 56900.0 |
| `FINANCIAL_AMOUNT_TRUE` | float | 86 | 400 | 0.0 → 70000.0 |
| `CREDIT_CARD` | nvarchar(20) | 100 | 0 |  |
| `INSTITUTION_BANK` | nvarchar(20) | 100 | 0 |  |
| `INSTITUTION_BANK_AMOUNT` | nvarchar(12) | 100 | 0 |  |
| `TYPE_LOAN_HP` | int | 74 | 1 | 1.0 (100%) |
| `Balloon_Type` | int | 86 | 1 | 1.0 (100%) |
| `TRADE_IN_TYPE` | int | 86 | 2 | 2.0 (95%) / 1.0 (5%) |
| `REF_PHONE_WORK` 🔒 | nvarchar(12) | 100 | 0 |  |
| `RELATION_REFERENCE_2` | nvarchar(3) | 96 | 4 | 1 (73%) / 2 (11%) / 5 (9%) / 3 (6%) |
| `RELATION_REF_DES_2` | nvarchar(100) | 96 | 4 | บิดา / มารดา (73%) / ญาติ (11%) / พี่/น้อง (10%) / เพื่อน (6%) |
| `REF_TAX_ID_2` | nvarchar(13) | 97 | 265 | id13 98% · digits_only 98% · len ~13 |
| `REF_TITLE_2` | nvarchar(50) | 95 | 4 | 3 (36%) / 1 (34%) / 2 (26%) / 4 (4%) |
| `REF_TITLE_OTHER_2` | nvarchar(30) | 100 | 3 | - (33%) / ร.ต.อ. (33%) / สุนันทา รักษา (33%) |
| `REF_FIRSTNAME_2` 🔒 | nvarchar(100) | 96 | 277 | thai 100% · len ~7 |
| `REF_LASTNAME_2` 🔒 | nvarchar(100) | 96 | 293 | thai 100% · len ~8 |
| `REF_BIRTHDAY_2` 🔒 | date | 96 | 300 | len ~10 |
| `REF_AGE_2` | nvarchar(3) | 95 | 56 | digits_only 100% · len ~2 |
| `REF_OCCUPATION_2` | nvarchar | 96 | 18 | 41 (53%) / 0 (15%) / 5 (13%) / 2 (8%) / 1 (6%) / 40 (1%) / 38 (1%) / 30 (0%) |
| `REF_PHONE_2` 🔒 | nvarchar(12) | 96 | 286 | mobile 98% · digits_only 99% · len ~10 |
| `REF_PHONE_SECCOND_2` 🔒 | nvarchar(12) | 99 | 45 | mobile 62% · digits_only 64% · len ~7 |
| `DOWN_TYPE` | int | 86 | 2 | 1.0 (94%) / 2.0 (6%) |
| `SOURCE_INCOME_ID` | int | 11 | 2 | 1.0 (99%) / 2.0 (1%) |
| `REF1_SOURCE_INCOME_ID` | int | 15 | 2 | 1.0 (99%) / 2.0 (1%) |
| `REF2_SOURCE_INCOME_ID` | int | 96 | 2 | 1.0 (98%) / 2.0 (2%) |
| `PAY_DAY` | int | 97 | 19 | 1.0 → 31.0 |
| `BANK_NAME` 🔒 | nvarchar(100) | 97 | 9 | thai 100% · len ~14 |
| `ABBV` | nvarchar(50) | 97 | 9 | KBANK (28%) / SCB (24%) / KTB (22%) / BBL (15%) / GSB (4%) / BAY (3%) / TTB (3%) / BAAC (1%) |
| `INSTALLMENT_HOME` | decimal | 97 | 22 | 0.0 → 11000.0 |
| `INSTALLMENT_CAR` | decimal | 97 | 39 | 0.0 → 20000.0 |
| `CREDIT_CARD_LIMIT` | decimal | 97 | 14 | 0.0 (93%) / 3000.0 (1%) / 1000.0 (1%) / 10000.0 (1%) / 20000.0 (1%) / 2700.0 (0%) / 4000.0 (0%) / 8000.0 (0%) |
| `INSTALLMENT_ETC` | decimal | 97 | 16 | 0.0 → 10000.0 |
| `UFUND_ACKNOWLEGDE_ID` | int | 97 | 11 | 14.0 (65%) / 5.0 (16%) / 1.0 (8%) / 13.0 (3%) / 9.0 (2%) / 4.0 (2%) / 8.0 (1%) / 12.0 (1%) |
| `SALARY_RANGE_MIN` | decimal | 100 | 3 | 20000.0 (33%) / 10000.0 (33%) / 15000.0 (33%) |
| `SALARY_RANGE_MAX` | decimal | 100 | 3 | 29999.99 (33%) / 11999.99 (33%) / 19999.99 (33%) |
| `PASSWORD` | nvarchar(50) | – | – | (ไม่ได้ profile) |
| `CONSENT_FILE_PATH` 🔒 | nvarchar | 97 | 272 | len ~38 |
| `BANK_STATEMENT_FILE_PATH` 🔒 | nvarchar | 97 | 272 | masked 16% · len ~56 |
| `BANK_STATEMENT_FILE_PATH_2` 🔒 | nvarchar | 99 | 112 | masked 12% · len ~47 |
| `BANK_STATEMENT_FILE_PATH_3` 🔒 | nvarchar | 99 | 85 | masked 15% · len ~45 |
| `BANK_STATEMENT_FILE_PATH_4` 🔒 | nvarchar | 99 | 83 | masked 14% · len ~44 |
| `BANK_STATEMENT_FILE_PATH_5` 🔒 | nvarchar | 99 | 82 | masked 15% · len ~44 |
| `BANK_STATEMENT_FILE_PATH_6` 🔒 | nvarchar | 99 | 82 | masked 15% · len ~44 |
| `PAY_SLIP_TYPE` | nvarchar(50) | 97 | 2 | Bank Statement (95%) / Pay-in Slip (5%) |
| `NO_CHILDREN` | int | 97 | 6 | 0.0 (56%) / 1.0 (21%) / 2.0 (19%) / 3.0 (3%) / 4.0 (1%) / 5.0 (0%) |
| `AMOUNTS_PAY_IN_SLIP` | decimal | 100 | 20 | 7700.0 → 34570.0 |
| `APR_CUST_SUB_LEVEL` | int | 97 | 6 | 3.0 (46%) / 6.0 (33%) / 2.0 (13%) / 1.0 (7%) / 4.0 (0%) / 7.0 (0%) |
| `CARD_CODE_FILE_PATH` 🔒 | varchar(2000) | 86 | 1,083 | len ~80 |
| `STUDENT_CARD_FILE_PATH` 🔒 | varchar(2000) | 100 | 0 |  |
| `FACE_PERSON_PATH` 🔒 | varchar(2000) | 86 | 1,083 | len ~77 |
| `STATEMENT_FILE_PATH` 🔒 | varchar(2000) | 98 | 147 | masked 14% · len ~99 |
| `BANK_STATE_FILE_PATH` 🔒 | varchar(2000) | 86 | 1,081 | len ~83 |
| `FACE_PERSON_SECOND_PATH` 🔒 | varchar(2000) | 100 | 0 |  |
| `STATEMENT_FILE_SECOND_PATH` 🔒 | varchar(2000) | 99 | 68 | masked 13% · len ~97 |
| `STATEMENT_FILE_THIRD_PATH` 🔒 | varchar(2000) | 99 | 49 | masked 16% · len ~93 |
| `BANK_STATE_FILE_SECOND_PATH` 🔒 | varchar(2000) | 96 | 343 | len ~90 |
| `BANK_STATE_FILE_THIRD_PATH` 🔒 | varchar(2000) | 98 | 186 | len ~89 |
| `BANK_STATE_FILE_FOURTH_PATH` 🔒 | varchar(2000) | 99 | 88 | len ~89 |
| `MEDIA_ADJUSTED` | int | 0 | 1 | 1 (100%) |
| `TYPE_APPROVAL_ID` | int | 100 | 0 |  |

### `dbo.ADDRESS`

แถว ~410,357 · PK `ADDRESS_ID` · ตัวอย่าง 8,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ADDRESS_ID` 🔑 🔒 | int | 0 | 8,000 |  |
| `PERSON_ID` | int | 0 | 8,000 | 655 → 410064 |
| `CIF_PERSON_ID` | int | 100 | 0 |  |
| `JURISTIC_ID` | int | 100 | 0 |  |
| `QUOTATION_ID` | int | 100 | 27 | 632706.0 → 703128.0 |
| `A1_MASTER` | int | 0 | 1 | 1 (100%) |
| `A1_COPY` | int | 0 | 1 | 1.0 (100%) |
| `A1_NO` | nvarchar(20) | 0 | 3,059 | digits_only 58% · len ~4 |
| `A1_MOI` | nvarchar(20) | 13 | 108 | digits_only 95% · len ~1 |
| `A1_VILLAGE` | nvarchar(100) | 56 | 2,288 | thai 70% · len ~7 |
| `A1_BUILDING` | nvarchar(50) | 76 | 105 | len ~1 |
| `A1_FLOOR` | nvarchar(5) | 76 | 30 | digits_only 7% · len ~1 |
| `A1_ROOM_NO` | nvarchar(15) | 77 | 118 | len ~1 |
| `A1_SOI` 🔒 | nvarchar(50) | 65 | 1,087 | digits_only 10% · thai 38% · len ~5 |
| `A1_ROAD` 🔒 | nvarchar(50) | 64 | 980 | thai 55% · len ~6 |
| `A1_PROVINCE` | nvarchar(3) | 0 | 77 | digits_only 100% · len ~2 |
| `A1_DISTRICT` | int | 0 | 898 | 1001 → 9613 |
| `A1_SUBDISTRICT` | int | 0 | 4,012 | 100102.0 → 961301.0 |
| `A1_POSTALCODE` | int | 0 | 933 | 10100 → 96220 |
| `A1_OWNER_TYPE` | int | 0 | 16 | 1.0 → 16.0 |
| `A1_LIVEING_TIME` | nvarchar(10) | 50 | 225 | digits_only 55% · thai 42% · len ~3 |
| `A1_PHONE` 🔒 | nvarchar(15) | 74 | 690 | mobile 30% · digits_only 33% · len ~4 |
| `A1_LATITUDE` 🔒 | nvarchar(200) | 100 | 0 |  |
| `A1_LONGITUDE` 🔒 | nvarchar(200) | 100 | 0 |  |
| `A2_MASTER` | int | 0 | 1 | 2 (100%) |
| `A2_COPY` | int | 95 | 1 | 1.0 (100%) |
| `A2_NO` | nvarchar(20) | 0 | 4,100 | digits_only 47% · len ~4 |
| `A2_MOI` | nvarchar(20) | 24 | 114 | digits_only 91% · len ~1 |
| `A2_VILLAGE` | nvarchar(100) | 55 | 2,473 | thai 70% · len ~9 |
| `A2_BUILDING` | nvarchar(50) | 67 | 963 | thai 31% · len ~5 |
| `A2_FLOOR` | nvarchar(5) | 67 | 60 | digits_only 46% · len ~1 |
| `A2_ROOM_NO` | nvarchar(15) | 66 | 718 | digits_only 39% · len ~2 |
| `A2_SOI` 🔒 | nvarchar(50) | 58 | 1,683 | digits_only 12% · thai 51% · len ~6 |
| `A2_ROAD` 🔒 | nvarchar(50) | 58 | 1,201 | thai 66% · len ~7 |
| `A2_PROVINCE` | nvarchar(3) | 0 | 77 | digits_only 100% · len ~2 |
| `A2_DISTRICT` | int | 0 | 846 | 1001 → 9612 |
| `A2_SUBDISTRICT` | int | 0 | 3,123 | 100102 → 961201 |
| `A2_POSTALCODE` | int | 0 | 871 | 10100 → 96220 |
| `A2_OWNER_TYPE` | int | 0 | 16 | 1.0 → 16.0 |
| `A2_LIVEING_TIME` | nvarchar(10) | 49 | 265 | digits_only 52% · thai 46% · len ~3 |
| `A2_PHONE` 🔒 | nvarchar(15) | 74 | 718 | mobile 31% · digits_only 34% · len ~4 |
| `A2_LATITUDE` 🔒 | nvarchar(200) | 100 | 0 |  |
| `A2_LONGITUDE` 🔒 | nvarchar(200) | 100 | 0 |  |
| `A3_MASTER` | int | 0 | 1 | 3 (100%) |
| `A3_COPY` | int | 93 | 2 | 1.0 (66%) / 2.0 (34%) |
| `A3_NO` | nvarchar(20) | 0 | 4,188 | digits_only 46% · len ~4 |
| `A3_MOI` | nvarchar(20) | 25 | 113 | digits_only 90% · len ~1 |
| `A3_VILLAGE` | nvarchar(100) | 54 | 2,479 | thai 70% · len ~9 |
| `A3_BUILDING` | nvarchar(50) | 66 | 1,105 | thai 35% · len ~6 |
| `A3_FLOOR` | nvarchar(5) | 66 | 65 | digits_only 50% · len ~1 |
| `A3_ROOM_NO` | nvarchar(15) | 64 | 790 | digits_only 42% · len ~2 |
| `A3_SOI` 🔒 | nvarchar(50) | 58 | 1,719 | digits_only 12% · thai 52% · len ~6 |
| `A3_ROAD` 🔒 | nvarchar(50) | 58 | 1,225 | thai 67% · len ~7 |
| `A3_PROVINCE` | nvarchar(3) | 0 | 77 | digits_only 100% · len ~2 |
| `A3_DISTRICT` | int | 0 | 838 | 1001 → 9612 |
| `A3_SUBDISTRICT` | int | 0 | 3,021 | 100102 → 961201 |
| `A3_POSTALCODE` | int | 0 | 860 | 10100 → 96220 |
| `A3_OWNER_TYPE` | int | 0 | 16 | 1.0 → 16.0 |
| `A3_LIVEING_TIME` | nvarchar(10) | 49 | 270 | digits_only 52% · thai 46% · len ~3 |
| `A3_PHONE` 🔒 | nvarchar(15) | 74 | 768 | mobile 33% · digits_only 36% · len ~4 |
| `A3_LATITUDE` 🔒 | nvarchar(200) | 100 | 0 |  |
| `A3_LONGITUDE` 🔒 | nvarchar(200) | 100 | 0 |  |
| `A4_MASTER` | int | 100 | 0 |  |
| `A4_COPY` | int | 100 | 0 |  |
| `A4_NO` | nvarchar(20) | 100 | 0 |  |
| `A4_MOI` | nvarchar(20) | 100 | 0 |  |
| `A4_VILLAGE` | nvarchar(100) | 100 | 0 |  |
| `A4_BUILDING` | nvarchar(50) | 100 | 0 |  |
| `A4_FLOOR` | nvarchar(5) | 100 | 0 |  |
| `A4_ROOM_NO` | nvarchar(15) | 100 | 0 |  |
| `A4_SOI` 🔒 | nvarchar(50) | 100 | 0 |  |
| `A4_ROAD` 🔒 | nvarchar(50) | 100 | 0 |  |
| `A4_PROVINCE` | nvarchar(3) | 100 | 0 |  |
| `A4_DISTRICT` | int | 100 | 0 |  |
| `A4_SUBDISTRICT` | int | 100 | 0 |  |
| `A4_POSTALCODE` | int | 100 | 0 |  |
| `A4_OWNER_TYPE` | int | 100 | 0 |  |
| `A4_LIVEING_TIME` | nvarchar(10) | 100 | 0 |  |
| `A4_PHONE` 🔒 | nvarchar(15) | 100 | 0 |  |
| `A4_LATITUDE` 🔒 | nvarchar(200) | 100 | 0 |  |
| `A4_LONGITUDE` 🔒 | nvarchar(200) | 100 | 0 |  |
| `A_MASTER_WORK` | int | 85 | 1 | 4.0 (100%) |
| `A_COPY_WORK` | int | 100 | 0 |  |
| `A_NO_WORK` | nvarchar(20) | 99 | 86 | digits_only 55% · len ~4 |
| `A_MOI_WORK` | nvarchar(20) | 99 | 29 | digits_only 52% · thai 48% · len ~5 |
| `A_VILLAGE_WORK` | nvarchar(100) | 100 | 14 | - (35%) / เอื้ออาทรรังสิงคลองหนึ่ง (5%) / พูนสินธานี2 (5%) / โนนเจริญ (5%) / บุศรินทร์ (5%) / เขาน้อย (5%) / … |
| `A_BUILDING_WORK` | nvarchar(50) | 100 | 6 | - (55%) / 36 (9%) / The residences (9%) / จามจุรีสแควร์ (9%) / Fenura ville (9%) / โรงพยาบาลสมิติเวช (9%) |
| `A_FLOOR_WORK` | nvarchar(5) | 100 | 5 | - (55%) / 5 (18%) / 4 (9%) / 28 (9%) / 1 (9%) |
| `A_ROOM_NO_WORK` | nvarchar(15) | 100 | 4 | - (62%) / 55/1,3,5,9,11 (12%) / 1-16 (12%) / 0 (12%) |
| `A_SOI_WORK` 🔒 | nvarchar(50) | 100 | 9 | digits_only 8% · thai 54% · len ~8 |
| `A_ROAD_WORK` 🔒 | nvarchar(50) | 100 | 16 | thai 79% · len ~8 |
| `A_PROVINCE_WORK` | nvarchar(3) | 99 | 39 | digits_only 100% · len ~2 |
| `A_DISTRICT_WORK` | int | 99 | 75 | 1006.0 → 9305.0 |
| `A_SUBDISTRICT_WORK` | int | 99 | 87 | 100601.0 → 930516.0 |
| `A_POSTALCODE_WORK` | int | 99 | 74 | 10110.0 → 93110.0 |
| `A_OWNER_TYPE_WORK` | int | 100 | 4 | 11.0 (44%) / 13.0 (41%) / 14.0 (11%) / 15.0 (4%) |
| `A_LIVEING_TIME_WORK` | nvarchar(10) | 100 | 15 | 20 (26%) / 10 (15%) / 27 (7%) / 6 (7%) / 30 (7%) / 15 (4%) / 2 (4%) / 41 (4%) |
| `A_PHONE_WORK` 🔒 | nvarchar(15) | 99 | 89 | mobile 40% · digits_only 90% · len ~9 |
| `A_LATITUDE_WORK` 🔒 | nvarchar(200) | 100 | 0 |  |
| `A_LONGITUDE_WORK` 🔒 | nvarchar(200) | 100 | 0 |  |
| `A_NAME_WORK` 🔒 | nvarchar(150) | 99 | 89 | thai 85% · len ~24 |

### `dbo.APPLICATION`

แถว ~417,550 · PK `APP_ID` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `APP_ID` 🔑 | int | 0 | 20,000 | 100000 → 499992 |
| `STATUS_ID` | int | 0 | 10 | 30.0 (58%) / 6.0 (26%) / 9.0 (13%) / 40.0 (1%) / 2.0 (1%) / 53.0 (0%) / 4.0 (0%) / 54.0 (0%) |
| `APPLICATION_NUMBER` | nvarchar(20) | 2 | 19,636 | id13 75% · digits_only 99% · len ~13 |
| `APP_DATE` | date | 0 | 589 | len ~10 |
| `CUSTOMER_NAME` 🔒 | nvarchar(200) | 0 | 19,471 | thai 100% · len ~22 |
| `CIF_PERSON_ID` | int | 100 | 23 | 3.0 → 46.0 |
| `PERSON_ID` | int | 2 | 19,635 | 9.0 → 394244.0 |
| `JURISTIC_ID` | int | 100 | 0 |  |
| `PARTNER_ID` | int | 0 | 3 | 1024.0 (99%) / 1029.0 (1%) / 1030.0 (0%) |
| `P_BRANCH_TYPE` | int | 0 | 11 | 3.0 (40%) / 2.0 (38%) / 1.0 (21%) / 11.0 (1%) / 10.0 (0%) / 6.0 (0%) / 9.0 (0%) / 8.0 (0%) |
| `P_BRANCH_ID` | int | 0 | 762 | 15.0 → 1788.0 |
| `PRODUCT_ID` | int | 2 | 19,635 | 9.0 → 393340.0 |
| `CHECKER_ID` | int | 2 | 19,611 | 2.0 → 391553.0 |
| `CHECKER_RESULT` | nvarchar(20) | 2 | 3 | Approve (73%) / Reject (26%) / Rework (0%) |
| `APPROVE_ID` | int | 100 | 0 |  |
| `SCORING` | nvarchar(5) | 2 | 21 | 0 (22%) / 20 (21%) / 15 (18%) / 10 (14%) / 5 (13%) / 30 (4%) / 25 (3%) / 40 (2%) |
| `EMP_ID` | int | 48 | 107 | 10030.0 → 10196.0 |
| `EMP_ID_Global` | int | 0 | 2,588 | 40.0 → 9001191.0 |
| `EMP_ComCode` | nvarchar(20) | 0 | 4 | COM7 (100%) / MES (0%) / DRL (0%) / COM8 (0%) |
| `QUOTATION_ID` | int | 0 | 19,765 | -581521.0 → 788906.0 |
| `CREATE_DATE` | datetime | 0 | 19,911 | 2020-07-03 10:52:42 → 2026-05-26 10:56:57 |
| `UPDATE_DATE` | datetime | 2 | 15,471 | 2020-07-03 16:54:25 → 2026-11-17 23:00:02 |
| `NAME_MAKE` 🔒 | nvarchar(100) | 0 | 776 | digits_only 87% · len ~6 |
| `PROJECT_TYPE` | nvarchar(20) | 73 | 8 | UFUND (78%) / Studio 7 (9%) / BaNANA (7%) / U-Store (3%) / UFICON (2%) / PARTNER (1%) / UFicon (0%) / SOLARCE… |
| `ProcInstID` | int | 100 | 12 | 729240.0 (8%) / 670967.0 (8%) / 670977.0 (8%) / 670987.0 (8%) / 670990.0 (8%) / 670994.0 (8%) / 671000.0 (8%)… |
| `EMP_NAME` 🔒 | nvarchar(100) | 100 | 4 | thai 100% · len ~17 |
| `UNiDAYS` | bit | 100 | 0 |  |

### `dbo.CONTRACT`

แถว ~292,262 · PK `CONTRACT_ID` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `CONTRACT_ID` 🔑 | int | 0 | 20,000 | 93 → 214988 |
| `STATUS_ID` | int | 0 | 13 | 40 (73%) / 53 (9%) / 9 (7%) / 62 (6%) / 56 (3%) / 43 (1%) / 44 (0%) / 46 (0%) |
| `STATUS_HP` | int | 100 | 0 |  |
| `APP_ID` | int | 0 | 20,000 | 100203 → 396044 |
| `PERSON_ID` | int | 0 | 20,000 | 204 → 293193 |
| `PARTNER_ID` | int | 0 | 3 | 1024.0 (99%) / 1029.0 (1%) / 1030.0 (0%) |
| `P_BRANCH_ID` | int | 0 | 741 | 15.0 → 1646.0 |
| `EMP_ID` | int | 0 | 106 | 0.0 → 10196.0 |
| `CIF_PERSON_ID` | int | 100 | 0 |  |
| `PRODUDCT_ID` | int | 0 | 20,000 | 204 → 292975 |
| `REPAY_ID` | int | 100 | 0 |  |
| `APPLICATION_NUMBER` | nvarchar(20) | 0 | 19,999 | id13 75% · digits_only 99% · len ~13 |
| `CONTRACT_NUMBER` | nvarchar(20) | 0 | 20,000 | digits_only 100% · len ~8 |
| `CUSTOMER_NAME` 🔒 | nvarchar(200) | 0 | 19,903 | thai 100% · len ~22 |
| `MAKE_DATE` | date | 0 | 569 | len ~10 |
| `CONTRACT_START` | date | 0 | 569 | len ~10 |
| `CONTRACT_END` | date | 0 | 1,483 | len ~10 |
| `PERIOD_DATE` | date | 0 | 568 | len ~10 |
| `INSTALL_NUM_FINAL` | int | 0 | 15 | 18.0 (29%) / 24.0 (26%) / 23.0 (13%) / 12.0 (12%) / 11.0 (6%) / 17.0 (5%) / 9.0 (4%) / 8.0 (2%) |
| `OVERDUE` | int | 4 | 57 | 0.0 → 62.0 |
| `ASSIGN_DATE` | date | 100 | 0 |  |
| `COLLECTION_NAME` 🔒 | nvarchar(200) | 100 | 0 |  |
| `ROLE_COLLECTION` | nvarchar(50) | 100 | 0 |  |
| `SERIAL_NUMBER` 🔒 | nvarchar(50) | 100 | 0 |  |
| `CREATE_DATE` | datetime | 0 | 19,944 | 2020-08-18 13:57:11 → 2025-05-25 12:25:17 |
| `UPDATE_DATE` | datetime | 0 | 12,413 | 2020-08-18 13:57:12 → 2026-11-18 01:14:19 |
| `NAME_MAKE` 🔒 | nvarchar(100) | 0 | 735 | digits_only 82% · len ~6 |
| `PROJECT_TYPE` | nvarchar(20) | 76 | 4 | UFUND (97%) / UFICON (3%) / PARTNER (0%) / SolarCell (0%) |
| `FLAG_SEND_S9` | bit | 22 | 1 | True (100%) |
| `DATE_SEND_S9` | datetime | 22 | 12,481 | 2025-04-10 13:34:14 → 2026-11-17 00:00:03 |

### `dbo.PRODUCT`

แถว ~410,818 · PK `PRODUCT_ID` · ตัวอย่าง 8,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `PRODUCT_ID` 🔑 | int | 0 | 8,000 | 296 → 401391 |
| `APP_ID` | int | 0 | 8,000 | 100295 → 508237 |
| `QUOTATION_ID` | int | 0 | 7,986 | 266 → 801602 |
| `PRODUCT_CODE` | nvarchar(50) | 100 | 0 |  |
| `PRODUCT_TYPE` | int | 0 | 2 | 2 (100%) / 3 (0%) |
| `PRODUCT_CATEGORY` | int | 0 | 5 | 2 (77%) / 3 (21%) / 4 (3%) / 99 (0%) / 8 (0%) |
| `PRODUCT_BAND` | int | 0 | 21 | 1 → 99 |
| `PRODUCT_SERIES` | int | 0 | 189 | 8 → 10550 |
| `PRODUCT_SUB_SERIES` | int | 0 | 271 | 1.0 → 15008.0 |
| `PRODUCT_COLOR` | int | 0 | 411 | 3.0 → 141460.0 |
| `PROD_PRICE` | float | 0 | 447 | 0.0 → 101869.16 |
| `PROD_VAT` | float | 0 | 426 | 0.0 → 7130.84 |
| `PROD_SUM_PRICE` | float | 0 | 330 | 6990.0 → 109000.0 |
| `DOWN_PERCENT` | float | 0 | 2,007 | 0.0 → 6.8493150684931505 |
| `DOWN_AMT` | float | 0 | 1,976 | 0.0 → 33831.78 |
| `DOWN_VAT` | float | 0 | 1,975 | 0.0 → 2368.22 |
| `DOWN_SUM_AMT` | float | 0 | 1,985 | 0.0 → 36200.0 |
| `HP_AMT` | float | 0 | 3,015 | -3942.9 → 86588.79 |
| `HP_INVEST_AMT` | float | 0 | 3,015 | -3942.9 → 86588.79 |
| `INTEREST_FLAT` | float | 0 | 8 | 0.0275 (40%) / 0.025 (21%) / 0.0099 (19%) / 0.0199 (15%) / 0.0175 (4%) / 0.0125 (1%) / 0.0 (0%) / 0.0054 (0%) |
| `INTEREST_EFFECTIVE` | nchar(10) | 0 | 306 | len ~9 |
| `INSTALL_NUM` | int | 0 | 10 | 24 (42%) / 18 (32%) / 12 (16%) / 9 (6%) / 36 (3%) / 48 (1%) / 6 (0%) / 3 (0%) |
| `INTEREST_AMT` | float | 0 | 3,954 | 0.0 → 42084.0 |
| `HP_SUM` | float | 0 | 4,167 | -3942.9 → 120254.51 |
| `INSTALL_NUM_FINAL` | int | 0 | 10 | 23 (42%) / 17 (32%) / 11 (16%) / 8 (6%) / 35 (3%) / 47 (1%) / 5 (0%) / 2 (0%) |
| `INSTALL_AMT` | float | 0 | 3,981 | -164.29 → 8081.45 |
| `INSTALL_AMT_FINAL` | float | 0 | 3,981 | -164.29 → 8081.45 |
| `INSTALL_VAT` | float | 0 | 3,532 | -11.5 → 565.7 |
| `INSTALL_VAT_FINAL` | float | 0 | 3,532 | -11.5 → 565.7 |
| `INSTALL_SUM` | float | 0 | 3,982 | -175.79 → 8647.15 |
| `INSTALL_SUM_FINAL` | float | 0 | 3,982 | -175.79 → 8647.15 |
| `HP_VAT_SUM` | float | 0 | 4,139 | -4218.96 → 128671.92 |
| `PAY_DOWN_TYPE` | int | 0 | 1 | 1.0 (100%) |
| `DUEDATE_NUM` | nvarchar(2) | 0 | 2 | 16 (52%) / 1 (48%) |
| `FRIST_PAY_DATE` | date | 0 | 120 | len ~10 |
| `DESCRIPTION` | nvarchar | 100 | 0 |  |
| `MODEL_NAME` 🔒 | nvarchar(200) | 28 | 3,972 | len ~29 |
| `MODEL_NUMBER` | nvarchar(200) | 28 | 674 | digits_only 98% · len ~12 |
| `SERIAL_NUMBER` 🔒 | nvarchar(200) | 28 | 5,802 | digits_only 6% · len ~11 |
| `ABM_STARTDATE` | date | 28 | 530 | len ~10 |
| `ABM_ENDDATE` | date | 28 | 1,273 | len ~10 |
| `ABM_NUMBER` | nvarchar(200) | 28 | 5,792 | len ~11 |
| `SIGNATURE_CONFIRM` 🔒 | nvarchar | 28 | 5,751 | digits_only 100% · len ~6 |
| `IMAGE_DELIVER` 🔒 | nvarchar | 68 | 1,869 | len ~100 |
| `CREDIT_LIMIT` | float | 0 | 1,375 | 0.0 → 83600.0 |
| `ACS_ID` | int | 90 | 25 | 105.0 → 4014.0 |
| `ACS_DES` | nvarchar(100) | 90 | 21 | Apple Pencil 2 (32%) / Apple Pencil (18%) / Apple Pencil Pro (16%) / Apple Pencil (2nd Generation) (13%) / Ap… |
| `ACS_PRICE` | float | 0 | 34 | 0.0 → 5339.3 |
| `ACS_VAT` | float | 0 | 34 | 0.0 → 349.3 |
| `ACS_SUM` | float | 3 | 26 | 0.0 → 4990.0 |
| `INSURE_ID` | int | 95 | 58 | 1.0 → 319.0 |
| `INSURE_DES` | nvarchar(200) | 95 | 41 | thai 6% · len ~33 |
| `INSURE_SUM` | float | 84 | 39 | 0.0 → 9500.0 |
| `PROD_TOTAL` | float | 0 | 1,296 | 0.0 → 101869.16 |
| `PROD_TOTAL_VAT` | float | 0 | 663 | 0.0 → 7130.84 |
| `PROD_TOTAL_AMT` | float | 0 | 1,360 | 0.0 → 109000.0 |
| `Tradein_AMT` | float | 100 | 0 |  |
| `CREATE_DATE` | datetime | 0 | 7,973 | 2020-08-29 14:00:07 → 2026-07-26 14:27:08 |
| `UPDATE_DATE` | datetime | 19 | 6,452 | 2020-08-29 15:21:14 → 2026-07-26 17:59:43 |
| `NAME_MAKE` 🔒 | nvarchar(200) | 0 | 681 | digits_only 93% · len ~5 |
| `DELIVERY_ID` | int | 27 | 2 | 1.0 (93%) / 2.0 (7%) |
| `REMARK` 🔒 | nvarchar(200) | 100 | 10 | digits_only 37% · thai 21% · len ~8 |
| `DEFAULT_DOWN_PERCENT` | float | 44 | 6 | 0.1 (40%) / 0.15 (31%) / 0.2 (14%) / 0.25 (11%) / 0.3 (2%) / 0.4 (2%) |
| `Icare_Des` | nvarchar(50) | 55 | 1 | Icare Insurance (100%) |
| `Icare_Percent` | decimal | 75 | 1 | 0.0 (100%) |
| `Icare_Price` | float | 32 | 6 | 0.0 (34%) / 730.0 (32%) / 545.0 (19%) / 365.0 (10%) / 270.0 (3%) / 1095.0 (2%) |
| `INTERST_TOTAL` | float | 100 | 1 | 0.0 (100%) |
| `INTEREST_VAT` | float | 100 | 0 |  |
| `DOWN_SUM_VAT` | float | 65 | 805 | 0.0 → 2368.22 |
| `DOWN_SUM_TOTAL` | float | 65 | 805 | 0.0 → 33831.78 |
| `DOWN_PAY_AMT` | float | 65 | 779 | 0.0 → 36200.0 |
| `AMT_PERCENT` | float | 76 | 799 | 0.0 → 2.4864864864864864 |
| `TYPE_LOAN_HP` | int | 71 | 1 | 1.0 (100%) |
| `FEE_TOTAL_AMT` | float | 100 | 0 |  |
| `FEE_TOTAL` | float | 100 | 0 |  |
| `FEE_VAT` | float | 100 | 0 |  |
| `Balloon_Type` | int | 76 | 1 | 1.0 (100%) |
| `TRADE_IN_TYPE` | int | 65 | 2 | 2.0 (96%) / 1.0 (4%) |
| `INSTALL_NUM_BALLOON` | int | 100 | 0 |  |
| `TRADE_IN_INSTALL` | int | 100 | 0 |  |
| `PACKAGE_ID` | int | 96 | 152 | 852.0 → 23744.0 |
| `PACKAGE_AMT` | float | 66 | 42 | -359.81 → 6778.5 |
| `PACKAGE_VAT` | float | 66 | 36 | 0.0 → 474.5 |
| `PACKAGE_SUM_AMT` | float | 85 | 41 | 0.0 → 7253.0 |
| `DISCOUNT_AMT` | float | 66 | 45 | -876.64 → 6778.5 |
| `DISCOUNT_VAT` | float | 66 | 45 | 0.0 → 1805.61 |
| `DISCOUNT_SUM_AMT` | float | 66 | 41 | 0.0 → 7253.0 |
| `TRADE_IN_DISCOUNT_AMT` | float | 66 | 70 | 0.0 → 28504.67 |
| `TRADE_IN_DISCOUNT_VAT` | float | 66 | 71 | 0.0 → 1995.33 |
| `TRADE_IN_DISCOUNT_SUM_AMT` | float | 66 | 70 | 0.0 → 30500.0 |
| `UFICON_INVOICE_NUMBER` | nvarchar(20) | 99 | 82 | id13 10% · digits_only 18% · len ~14 |
| `MT_CUSTOMER_SIM_ID` | int | 96 | 3 | 3.0 (46%) / 1.0 (37%) / 2.0 (17%) |
| `DISCOUNT_OTHER` | float | 100 | 0 |  |
| `Org_Product_Price` | float | 99 | 25 | 12900.0 → 56900.0 |
| `Promo_Discount` | float | 99 | 1 | 0.0 (100%) |

### `dbo.COLLECTION_OD`

แถว ~25,124,003 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `EXTRACT_DATE` | date | 0 | 98 | len ~10 |
| `CONTRACT_ID` | int | 0 | 18,632 | 1331 → 289957 |
| `CONTRACT_NUMBER` | nvarchar(20) | 0 | 18,632 | digits_only 100% · len ~8 |
| `CONTRACT_STATUS` | int | 0 | 13 | 9 (73%) / 43 (10%) / 54 (8%) / 56 (4%) / 62 (3%) / 44 (1%) / 45 (1%) / 46 (1%) |
| `CONTRACT_STATUS_DESC` | nvarchar(50) | 0 | 13 | ลูกหนี้ปกติ (73%) / Overdue 1 (10%) / ลูกหนี้บอกเลิกสัญญา (8%) / ขายหนี้ (4%) / Write Off (3%) / Overdue 2 (1… |
| `PRODUDCT_ID` | int | 0 | 18,632 | 1509 → 401788 |
| `UPDATE_DATE` | datetime | 0 | 13,859 | 2020-12-09 16:47:12 → 2026-11-02 00:47:02 |
| `PRODUCT_TYPE` | varchar(8) | 0 | 2 | Student (60%) / Personal (40%) |
| `TOTAL_OUTSTANDING` | float | 0 | 6,048 | 2839.919999999999 → 451047.59999999945 |
| `TOTAL_PRINCIPLE` | float | 0 | 5,672 | 1869.1600000000003 → 301962.62000000005 |
| `TOTAL_INTEREST` | float | 0 | 6,425 | 555.1399999999999 → 130336.80999999998 |
| `TOTAL_VAT` | float | 0 | 5,554 | 185.76000000000005 → 29507.760000000057 |
| `NUMBER_OF_PERIOD` | int | 0 | 9 | 24 (52%) / 18 (24%) / 36 (13%) / 12 (8%) / 48 (3%) / 9 (1%) / 6 (0%) / 72 (0%) |
| `INSTALLMENT_PER_PERIOD` | float | 0 | 5,956 | 118.33 → 8190.28 |
| `PAID_TOTAL_OUTSTANDING` | float | 4 | 12,231 | 307.34 → 87215.09999999998 |
| `PAID_TOTAL_PRINCIPLE` | float | 4 | 12,372 | 127.05 → 54140.59999999999 |
| `PAID_TOTAL_INTEREST` | float | 4 | 12,376 | 133.13 → 50640.549999999996 |
| `PAID_TOTAL_VAT` | float | 4 | 11,677 | 20.11 → 5705.700000000001 |
| `PAID_NUMBER_OF_PERIOD` | int | 4 | 24 | 1.0 → 24.0 |
| `PERIOD_DUE_DATE` | date | 1 | 126 | len ~10 |
| `LAST_REPAY_DATE` | date | 4 | 1,336 | len ~10 |
| `REMAINING_OUTSTANDING` | float | 4 | 12,219 | 0.0 → 407195.7499999994 |
| `REMAINING_PRINCIPLE` | float | 4 | 12,530 | 0.0 → 280963.43000000005 |
| `REMAINING_INTEREST` | float | 4 | 12,514 | -280.2600000000002 → 99593.35 |
| `REMAINING_VAT` | float | 4 | 11,856 | 0.0 → 26638.950000000055 |
| `REMAINING_PERIOD` | int | 4 | 51 | 0.0 → 65.0 |
| `INVOICE_NUMBER` | nvarchar(20) | 1 | 19,346 | digits_only 100% · len ~9 |
| `INVOICE_DATE` | date | 1 | 220 | len ~10 |
| `NUMBER_OF_OD_INSTALLMENT` | nvarchar(3) | 1 | 9 | 0 (76%) / 5 (12%) / 1 (7%) / 2 (2%) / 3 (1%) / 4 (1%) / 6 (0%) / 7 (0%) |
| `OD_AMOUNT` | float | 1 | 2,828 | 0.0 → 40951.4 |
| `PENALTY_AMT` | float | 1 | 9 | 0.0 (76%) / 500.0 (11%) / 100.0 (7%) / 200.0 (2%) / 300.0 (1%) / 400.0 (1%) / 600.0 (1%) / 700.0 (0%) |
| `COLLECT_AMT` | float | 1 | 17 | 0.0 → 800.0 |
| `TOTAL_FOLLOW_UP_AMOUNT` | float | 1 | 7,729 | 118.33 → 50091.68 |

### `dbo.CUSTOMER_CARD`

แถว ~5,918,291 · PK `ID` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ID` 🔑 | int | 0 | 20,000 | 2291 → 5918609 |
| `CONTRACT_ID` | int | 0 | 2,010 | 201 → 295350 |
| `CONTRACT_NUMBER` | nvarchar(20) | 0 | 2,010 | digits_only 100% · len ~8 |
| `APPLICATION_NUMBER` | nvarchar(20) | 0 | 2,010 | digits_only 100% · len ~6 |
| `INSTALL_NUM` | int | 0 | 65 | 1 → 72 |
| `DUEDATE` | date | 0 | 229 | len ~10 |
| `INSTALL_AMT` | float | 0 | 1,448 | 332.14 → 5508.88 |
| `PAY_PRINCIPLE` | float | 0 | 15,628 | 123.03 → 5063.69 |
| `PAY_INTEREST` | float | 0 | 15,112 | -3260.56 → 1822.09 |
| `PAY_INSTALL_VAT` | float | 0 | 1,382 | 21.73 → 360.39 |
| `OUTSTD_SUM_PRINCIPLE` | float | 4 | 15,539 | 0.0 → 100653.32 |
| `OUTSTD_SUM_INTEREST` | float | 4 | 15,367 | -3260.56 → 34060.69 |
| `DISCOUNT_AMT` | float | 4 | 15,315 | -1630.28 → 18003.41 |
| `INVOICE_NUMBER` | nvarchar(20) | 6 | 17,856 | digits_only 100% · len ~8 |
| `RECEIPT_NUMBER` | nvarchar(20) | 11 | 17,321 | digits_only 100% · len ~9 |
| `SUM_OUTSTAND` | float | 11 | 13,427 | 0.0 → 128671.92 |
| `INSTALL_OD_01` | nvarchar(3) | 90 | 23 | 1 (9%) / 2 (7%) / 11 (6%) / 10 (6%) / 14 (6%) / 6 (5%) / 9 (5%) / 12 (5%) |
| `INSTALL_OD_02` | nvarchar(3) | 90 | 23 | 2 (6%) / 11 (6%) / 13 (6%) / 14 (6%) / 10 (5%) / 5 (5%) / 6 (5%) / 9 (5%) |
| `INSTALL_OD_SUM` | nvarchar(3) | 11 | 13 | 0 (89%) / 1 (8%) / 2 (2%) / 3 (1%) / 4 (1%) / 5 (0%) / 6 (0%) / 7 (0%) |
| `SUM_OD_AMT` | float | 11 | 739 | 0.0 → 39750.0 |
| `PENALTY_AMT` | float | 11 | 8 | 0.0 (87%) / 100.0 (10%) / 200.0 (1%) / 300.0 (1%) / 400.0 (1%) / 500.0 (0%) / 600.0 (0%) / 700.0 (0%) |
| `COLLECT_AMT` | float | 11 | 20 | 0.0 → 1250.0 |
| `REVENUE_INS_MARGIN` | float | 100 | 36 | 17.36 → 175.13 |
| `REVENUE_INS_MARGIN_OUTSTD` | float | 100 | 35 | 0.0 → 1941.69 |
| `FEE_INSTALL` | float | 91 | 1 | 0.0 (100%) |
| `FEE_SUM` | float | 92 | 1 | 0.0 (100%) |

### `dbo.REPAYMENT`

แถว ~5,513,138 · PK `REPAY_ID` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `REPAY_ID` 🔑 | int | 0 | 20,000 | 1001635 → 6593463 |
| `CONTRACT_ID` | int | 6 | 17,783 | 99.0 → 291245.0 |
| `CUSTOMER_CARD_ID` | int | 6 | 18,852 | 844.0 → 5815968.0 |
| `APP_ID` | int | 0 | 18,799 | 100203 → 511054 |
| `INVOICE_ID` | int | 6 | 18,852 | 101109.0 → 4858003.0 |
| `STATUS_ID` | int | 0 | 4 | 33 (92%) / 29 (6%) / 32 (2%) / 30 (0%) |
| `APPLICATION_NUMBER` | nvarchar(20) | 94 | 1,125 | id13 73% · digits_only 99% · len ~13 |
| `CONTRACT_NUMBER` | nvarchar(20) | 6 | 17,783 | digits_only 100% · len ~7 |
| `CUSTOMER_NAME` 🔒 | nvarchar(200) | 0 | 18,722 | thai 100% · len ~22 |
| `REPAY_TYPE` | int | 0 | 3 | 2.0 (83%) / 4.0 (11%) / 1.0 (6%) |
| `RECEIPT_NUMBER` | nvarchar(20) | 2 | 19,499 | digits_only 100% · len ~9 |
| `TAX_NUMBER` | nvarchar(20) | 1 | 19,888 | digits_only 100% · len ~9 |
| `PHY_NUMBER` | nvarchar(20) | 94 | 1,116 | len ~9 |
| `CREDIT_NOTE_NUMBER` 🔒 | nvarchar(20) | 100 | 6 | digits_only 100% · len ~2 |
| `PAY_TYPE` | int | 0 | 1 | 1 (100%) |
| `MAKE_DATE` | date | 8 | 1,467 | len ~10 |
| `REPAY_DATE` | date | 8 | 1,733 | len ~10 |
| `REPAY_NAME` 🔒 | nvarchar(100) | 8 | 98 | len ~18 |
| `REPAY_PENALTY` | float | 19 | 11 | 0.0 (72%) / 100.0 (28%) / 50.0 (0%) / 200.0 (0%) / 3.74 (0%) / 51.0 (0%) / 39.93 (0%) / 93.0 (0%) |
| `REPAY_COLLECT` | float | 19 | 16 | 0.0 → 150.0 |
| `REPAY_AMOUNT` | float | 8 | 7,224 | 0.93 → 34476.68 |
| `REPAY_WHT` | float | 19 | 1 | 0.0 (100%) |
| `REPAY_VAT` | float | 8 | 6,826 | 0.07 → 2413.32 |
| `REPAY_DISCOUNT` | float | 21 | 66 | -5577.11 → 0.0 |
| `REPAY_SUM_AMOUNT` | float | 8 | 8,734 | 1.0 → 68686.0 |
| `DES_SUM_AMT` | nvarchar(200) | 81 | 3 | 1 (100%) / 2 (0%) / 0 (0%) |
| `PAY_DATE` | date | 11 | 1,236 | len ~10 |
| `PAY_NAME` 🔒 | nvarchar(100) | 11 | 15,800 | thai 100% · len ~22 |
| `PAY_PENALTY` | float | 17 | 3 | 0.0 (70%) / 100.0 (30%) / 200.0 (0%) |
| `PAY_COLLECT` | float | 17 | 4 | 0.0 (84%) / 50.0 (11%) / 100.0 (5%) / 150.0 (0%) |
| `PAY_AMT` | float | 11 | 6,488 | 0.0 → 34476.68 |
| `PAY_VAT` | float | 11 | 5,477 | 0.0 → 2413.32 |
| `PAY_DISCOUNT` | float | 100 | 66 | -5577.11 → 0.0 |
| `PAY_SUM_AMT` | float | 11 | 8,489 | 0.0 → 32000.0 |
| `INSTALL` | int | 6 | 24 | 1.0 → 24.0 |
| `OVER_AMT` | float | 98 | 94 | 0.0 → 0.99 |
| `LACK_AMT` | float | 99 | 64 | -0.98 → 0.0 |
| `PENALTY_WAVE_AMT` | float | 99 | 10 | 0.0 (51%) / 100.0 (42%) / 50.0 (3%) / 96.26 (1%) / 49.0 (1%) / 60.07 (1%) / 7.0 (1%) / 98.0 (1%) |
| `COLLECT_WAVE_AMT` | float | 99 | 12 | 50.0 (58%) / 0.0 (35%) / 100.0 (2%) / 1.0 (1%) / 49.0 (1%) / 47.0 (1%) / 34.16 (0%) / 30.0 (0%) |
| `RESERVE_AMOUNT` | float | 88 | 1,500 | 0.0 → 65722.0 |
| `FLAG_RESERVE` | int | 89 | 1 | 1.0 (100%) |
| `USE_RESERVE_AMT` | float | 89 | 1,386 | 1.0 → 55144.66 |
| `FLAG_EARLY_CLOSE` | int | 100 | 1 | 1.0 (100%) |
| `CREATE_DATE` | datetime | 1 | 18,004 | 2020-11-01 13:33:53 → 2026-11-01 21:28:31 |
| `UPDATE_DATE` | datetime | 8 | 18,041 | 2020-11-03 12:01:23 → 2026-11-18 00:30:22 |
| `NAME_MAKE` 🔒 | nvarchar(200) | 1 | 361 | len ~9 |
| `BANK_CODE` | nvarchar(20) | 100 | 3 | อื่นๆ (62%) / SCB-C-1548 (37%) / KBK-C-9643 (1%) |

### `dbo.INVOICE`

แถว ~4,679,343 · PK `INVOICE_ID` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `INVOICE_ID` 🔑 | int | 0 | 20,000 | 103853 → 4904128 |
| `STATUS_ID` | int | 0 | 2 | 29 (100%) / 30 (0%) |
| `INVOICE_NUMBER` | nvarchar(20) | 0 | 20,000 | digits_only 100% · len ~9 |
| `INVOICEE_TYPE` | int | 0 | 1 | 1 (100%) |
| `CONTRACT_ID` | int | 0 | 18,898 | 1071 → 293561 |
| `CUSTOMER_CARD_ID` | int | 0 | 20,000 | 14417 → 5873237 |
| `INVOICE_DATE` | date | 0 | 108 | len ~10 |
| `DUE_DATE` | date | 0 | 97 | len ~10 |
| `AMT_OLD` | float | 1 | 8,089 | 0.0 → 22307.67 |
| `INSTALL_NUM_OLD` | nvarchar(3) | 1 | 24 | 2 (8%) / 0 (7%) / 1 (7%) / 4 (6%) / 6 (6%) / 9 (6%) / 5 (6%) / 8 (6%) |
| `INSTALL_OUTSTAND` | nvarchar(3) | 1 | 46 | digits_only 100% · len ~2 |
| `SUM_OUTSTAND` | float | 0 | 13,989 | 0.0 → 97814.64 |
| `INSTALL_CURRENT` | nvarchar(3) | 0 | 24 | 1 (8%) / 3 (8%) / 2 (8%) / 5 (6%) / 7 (6%) / 10 (6%) / 6 (6%) / 9 (6%) |
| `AMOUNT` | float | 0 | 7,110 | 229.78 → 45573.9 |
| `WHT_AMT` | float | 100 | 0 |  |
| `VAT_AMT` | float | 0 | 5,523 | 16.08 → 3190.2 |
| `INSTALL_OD_01` | nvarchar(3) | 89 | 23 | 1 (10%) / 4 (6%) / 7 (6%) / 5 (6%) / 17 (6%) / 6 (6%) / 2 (6%) / 10 (6%) |
| `INSTALL_OD_02` | nvarchar(3) | 89 | 23 | 17 (8%) / 9 (7%) / 4 (7%) / 5 (7%) / 6 (7%) / 7 (7%) / 10 (6%) / 13 (6%) |
| `INSTALL_OD_SUM` | nvarchar(3) | 1 | 13 | 0 (89%) / 1 (7%) / 2 (1%) / 3 (1%) / 4 (1%) / 5 (1%) / 6 (0%) / 9 (0%) |
| `SUM_OD_AMT` | float | 0 | 1,489 | 0.0 → 41404.74 |
| `PENALTY_AMT` | float | 0 | 13 | 0.0 (88%) / 100.0 (8%) / 200.0 (1%) / 300.0 (1%) / 400.0 (1%) / 500.0 (1%) / 600.0 (0%) / 700.0 (0%) |
| `COLLECT_AMT` | float | 0 | 19 | 0.0 → 1250.0 |
| `SUM_AMT` | float | 0 | 8,084 | 245.86 → 50091.68 |
| `DES_SUM_AMT` | nvarchar(200) | 100 | 0 |  |

### `dbo.TAX_INVOICE`

แถว ~5,542,970 · PK `TAX_INVOICE_ID` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `TAX_INVOICE_ID` 🔑 | int | 0 | 20,000 | 100658 → 5640754 |
| `REPAY_ID` | int | 0 | 19,983 | 1000315 → 6567067 |
| `CONTRACT_ID` | int | 5 | 17,992 | 45.0 → 292773.0 |
| `CUSTOMER_CARD_ID` | int | 5 | 19,026 | 477.0 → 5853349.0 |
| `STATUS_ID` | int | 0 | 2 | 29.0 (100%) / 30.0 (0%) |
| `TAX_NUMBER` | nvarchar(20) | 0 | 19,999 | digits_only 100% · len ~9 |
| `TAX_SUM_AMT` | float | 98 | 137 | 0.0 → 8695.31 |
| `DES_SUM_AMT` | nvarchar(200) | 100 | 0 |  |
| `CREATE_DATE` | datetime | 0 | 14,122 | 2020-10-02 01:11:28 → 2026-11-15 00:00:00 |
| `UPDATE_DATE` | datetime | 45 | 5,482 | 2021-03-12 16:03:58 → 2026-11-15 00:00:00 |
| `NAME_MAKE` 🔒 | nvarchar(200) | 0 | 217 | len ~8 |

### `dbo.ACCOUNT`

แถว ~27,433,033 · PK `ACCOUNT_ID` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ACCOUNT_ID` 🔑 | int | 0 | 20,000 | 28732 → 27615043 |
| `CONTRACT_ID` | int | 8 | 6,021 | 133.0 → 294760.0 |
| `CONTRACT_NUMBER` | nvarchar(20) | 9 | 5,954 | digits_only 100% · len ~7 |
| `APP_ID` | int | 92 | 589 | 101310.0 → 517372.0 |
| `APP_NUMBER` | nvarchar(20) | 92 | 589 | id13 81% · digits_only 100% · len ~13 |
| `REPAY_ID` | int | 27 | 4,388 | 175251.0 → 6566865.0 |
| `PAY_ID` | int | 95 | 361 | 2051.0 → 291767.0 |
| `VOURCHER_NO` | nvarchar(20) | 0 | 7,005 | len ~8 |
| `DATE` | date | 1 | 525 | len ~10 |
| `DATE_POST` | date | 1 | 525 | len ~10 |
| `APAR_CODE` | nvarchar(20) | 100 | 0 |  |
| `ACCOUNT_CODE` | nvarchar(20) | 0 | 27 | digits_only 100% · len ~7 |
| `ACCOUNT_CATEGORY` | nvarchar(5) | 0 | 4 | 1 (63%) / 2 (26%) / 4 (10%) / 5 (1%) |
| `ACCOUNT_DESCIPTION` | nvarchar(200) | 0 | 36 | thai 99% · len ~20 |
| `RECORD_TYPE` | nvarchar(10) | 0 | 2 | Cr. (63%) / Dr. (37%) |
| `AMOUNT` | float | 0 | 9,520 | 0.0 → 86185.35 |

### `dbo.TRANSACTION_REPAY`

แถว ~10,369,289 · PK `TRANSACTION_ID` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `TRANSACTION_ID` 🔑 | int | 0 | 20,000 | 32867 → 10526371 |
| `REPAY_ID` | int | 3 | 9,353 | 1004400.0 → 6606795.0 |
| `INSTALL_NUM` | int | 7 | 24 | 1.0 → 24.0 |
| `DESCRIPTION` | nvarchar(200) | 0 | 86 | thai 100% · len ~13 |
| `AMOUNT` | float | 0 | 7,369 | 0.0 → 35117.28 |
| `LOG_DATE` | datetime | 94 | 568 | 2022-04-03 22:26:59 → 2025-10-20 16:29:34 |
| `NAME_MAKE` 🔒 | nvarchar(150) | 94 | 240 | digits_only 76% · len ~5 |

### `dbo.INSTALLMENT_PLAN`

แถว ~1,850,935 · PK `–` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `contract_status` | nvarchar(50) | 0 | 6 | ลูกหนี้ปกติ (82%) / Overdue 1 (15%) / Overdue 2 (2%) / Overdue 3 (1%) / Overdue 4 (1%) / Overdue 5 (1%) |
| `CONTRACT_START` | date | 0 | 723 | len ~10 |
| `product_id` | int | 0 | 11,019 | 64094 → 226794 |
| `contract_id` | int | 0 | 11,019 | 52706 → 167392 |
| `app_id` | int | 0 | 11,019 | 164194 → 327766 |
| `quotation_id` | int | 0 | 11,019 | 122860 → 497649 |
| `Install_num` | int | 0 | 24 | 1 → 24 |
| `Installment_Date` | date | 100 | 0 |  |
| `Installment_amt_Inc_VAT` | float | 0 | 2,055 | 342.35 → 6050.56 |
| `PAY_PRINCIPLE` | float | 0 | 10,767 | 221.04 → 50934.58 |
| `PAY_INTEREST` | float | 0 | 10,660 | 6.06 → 30162.62 |
| `PAY_INSTALL_VAT` | float | 0 | 1,945 | 22.4 → 395.83 |
| `OUTSTD_SUM_PRINCIPLE` | float | 0 | 9,446 | 0.0 → 48164.64 |
| `OUTSTD_SUM_INTEREST` | float | 0 | 9,343 | 0.0 → 30231.38 |
| `DISCOUNT_AMT` | float | 0 | 9,288 | 0.0 → 27208.24 |

### `dbo.CONTACT_DEBT_COLLECTION`

แถว ~3,601,922 · PK `ID` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `ID` 🔑 | int | 0 | 20,000 | 9327 → 3599821 |
| `CONTRACT_ID` | int | 0 | 11,180 | 0 → 293296 |
| `APP_ID` | int | 0 | 11,098 | 0 → 514614 |
| `CONTARCT_NUMBER` | nvarchar(20) | 0 | 14,474 | digits_only 100% · len ~7 |
| `CONTACT_NUMBER` 🔒 | nvarchar(5) | 0 | 163 | digits_only 99% · len ~2 |
| `RESULT_COLLECTION` | nvarchar(500) | 0 | 42 | thai 99% · len ~13 |
| `REMARK_1` 🔒 | nvarchar | 0 | 18,990 | mobile 38% · thai 99% · len ~40 |
| `REMARK_2` 🔒 | nvarchar(250) | 69 | 24 | len ~1 |
| `DUE_DATE` | datetime | 73 | 768 | 1970-01-01 07:00:00 → 2026-11-16 00:00:00 |
| `PAYMENT_AMT` | decimal | 97 | 462 | 9.0 → 6264.55 |
| `CreateBy` | nvarchar(100) | 0 | 63 | len ~16 |
| `CreateByName` | nvarchar(100) | 0 | 64 | len ~8 |
| `CreateByEmail` 🔒 | nvarchar(100) | 44 | 59 | email 92% · len ~22 |
| `CreateDate` | datetime | 0 | 16,823 | 1970-01-01 07:00:00 → 2026-11-13 10:34:18 |

### `dbo.APPROVAL_HISTORY`

แถว ~2,156,199 · PK `APR_HISTORY_ID` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `APR_HISTORY_ID` 🔑 | int | 0 | 20,000 | 2370 → 2158450 |
| `APP_ID` | int | 0 | 9,682 | 101002 → 518683 |
| `APR_TYPE` | nvarchar(50) | 0 | 1 | 1 (100%) |
| `APR_DATE` | date | 0 | 279 | len ~10 |
| `APR_NAME` 🔒 | nvarchar(100) | 0 | 685 | len ~13 |
| `STATUS_ID` | int | 0 | 6 | 2 (33%) / 55 (31%) / 5 (16%) / 4 (15%) / 6 (5%) / 999 (0%) |
| `MEMO` | nvarchar | 42 | 4,352 | mobile 9% · thai 46% · len ~34 |
| `APR_TIME` | time | 10 | 17,891 | len ~15 |
| `CHANGE_GUARANTOR` 🔒 | bit | 87 | 1 | len ~5 |

### `dbo.GUARANTOR`

แถว ~12,911 · PK `GUAR_ID` · ตัวอย่าง 12,911 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `GUAR_ID` 🔑 | int | 0 | 12,911 | 1 → 15479 |
| `APP_ID` | int | 75 | 3,253 | -159685.0 → 518729.0 |
| `STATUS_ID` | int | 75 | 1 | 2.0 (100%) |
| `CONTRACT_ID` | int | 91 | 1,129 | 35337.0 → 295233.0 |
| `PREFIX` 🔒 | nvarchar(3) | 9 | 4 | digits_only 100% · len ~1 |
| `PREFIX_OTHER` 🔒 | nvarchar(30) | 100 | 31 | thai 100% · len ~8 |
| `FIRST_NAME` 🔒 | nvarchar(100) | 10 | 4,662 | thai 100% · len ~7 |
| `LAST_NAME` 🔒 | nvarchar(100) | 10 | 6,837 | thai 100% · len ~8 |
| `SEX` | nvarchar(3) | 14 | 2 | 2 (69%) / 1 (31%) |
| `MARITAL_STATUS` | nvarchar(2) | 14 | 6 | 2 (41%) / 1 (36%) / 3 (11%) / 5 (7%) / 6 (3%) / 4 (2%) |
| `BIRTHDAY` 🔒 | date | 15 | 5,794 | len ~10 |
| `AGE` | int | 14 | 85 | -544.0 → 106.0 |
| `TAX_ID` 🔒 | nvarchar(13) | 15 | 7,517 | id13 100% · digits_only 100% · len ~13 |
| `REGIS_TAX_DATE` | date | 16 | 3,150 | len ~10 |
| `EXPIRE_TAX_DATE` | date | 16 | 3,669 | len ~10 |
| `PHONE` 🔒 | nvarchar(12) | 87 | 368 | mobile 21% · digits_only 25% · len ~3 |
| `MOBILE` 🔒 | nvarchar(12) | 10 | 7,697 | mobile 99% · digits_only 100% · len ~10 |
| `EMAIL` 🔒 | nvarchar(50) | 15 | 7,515 | email 97% · len ~22 |
| `LINEID` 🔒 | nvarchar(50) | 23 | 6,664 | mobile 52% · digits_only 53% · len ~9 |
| `FACEBOOK` | nvarchar(150) | 68 | 1,993 | len ~13 |
| `OCCUPATION_ID` | int | 14 | 32 | 0.0 → 41.0 |
| `OFFICE_NAME` 🔒 | nvarchar(150) | 19 | 6,251 | thai 83% · len ~16 |
| `OFFICE_POSITION` | nvarchar(150) | 19 | 2,265 | thai 88% · len ~10 |
| `WORK_YEAR` | int | 17 | 66 | 0.0 → 96.0 |
| `WORK_MONTH` | int | 21 | 15 | 0.0 (19%) / 5.0 (13%) / 6.0 (10%) / 3.0 (10%) / 2.0 (10%) / 1.0 (8%) / 10.0 (7%) / 4.0 (7%) |
| `MAIN_INCOME` | float | 16 | 628 | 0.0 → 5000000.0 |
| `EXTRA_INCOME` | float | 77 | 109 | 0.0 → 250002500025000.0 |
| `OFFICE_PHONE` 🔒 | nvarchar(50) | 77 | 1,574 | mobile 37% · digits_only 66% · len ~7 |
| `RELATION_REF` | int | 16 | 4 | 1.0 (68%) / 2.0 (22%) / 5.0 (9%) / 4.0 (0%) |
| `RELATION_REF_DES` | nvarchar(100) | 16 | 4 | บิดา / มารดา (68%) / ญาติ (22%) / พี่/น้อง (9%) / ครูที่ปรึกษา (0%) |
| `IDCARD_FILE` 🔒 | nvarchar | 100 | 1 | len ~57 |
| `SLIP_FILE` 🔒 | nvarchar | 100 | 1 | len ~57 |
| `STATEMENT_FILE` 🔒 | nvarchar | 100 | 1 | len ~57 |
| `OTHER_FILE` 🔒 | nvarchar | 100 | 1 | len ~57 |
| `DS_GUAR` | nvarchar | 85 | 1,902 | digits_only 100% · len ~6 |
| `DS_GUAR_PDPA` | nvarchar | 75 | 3,221 | digits_only 100% · len ~6 |
| `RESULT_GUARANTOR` 🔒 | nvarchar(50) | 100 | 1 | len ~4 |
| `ACTIVE_STATUS` | bit | 75 | 1 | True (100%) |
| `PST_GUAR_ID` | int | 45 | 4,023 | 3.0 → 19603.0 |
| `CREATE_DATE` | datetime | 0 | 12,904 | 2022-02-01 10:41:00 → 2026-11-17 16:34:58 |
| `UPDATE_DATE` | datetime | 91 | 1,130 | 2022-02-03 11:57:16 → 2026-11-08 19:00:26 |
| `NAME_MAKE` 🔒 | nvarchar(200) | 84 | 385 | digits_only 98% · len ~5 |
| `SOURCE_INCOME_ID` | int | 25 | 2 | 1.0 (94%) / 2.0 (6%) |

### `dbo.QUOTATION`

แถว ~813,291 · PK `QUOTATION_ID` · ตัวอย่าง 8,000 แถว (random pages (TABLESAMPLE))
ถูกอ้างโดย: `Privileges.Quotation_id`

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `QUOTATION_ID` 🔑 | int | 0 | 8,000 | 2084 → 816664 |
| `QT_DATE` | date | 0 | 522 | len ~10 |
| `DATE_END` | date | 1 | 859 | len ~10 |
| `STATUS_ID` | int | 0 | 2 | 30 (52%) / 28 (48%) |
| `APPROVE_CODE` | nvarchar(20) | 0 | 7,991 | digits_only 100% · len ~6 |
| `BRANCH_TYPE` | int | 0 | 10 | 3.0 (45%) / 2.0 (37%) / 1.0 (16%) / 10.0 (1%) / 11.0 (0%) / 13.0 (0%) / 6.0 (0%) / 8.0 (0%) |
| `BRANCH_ID` | int | 0 | 813 | 15.0 → 2176.0 |
| `BRANCH_AD` | nvarchar(100) | 10 | 744 | len ~18 |
| `TAX_ID` 🔒 | nvarchar(13) | 0 | 7,893 | id13 100% · digits_only 100% · len ~13 |
| `CUSTOMER_NAME` 🔒 | nvarchar(200) | 0 | 7,906 | thai 100% · len ~16 |
| `OCCUPATION_ID` | int | 24 | 30 | 1.0 → 70.0 |
| `UNIVERSITY_ID` | int | 27 | 547 | 0.0 → 1127.0 |
| `CAMPUS_ID` | int | 100 | 0 |  |
| `FACULTY_ID` | int | 27 | 2,168 | 0.0 → 38695.0 |
| `FLAG_GUARANTOR` 🔒 | int | 97 | 1 | 1.0 → 1.0 |
| `PRODUCT_TYPE` | int | 0 | 2 | 2.0 (100%) / 3.0 (0%) |
| `PRODUCT_CATEGORY` | int | 0 | 4 | 2.0 (76%) / 3.0 (21%) / 4.0 (3%) / 99.0 (0%) |
| `PRODUCT_BAND` | int | 0 | 23 | 1.0 → 99.0 |
| `PRODUCT_SERIES` | int | 0 | 202 | 9.0 → 10956.0 |
| `PRODUCT_SUB_SERIES` | int | 0 | 290 | 4.0 → 15470.0 |
| `PRODUCT_COLOR` | int | 0 | 442 | 7.0 → 142080.0 |
| `REMARK` 🔒 | nvarchar | 100 | 0 |  |
| `PROD_PRICE` | float | 0 | 477 | 0.0 → 90467.29 |
| `PROD_VAT` | float | 0 | 454 | 0.0 → 6332.71 |
| `PROD_SUM_PRICE` | float | 0 | 345 | 6990.0 → 83600.0 |
| `DOWN_PERCENT` | float | 0 | 1,345 | -0.0414364640883977 → 3.669724770642202 |
| `DOWN_AMT` | float | 0 | 1,870 | -1401.87 → 33626.17 |
| `DOWN_VAT` | float | 0 | 1,868 | -98.13 → 2353.83 |
| `DOWN_SUM_AMT` | float | 0 | 1,874 | -1500.0 → 35980.0 |
| `HP_AMT` | float | 0 | 2,881 | -1324.16 → 78130.84 |
| `HP_INVEST_AMT` | float | 0 | 2,872 | -1324.16 → 78130.84 |
| `INTEREST_FLAT` | float | 0 | 7 | 0.0275 (36%) / 0.0099 (26%) / 0.025 (26%) / 0.0199 (11%) / 0.0175 (1%) / 0.01 (0%) / 0.0 (0%) |
| `INTEREST_EFFECTIVE` | nchar(10) | 6 | 317 | len ~9 |
| `INSTALL_NUM` | int | 1 | 7 | 24.0 (48%) / 18.0 (29%) / 12.0 (13%) / 9.0 (5%) / 36.0 (4%) / 48.0 (1%) / 6.0 (0%) |
| `INTEREST_AMT` | float | 0 | 3,761 | 0.0 → 49613.26 |
| `HP_SUM` | float | 0 | 3,793 | -1324.16 → 115798.13 |
| `INSTALL_NUM_FINAL` | int | 0 | 16 | -1.0 → 47.0 |
| `INSTALL_AMT` | float | 0 | 3,675 | -73.56 → 7359.79 |
| `INSTALL_AMT_FINAL` | float | 0 | 3,675 | -73.56 → 7359.79 |
| `INSTALL_VAT` | float | 0 | 3,280 | -5.15 → 515.19 |
| `INSTALL_VAT_FINAL` | float | 0 | 4,196 | -73.56 → 7359.79 |
| `INSTALL_SUM` | float | 0 | 3,675 | -78.71 → 7874.98 |
| `INSTALL_SUM_FINAL` | float | 0 | 2,596 | 0.0 → 6308.09 |
| `CREDIT_LIMIT` | float | 0 | 1,428 | 0.0 → 96800.0 |
| `HP_VAT_SUM` | float | 0 | 3,779 | -1416.78 → 123903.84 |
| `PAY_DOWN_TYPE` | int | 51 | 1 | 1.0 (100%) |
| `DESCRIPTION` | nvarchar | 100 | 0 |  |
| `ACS_ID` | int | 90 | 34 | 105.0 → 6537.0 |
| `ACS_DES` | nvarchar(100) | 90 | 15 | Apple Pencil 2 (29%) / Apple Pencil (20%) / Apple Pencil Pro (16%) / Apple Pencil (2nd Generation) (15%) / Ap… |
| `ACS_PRICE` | float | 0 | 29 | 0.0 → 5339.3 |
| `ACS_VAT` | float | 1 | 29 | 0.0 → 349.3 |
| `ACS_SUM` | float | 3 | 26 | 0.0 → 4990.0 |
| `INSURE_ID` | int | 94 | 64 | 1.0 → 1009.0 |
| `INSURE_DES` | nvarchar(200) | 94 | 44 | thai 20% · len ~35 |
| `INSURE_SUM` | float | 84 | 36 | 0.0 → 13900.0 |
| `PROD_TOTAL` | float | 12 | 1,315 | 0.0 → 73348.74 |
| `PROD_TOTAL_VAT` | float | 12 | 764 | 0.0 → 5096.26 |
| `PROD_TOTAL_AMT` | float | 0 | 1,420 | 0.0 → 96800.0 |
| `Tradein_AMT` | float | 100 | 0 |  |
| `ADDR_PROS_KYC` 🔒 | int | 100 | 3 |  |
| `DUEDATE_KYC` | date | 100 | 26 | len ~10 |
| `PERIOD_KYC` | int | 100 | 2 | 2.0 (61%) / 1.0 (39%) |
| `Addr_KYC_ID` 🔒 | int | 41 | 2 |  |
| `Delivery_ID` | int | 16 | 2 | 1.0 (91%) / 2.0 (9%) |
| `CREATE_DATE` | datetime | 0 | 7,970 | 2020-10-21 12:14:06 → 2026-10-31 12:15:22 |
| `UPDATE_DATE` | datetime | 61 | 3,146 | 2021-01-30 16:06:21 → 2026-11-02 15:25:50 |
| `NAME_MAKE` 🔒 | nvarchar(200) | 51 | 556 | digits_only 98% · len ~5 |
| `DEFAULT_DOWN_PERCENT` | float | 24 | 6 | 0.1 (49%) / 0.15 (25%) / 0.25 (12%) / 0.2 (11%) / 0.4 (2%) / 0.3 (1%) |
| `Icare_Des` | nvarchar(50) | 58 | 1 | Icare Insurance (100%) |
| `Icare_Percent` | decimal | 74 | 1 | 0.0 (100%) |
| `Icare_Price` | float | 31 | 8 | 0.0 (39%) / 730.0 (30%) / 545.0 (16%) / 365.0 (7%) / 1095.0 (5%) / 270.0 (3%) / 425.0 (0%) / 660.0 (0%) |
| `INTEREST_TOTAL` | float | 100 | 31 | 0.0 → 13885.91 |
| `INTEREST_VAT` | float | 100 | 31 | 0.0 → 972.01 |
| `INSURE_VAT` | float | 100 | 4 | 0.0 (90%) / 182.72 (3%) / 130.51 (3%) / 223.15 (3%) |
| `INSURE_TOTAL` | float | 100 | 4 | 0.0 (92%) / 2610.28 (3%) / 1864.49 (3%) / 3187.85 (3%) |
| `DOWN_SUM_VAT` | float | 62 | 539 | -98.13 → 2047.66 |
| `DOWN_SUM_TOTAL` | float | 62 | 539 | -1401.87 → 29252.34 |
| `DOWN_PAY_AMT` | float | 62 | 530 | -1500.0 → 29100.0 |
| `AMT_PERCENT` | float | 72 | 250 | -0.0414364640883977 → 1.3973214285714286 |
| `TYPE_LOAN_HP` | int | 90 | 1 | 1.0 (100%) |
| `FEE_TOTAL_AMT` | float | 100 | 2 | 0.0 (93%) / 1000.0 (7%) |
| `FEE_TOTAL` | float | 100 | 2 | 0.0 (94%) / 934.58 (6%) |
| `FEE_VAT` | float | 100 | 2 | 0.0 (94%) / 65.42 (6%) |
| `Balloon_Type` | int | 72 | 2 | 1.0 (98%) / 2.0 (2%) |
| `TRADE_IN_TYPE` | int | 63 | 2 | 1.0 (53%) / 2.0 (47%) |
| `INSTALL_NUM_BALLOON` | int | 100 | 10 | 24.0 (28%) / 32.0 (28%) / 14.0 (11%) / 20.0 (8%) / 22.0 (6%) / 15.0 (6%) / 30.0 (6%) / 18.0 (3%) |
| `TRADE_IN_INSTALL` | int | 100 | 10 | 16.0 (28%) / 24.0 (28%) / 6.0 (11%) / 12.0 (8%) / 14.0 (6%) / 7.0 (6%) / 22.0 (6%) / 10.0 (3%) |
| `PACKAGE_ID` | int | 93 | 194 | 845.0 → 26832.0 |
| `PACKAGE_AMT` | float | 66 | 56 | 0.0 → 7058.88 |
| `PACKAGE_VAT` | float | 67 | 53 | 0.0 → 494.12 |
| `PACKAGE_SUM_AMT` | float | 86 | 58 | 0.0 → 7553.0 |
| `DISCOUNT_AMT` | float | 66 | 56 | 0.0 → 7058.88 |
| `DISCOUNT_VAT` | float | 66 | 53 | 0.0 → 494.12 |
| `DISCOUNT_SUM_AMT` | float | 67 | 58 | 0.0 → 7553.0 |
| `TRADE_IN_DISCOUNT_AMT` | float | 66 | 34 | 0.0 → 25607.48 |
| `TRADE_IN_DISCOUNT_VAT` | float | 67 | 34 | 0.0 → 1792.52 |
| `TRADE_IN_DISCOUNT_SUM_AMT` | float | 66 | 34 | 0.0 → 27400.0 |
| `UTM_CODE` | nvarchar(100) | 49 | 100 | len ~13 |
| `PROJECT_TYPE` | nvarchar(20) | 88 | 4 | Studio 7 (46%) / BaNANA (39%) / U-Store (14%) / UFicon (1%) |
| `DOWN_TYPE` | int | 73 | 2 | 1.0 (95%) / 2.0 (5%) |
| `MT_CUSTOMER_SIM_ID` | int | 94 | 3 | 2.0 (50%) / 3.0 (41%) / 1.0 (9%) |
| `MEMBER_REF` | varchar(25) | 100 | 37 | len ~25 |
| `CONSENT_DATE` | varchar(8) | 100 | 8 | 20250818 (32%) / 20250726 (24%) / 20250817 (22%) / 20250730 (8%) / 20250731 (5%) / 20250625 (3%) / 20250605 (… |
| `CONSENT_TIME` | varchar(6) | 100 | 37 | digits_only 100% · len ~6 |
| `QUOTATION_UUID` | uniqueidentifier | 100 | 37 | len ~36 |
| `Org_Product_Price` | float | 92 | 97 | 8699.0 → 77900.0 |
| `Promo_Discount` | float | 95 | 1 | 0.0 (100%) |

### `dbo.APPLICATION_SCORING`

แถว ~635,905 · PK `APP_SCORE_ID` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `APP_SCORE_ID` 🔑 | int | 0 | 20,000 | 1577 → 415685 |
| `APP_ID` | int | 0 | 14,089 | 150269 → 391150 |
| `STATUS_ID` | int | 0 | 2 | 2 (56%) / 5 (44%) |
| `ORDERS` | int | 0 | 12 | 1 (56%) / 2 (25%) / 3 (11%) / 4 (4%) / 5 (2%) / 6 (1%) / 7 (0%) / 8 (0%) |
| `APP_SCORE_DATE` | datetime | 0 | 20,000 | 2022-05-06 16:43:09 → 2025-05-16 13:51:44 |
| `SUM_SCORE` | int | 0 | 60 | 612 → 691 |
| `BAND` | int | 0 | 5 | 2 (33%) / 3 (22%) / 4 (18%) / 5 (14%) / 1 (12%) |

### `dbo.CONTRACT_WRITE_OFF`

แถว ~18,980 · PK `CONTRACT_NUMBER` · ตัวอย่าง 18,980 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `CONTRACT_NUMBER` 🔑 | nvarchar(20) | 0 | 18,980 | digits_only 100% · len ~7 |
| `CUSTOMER_NAME` 🔒 | nvarchar(200) | 0 | 18,968 | thai 100% · len ~22 |
| `OST_AMOUNT` | decimal | 0 | 12,924 | 417.45 → 364365.63 |
| `OST_VAT` | decimal | 0 | 12,266 | 29.22 → 25505.47 |
| `OST_SUM_VAT` | decimal | 0 | 12,919 | 446.67 → 389871.1 |
| `COLLECT` | decimal | 0 | 13 | 550.0 (65%) / 500.0 (10%) / 450.0 (8%) / 250.0 (4%) / 350.0 (3%) / 150.0 (3%) / 600.0 (2%) / 50.0 (2%) |
| `PENALTY` | decimal | 0 | 8 | 600.0 (79%) / 300.0 (5%) / 500.0 (4%) / 400.0 (4%) / 200.0 (3%) / 700.0 (2%) / 100.0 (2%) / 0.0 (0%) |
| `COLLECT_PENALTY` | decimal | 0 | 23 | 0.0 → 1200.0 |
| `OST_SUM_FINAL` | decimal | 0 | 13,472 | 546.67 → 391021.1 |
| `CREATE_BY` | nvarchar(200) | 0 | 2 | SYSTEM (100%) / K2admin (0%) |
| `CREATE_DATE` | datetime | 0 | 72 | 2024-01-22 11:08:51 → 2026-11-17 23:00:00 |
| `UPDATE_BY` | nvarchar(200) | 97 | 1 | K2admin (100%) |
| `UPDATE_DATE` | datetime | 94 | 2 | 2024-02-20 00:00:00 → 2026-08-27 13:57:59 |
| `STATUS_ID` | int | 0 | 3 | 62 (57%) / 56 (27%) / 63 (16%) |
| `LEGAL_ID` | int | 100 | 0 |  |
| `LEGAL_DATE` | datetime | 100 | 0 |  |

### `dbo.SETUP_PARTNER`

แถว ~6 · PK `PARTNER_ID` · ตัวอย่าง 6 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `PARTNER_ID` 🔑 | int | 0 | 6 | 1024 (17%) / 1026 (17%) / 1027 (17%) / 1028 (17%) / 1029 (17%) / 1030 (17%) |
| `ADDRESS_NON_ID` 🔒 | int | 17 | 5 |  |
| `PARTNER_CODE` | nvarchar(20) | 67 | 2 | D20201025 (50%) / D20201027 (50%) |
| `PARTNER_TYPE` | int | 33 | 1 | 1.0 (100%) |
| `PARTNER_NAME` 🔒 | nvarchar(200) | 33 | 4 | thai 100% · len ~31 |
| `PHONE` 🔒 | nvarchar(15) | 67 | 2 | digits_only 100% · len ~9 |
| `FAX` 🔒 | nvarchar(15) | 67 | 2 | digits_only 100% · len ~9 |
| `EMAIL` 🔒 | nvarchar(80) | 67 | 2 | email 100% · len ~26 |
| `LINEID` 🔒 | nvarchar(80) | 67 | 2 | len ~6 |
| `FACEBOOK` | nvarchar(80) | 67 | 2 | comseven (50%) / prime (50%) |
| `WEBSITE` | nvarchar(80) | 67 | 2 | www.comseven.com (50%) / www.prime.com (50%) |
| `REGIST_NO` | nvarchar(15) | 33 | 4 | id13 100% · digits_only 100% · len ~13 |
| `REGISTER_DATE` | date | 33 | 4 | 2004-02-27 (25%) / 2005-04-27 (25%) / 1987-06-10 (25%) / 2013-10-04 (25%) |
| `CAPITAL` | float | 67 | 2 | 300000000.0 (50%) / 39200000.0 (50%) |
| `CAPITAL_PAY` | float | 67 | 2 | 300000000.0 (50%) / 39200000.0 (50%) |
| `BUSINESS_YEAR` | int | 83 | 1 | 16.0 (100%) |
| `PRODUCT_BRAND1` | int | 100 | 0 |  |
| `PRODUCT_BRAND2` | int | 100 | 0 |  |
| `PRODUCT_BRAND3` | int | 100 | 0 |  |
| `PRODUCT_BRAND4` | int | 100 | 0 |  |
| `INCOME` | float | 83 | 1 | 1500000.0 (100%) |
| `PRINCIPLE` | float | 83 | 1 | 1500000.0 (100%) |
| `EXPENSE` | float | 83 | 1 | 5000000.0 (100%) |
| `NET_PROFIT` | float | 83 | 1 | 2500000.0 (100%) |
| `HP_AMOUNT` | float | 83 | 1 | 50000000.0 (100%) |
| `HP_NUMBER` | int | 83 | 1 | 10000.0 (100%) |
| `DIRECTOR_NAME01` | nvarchar(100) | 67 | 2 | นายศิริพงษ์ สมบัติศิริ (50%) / นายมาดี สุธัมมะ (50%) |
| `DIRECTOR_NAME02` | nvarchar(100) | 67 | 2 | นายสุระ คณิตทวีกุล (50%) / นายขจรเกียรติ โคสิตานนท์ (50%) |
| `DIRECTOR_NAME03` | nvarchar(100) | 67 | 2 | นายคัชพล จุลชาต (50%) / นางสาวพัชรา เตมานุวัตร์ (50%) |
| `DIRECTOR_NAME04` | nvarchar(100) | 67 | 2 | นายกฤชวัฒน์ วรวานิช (50%) / นายสุระ คณิตทวีกุล (50%) |
| `DIRECTOR_NAME05` | nvarchar(100) | 67 | 2 | นายคงศักด์ิ บรรณาสืิตย์กุล (50%) / นางสาวพรเพ็ญ แก้วสุรพล (50%) |
| `DIRECTOR_APR` | nvarchar | 83 | 1 | ลงนามสองท่านขึ้นไป (100%) |
| `REGIS_BOOK_FILE` 🔒 | nvarchar | 83 | 1 | thai 100% · len ~100 |
| `BANK_STATE_FILE` 🔒 | nvarchar | 83 | 1 | len ~57 |
| `CONTRACT_NAME` 🔒 | nvarchar(200) | 100 | 0 |  |
| `CONTRACT_EMAIL` 🔒 | nvarchar(200) | 100 | 0 |  |
| `CONTRACT_PHONE` 🔒 | nvarchar(10) | 100 | 0 |  |
| `CONTRACT_LINEID` 🔒 | nvarchar(200) | 100 | 0 |  |
| `CONTRACT_FACEBOOKID` | nvarchar(200) | 100 | 0 |  |
| `CONTRACT_TIME` | datetime | 100 | 0 |  |
| `PAY_TYPE` | int | 33 | 2 | 1.0 (75%) / 2.0 (25%) |
| `PAY_BANK` | nvarchar(100) | 33 | 3 | กสิกรไทย (50%) / ไทยพานิชย์ (25%) / ธนาคารกรุงเทพ (25%) |
| `PAY_BANK_BRANCH` | nvarchar(100) | 33 | 4 | ราชดำริ (25%) / บางกะดี (ปทุมธานี) (25%) / พันธุ์ทิพย์ ประตูน้ำ (25%) / เอสพละนาด (25%) |
| `PAY_ACCOUNT` | nvarchar(20) | 33 | 4 | 0421130779 (25%) / 3293017018 (25%) / 6222002700 (25%) / 8770123019 (25%) |
| `EFFECTIVE_DATE` | date | 33 | 4 | 2020-05-30 (25%) / 2020-09-01 (25%) / 2015-08-24 (25%) / 2011-01-20 (25%) |
| `END_DATE` | date | 100 | 0 |  |
| `NOTICE_EMAIL` 🔒 | nvarchar(200) | 83 | 1 | email 100% · len ~22 |
| `NOTICE_MONTH` | nvarchar(5) | 67 | 2 | 90 (50%) / 10 (50%) |
| `REMARK` 🔒 | nvarchar | 83 | 1 | thai 100% · len ~5 |
| `STATUS_ID` | int | 33 | 1 | 6.0 (100%) |
| `CREATE_DATE` | datetime | 50 | 3 | 2020-05-30 12:25:32 → 2025-03-10 00:00:00 |
| `UPDATE_DATE` | datetime | 67 | 2 | 2020-05-30 12:54:34 → 2020-08-26 09:06:51 |
| `NAME_MAKE` 🔒 | nvarchar(200) | 33 | 2 | len ~10 |

### `dbo.SETUP_PARTNER_BRANCH`

แถว ~1,942 · PK `P_BRANCH_ID` · ตัวอย่าง 1,942 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `P_BRANCH_ID` 🔑 | int | 0 | 1,942 | 1062 → 3051 |
| `PARTNER_ID` | int | 0 | 4 | 1024 (98%) / 1030 (1%) / 1029 (1%) / 1026 (0%) |
| `P_BRANCH_CODE` | nvarchar(20) | 0 | 1,931 | digits_only 93% · len ~4 |
| `BRANCH_TYPE` | nvarchar(200) | 1 | 12 | 2 (72%) / 3 (10%) / 6 (5%) / 10 (4%) / 5 (2%) / 13 (2%) / 8 (2%) / 7 (1%) |
| `BRANCH_NAME` 🔒 | nvarchar(200) | 0 | 1,935 | len ~37 |
| `BRANCH_ADDRESS` 🔒 | nvarchar | 0 | 1,838 | thai 99% · len ~89 |
| `SALLLER_PHONE` 🔒 | nvarchar(15) | 12 | 1,611 | mobile 91% · digits_only 7% · len ~11 |
| `CALLCENTER_PHONE` 🔒 | nvarchar(15) | 66 | 333 | mobile 15% · len ~6 |
| `FAX_PHONE` 🔒 | nvarchar(15) | 68 | 3 | len ~0 |
| `EMAIL` 🔒 | nvarchar(100) | 8 | 489 | email 79% · len ~16 |

### `dbo.BANK_IMPRORT`

แถว ~4,706,201 · PK `id` · ตัวอย่าง 20,000 แถว (random pages (TABLESAMPLE))

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id` 🔑 | int | 0 | 20,000 | 213 → 4867832 |
| `bank_No` | nvarchar(50) | 0 | 17,024 | digits_only 100% · len ~5 |
| `bank_CustomerName` | nvarchar(50) | 0 | 19,221 | thai 63% · len ~18 |
| `bank_Ref1` | nvarchar(50) | 0 | 18,891 | digits_only 100% · len ~7 |
| `bank_Ref2` | nvarchar(50) | 0 | 64 | digits_only 100% · len ~1 |
| `bank_Amount` | nvarchar(50) | 0 | 8,688 | digits_only 22% · len ~6 |
| `bank_Bm` | nvarchar(50) | 0 | 794 | digits_only 99% · len ~1 |
| `bank_Code` | nvarchar(50) | 0 | 7 | NET (99%) / ENET (1%) / K-MPay (0%) / 0 (0%) / MBD (0%) / 5205 (0%) / CSH (0%) |
| `bank_accountNumber` 🔒 | nvarchar(50) | 0 | 8 | len ~12 |
| `bank_remark` 🔒 | nvarchar | 100 | 0 |  |
| `bank_etc1` | nvarchar(50) | 100 | 0 |  |
| `bank_etc2` | nvarchar(50) | 100 | 0 |  |
| `bank_etc3` | nvarchar(50) | 100 | 0 |  |
| `bank_Time` | time | 0 | 16,613 | len ~8 |
| `bnak_Date` | date | 0 | 423 | len ~10 |
| `Createdate` | nvarchar(50) | 0 | 6 | SCB (99%) / KBANK (0%) / 079-3-07154-8 (0%) / KTB (0%) / BAY (0%) / BBL (0%) |
| `Import_Datetime` | datetime | 38 | 205 | 2024-01-02 07:57:28 → 2026-11-17 07:30:27 |

## ตารางทั้งหมด (เรียงตามจำนวนแถว)

ตารางที่ไม่ได้ profile ดูคอลัมน์ได้ที่ `_data/columns.csv` · index ที่ `_data/indexes.csv` · ชื่อขึ้นต้น backup / tmp / test / log มักเป็นของชั่วคราว

| ตาราง | ชนิด | แถว | คอลัมน์ | PK |
|---|---|--:|--:|---|
| `dbo.CreditScrolling_Logs_Contract` | TABLE | 264,149,616 | 15 | CreditScrolling_Logs_Contract_ID |
| `dbo.ACCOUNT` | TABLE | 27,433,033 | 16 | ACCOUNT_ID |
| `dbo.COLLECTION_OD` | TABLE | 25,124,003 | 33 |  |
| `dbo.TTP_VOUCHER_DETAIL` | TABLE | 16,128,177 | 22 | SEQ_ID |
| `dbo.ACCOUNT_CHECK_GL` | TABLE | 14,120,139 | 19 | SEQ_ID |
| `dbo.TTP_VOUCHER_DETAIL_TEMP` | TABLE | 13,380,693 | 22 | SEQ_ID |
| `dbo.TRANSACTION_REPAY` | TABLE | 10,369,289 | 7 | TRANSACTION_ID |
| `dbo.TTP_OS_HPCUST_RPT` | TABLE | 9,884,306 | 27 | SEQ_ID |
| `dbo.LOG_SCB_BILLPAYMENT` | TABLE | 8,622,326 | 18 | Bill_ID |
| `dbo.LOG_SCB_BILLPAYMENT_AUTO` | TABLE | 7,381,840 | 8 | LOG_SCB_BILLPAYMENT_TID |
| `dbo.REPAYMENT_BACKUP` | TABLE | 6,715,722 | 47 |  |
| `dbo.ACCOUNT_RECEIVABLE` | TABLE | 6,000,312 | 11 | RECEIVABLE_ID |
| `dbo.CUSTOMER_CARD` | TABLE | 5,918,291 | 26 | ID |
| `dbo.TAX_INVOICE` | TABLE | 5,542,970 | 11 | TAX_INVOICE_ID |
| `dbo.REPAYMENT` | TABLE | 5,513,138 | 47 | REPAY_ID |
| `dbo.Temp_History_OD` | TABLE | 5,419,308 | 30 | ID |
| `dbo.TTP_VAT_RPT` | TABLE | 5,122,601 | 18 | SEQ_ID |
| `dbo.TTP_APPL_TRANS` | TABLE | 4,861,276 | 40 | SEQ_ID |
| `dbo.TTP_INV_BARCODE` | TABLE | 4,758,704 | 13 | SEQ_ID |
| `dbo.BANK_IMPRORT` | TABLE | 4,706,201 | 17 | id |
| `dbo.INVOICE` | TABLE | 4,679,343 | 24 | INVOICE_ID |
| `dbo.Report_Balance_defered_interest` | TABLE | 4,619,194 | 17 |  |
| `dbo.Report_outstanding_accounts_receivable` | TABLE | 4,612,828 | 17 |  |
| `dbo.Report_Aging` | TABLE | 4,400,592 | 31 |  |
| `dbo.ACCOUNT_BACKUP` | TABLE | 4,361,131 | 17 |  |
| `dbo.CONTACT_DEBT_COLLECTION` | TABLE | 3,601,922 | 14 | ID |
| `dbo.APPLICATION_SCORING_DETAIL` | TABLE | 3,179,524 | 8 | SCORING_DETAIL_ID |
| `dbo.ACCOUNT_GENERAL` | TABLE | 3,059,665 | 10 | GENERAL_ID |
| `dbo.PDF_FORM` | TABLE | 2,621,103 | 14 | PDF_ID |
| `dbo.LOGGED_EMAIL_LISTS` | TABLE | 2,418,448 | 15 | id |
| `dbo.UFUNDInterface` | TABLE | 2,376,738 | 12 | Interface_ID |
| `dbo.HCTI` | TABLE | 2,214,389 | 22 | id |
| `dbo.APPROVAL_HISTORY` | TABLE | 2,156,199 | 9 | APR_HISTORY_ID |
| `dbo.NCAP_PAYMENT` | TABLE | 2,028,719 | 6 |  |
| `dbo.CUSTOMER_CARD_BACKUP` | TABLE | 1,947,954 | 25 |  |
| `dbo.INSTALLMENT_PLAN` | TABLE | 1,850,935 | 15 |  |
| `dbo.LOGS_SEND_INET` | TABLE | 1,501,571 | 13 | SEQ_ID |
| `dbo.TTP_ACTIVITIES_LOG` | TABLE | 1,144,725 | 9 | SEQ_ID |
| `dbo.NCAP_STATUS` | TABLE | 1,048,575 | 5 | ID |
| `dbo.BANK_IMPRORT_BACKUP` | TABLE | 1,024,262 | 18 |  |
| `dbo.ADDRESS_PROSPECT_CUSTOMER` | TABLE | 1,005,978 | 80 | ADD_CUST_ID |
| `dbo.LOG_SEND_SMS` | TABLE | 885,909 | 20 | SMS_ID |
| `dbo.QUOTATION` | TABLE | 813,291 | 107 | QUOTATION_ID |
| `dbo.PROSPECT_CUSTOMER` | TABLE | 812,379 | 132 | PST_CUST_ID |
| `dbo.LOG_ReGenTAX` | TABLE | 722,708 | 5 | SEQ_ID |
| `dbo.RESERVER_REPAYMENT` | TABLE | 678,441 | 16 | RESERVER_ID |
| `dbo.TRANSACTION_REPAY_BACKUP_220116` | TABLE | 644,053 | 5 |  |
| `dbo.TRANSACTION_REPAY_220115` | TABLE | 643,805 | 5 |  |
| `dbo.RESERVER_REPAYMENT_BACKUP_20260924` | TABLE | 637,177 | 16 | RESERVER_ID |
| `dbo.APPLICATION_SCORING` | TABLE | 635,905 | 7 | APP_SCORE_ID |
| `dbo.TTP_CONTRACT_DUTY_RPT` | TABLE | 584,486 | 26 | SEQ_ID |
| `dbo.IMAGE_FILE` | TABLE | 566,854 | 44 | IMAGE_ID |
| `dbo.TAX_INVOICE_BACKUP` | TABLE | 564,215 | 12 |  |
| `dbo.APPROVAL_HISTORY_STATUS_DESC` | TABLE | 519,022 | 13 | AHSD_ID |
| `dbo.CUSTOMER_CARD_220116` | TABLE | 518,225 | 24 |  |
| `dbo.CUSTOMER_CARD_220115` | TABLE | 516,170 | 24 |  |
| `dbo.CONTACT` | TABLE | 505,496 | 9 | CONTACT_ID |
| `dbo.APPLICATION` | TABLE | 417,550 | 27 | APP_ID |
| `dbo.PERSON` | TABLE | 411,879 | 190 | PERSON_ID |
| `dbo.PRODUCT` | TABLE | 410,818 | 95 | PRODUCT_ID |
| `dbo.ADDRESS` | TABLE | 410,357 | 101 | ADDRESS_ID |
| `dbo.CHECKER` | TABLE | 409,998 | 44 | CHECKER_ID |
| `dbo.LOG_REPAIR_EFFECTIVE` | TABLE | 375,317 | 4 | LOG_ID |
| `dbo.CHECKER_GUARANTOR` | TABLE | 368,201 | 58 | CHECKER_ID |
| `dbo.CONTRACT_BACKUP` | TABLE | 338,210 | 28 |  |
| `dbo.RESERVER_REPAYMENT_TempNCB` | TABLE | 298,374 | 16 |  |
| `dbo.PURCHASE_ORDER` | TABLE | 294,280 | 18 | PO_ID |
| `dbo.CONTRACT_DUTY` | TABLE | 292,673 | 16 | DUTY_ID |
| `dbo.CONTRACT` | TABLE | 292,262 | 30 | CONTRACT_ID |
| `dbo.RECORD_RECEIPT_PAYMENT` | TABLE | 290,987 | 18 | REC_RP_ID |
| `dbo.PAYMENT` | TABLE | 290,925 | 24 | PAYMENT_ID |
| `dbo.TTP_CAC_RPT` | TABLE | 288,173 | 21 | SEQ_ID |
| `dbo.TTP_SMS_RESULT` | TABLE | 270,936 | 10 | SEQ_ID |
| `dbo.REPAYMENT_BACKUP_20220224` | TABLE | 268,120 | 46 |  |
| `dbo.CONTRACT_HISTORY_STATUS` | TABLE | 252,379 | 11 | HISTY_C_ID |
| `dbo.MT_PACKAGE_SIM_Backup` | TABLE | 251,599 | 9 |  |
| `dbo.LOG_PENALTY_COLLECT` | TABLE | 247,010 | 14 | LOG_ID |
| `dbo.TTP_QR_DOWN` | TABLE | 241,804 | 7 | QRD_ID |
| `dbo.PURCHASE_ORDER_BACKUP` | TABLE | 239,704 | 19 |  |
| `dbo.TTP_VAT_RPT_BACKUP` | TABLE | 233,689 | 19 |  |
| `dbo.NCB_testFormat` | TABLE | 230,556 | 33 |  |
| `dbo.REPAYMENT_BACKUP_220116` | TABLE | 225,698 | 46 |  |
| `dbo.REPAYMENT_BACKUP_220115` | TABLE | 211,319 | 46 |  |
| `dbo.TAX_INVOICE_BACKUP_220116` | TABLE | 194,638 | 11 |  |
| `dbo.TAX_INVOICE_220115` | TABLE | 194,396 | 11 |  |
| `dbo.backup_LOG_SCB_BILLPAYMENT` | TABLE | 191,873 | 20 |  |
| `dbo.HISTORY_RESERVER` | TABLE | 170,820 | 13 | SEQ_ID |
| `dbo.COLLECTION_OD_ASSIGNMENT` | TABLE | 162,635 | 56 |  |
| `dbo.RESERVER_REPAYMENT_BACKUP` | TABLE | 151,185 | 17 |  |
| `dbo.Outsource_Credit_Scoring` | TABLE | 141,488 | 31 | SCORING_ID |
| `dbo.LOG_SendAPI` | TABLE | 134,699 | 7 | SEQ_ID |
| `dbo.NCAP_INFORMATION` | TABLE | 132,630 | 41 |  |
| `dbo.LOG_SCB_DOWNPAYMENT` | TABLE | 116,119 | 23 | PAYMENT_ID |
| `dbo.Temp_IMPORT_CF_PO` | TABLE | 109,858 | 9 | SEQ_ID |
| `dbo.APPLICATION_BACKUP` | TABLE | 107,034 | 26 |  |
| `dbo.QUOTATION_BACKUP` | TABLE | 102,828 | 64 |  |
| `dbo.20241218_MIS_FD_CustCard` | TABLE | 98,289 | 10 |  |
| `dbo.ACCOUNT_LOG` | TABLE | 93,225 | 11 | ID |
| `dbo.CUSTOMER_CARD_TEMP` | TABLE | 89,706 | 26 | ID |
| `dbo.MDM_HISTORY_APPLE` | TABLE | 87,295 | 11 | MDM_ID |
| `dbo.ASSETS_INFORMATION_PFUND_BACKUP` | TABLE | 84,295 | 28 |  |
| `dbo.TTP_STOCK_MOVEMENT` | TABLE | 81,567 | 13 | SEQ_ID |
| `dbo.STATEMENT_FILE_PASSWORD` | TABLE | 79,067 | 5 | ID |
| `dbo.TEMP_UNLOCK_UFUND` | TABLE | 77,293 | 10 | SEQ_ID |
| `dbo.TTP_VOUCHER_SUMMARY` | TABLE | 77,110 | 15 | SEQ_ID |
| `dbo.TTP_FIN_RECEIPT_RPT` | TABLE | 70,378 | 29 | SEQ_ID |
| `dbo.QUOTATION_20220105` | TABLE | 69,644 | 2 |  |
| `dbo.PROSPECT_CUSTOMER_20220105` | TABLE | 69,600 | 4 |  |
| `dbo.QUOTATION_20220104` | TABLE | 69,382 | 62 | QUOTATION_ID |
| `dbo.PROSPECT_CUSTOMER_20220104` | TABLE | 69,338 | 49 | PST_CUST_ID |
| `dbo.REPORT_CUSTOMER_CARD_2023_3` | TABLE | 68,062 | 15 |  |
| `dbo.TTP_INV_BARCODE_BACKUP` | TABLE | 67,386 | 14 |  |
| `dbo.INVOICE_BACKUP` | TABLE | 66,513 | 25 |  |
| `dbo.REPORT_CUSTOMER_CARD_2023_2` | TABLE | 65,693 | 15 |  |
| `dbo.LOG_ACCOUNT_ROUNDING` | TABLE | 65,188 | 7 | SEQ_ID |
| `dbo.LOGS_EMAIL_OTP` | TABLE | 64,822 | 10 | OTP_ID |
| `dbo.TTP_CONT_APPL_RPT` | TABLE | 62,833 | 22 | SEQ_ID |
| `dbo.CUSTOMER_CARD_Dept` | TABLE | 52,860 | 24 | ID |
| `dbo.REPORT_CUSTOMER_CARD_2023_4` | TABLE | 41,755 | 15 |  |
| `dbo.TTP_ACCESS_TOKEN` | TABLE | 39,901 | 5 | SEQ_ID |
| `dbo.MT_FACULTY` | TABLE | 39,509 | 7 | MT_FACULTY_ID |
| `dbo.TTP_APPL_PAYMENT` | TABLE | 38,463 | 37 | SEQ_ID |
| `dbo.LOG_EditCustomerInfo` | TABLE | 36,467 | 12 | id |
| `dbo.MT_DownPercent_BACKUP` | TABLE | 32,952 | 28 |  |
| `dbo.HISTORY_RQ_REJECT_APP` | TABLE | 31,197 | 11 | RQ_REJECT_ID |
| `dbo.TRANSACTION_CONTRACT_WRITE_OFF` | TABLE | 30,646 | 8 | TRAN_CONT_WO_ID |
| `dbo.HISTORY_GENERATE` | TABLE | 29,447 | 6 | HIS_GEN_ID |
| `dbo.LOGS_CALL_API` | TABLE | 27,932 | 5 | ID |
| `dbo.LOG_PO_Manage` | TABLE | 25,392 | 9 | LOG_ID |
| `dbo.BANK_IMPRORT_SCB` | TABLE | 25,097 | 17 | id |
| `dbo.GUARANTOR_ATTACHMENT` | TABLE | 24,010 | 8 | ATTACH_ID |
| `dbo.HISTORY_CALCULATE_CLOSE_CONTRACT` | TABLE | 22,184 | 22 | ID |
| `dbo.HISTORY_CALULATE_TERMINATE` | TABLE | 21,343 | 40 | ID |
| `dbo.LOG_ASSETS_INFORMATION` | TABLE | 20,851 | 29 | ID |
| `dbo.CONTRACT_WRITE_OFF` | TABLE | 18,980 | 16 | CONTRACT_NUMBER |
| `dbo.BLACKLIST` | TABLE | 18,392 | 12 | BLACKLIST_ID |
| `dbo.LOGS_BLACKLIST` | TABLE | 18,369 | 17 | LOGS_BLACKLIST_ID |
| `dbo.PDF_NOTICE` | TABLE | 17,903 | 8 | PDF_NOTICE_ID |
| `dbo.INSURANCE_DATA` | TABLE | 17,676 | 26 | INS_ID |
| `dbo.Temp_Phone` | TABLE | 17,495 | 1 |  |
| `dbo.Temp_QR_Down` | TABLE | 17,449 | 4 | TEMP_QR_DOWN_ID |
| `dbo.TTP_BILLPAY_IMP` | TABLE | 17,335 | 21 | SEQ_ID |
| `dbo.PROSPECT_GUARANTOR` | TABLE | 17,139 | 39 | PST_GUAR_ID |
| `dbo.PERFORMANCE_CALLPHONE` | TABLE | 16,635 | 10 | PERFORMANCE_ID |
| `dbo.TEMP_DATA_AUTO_BILL_PAYMENT` | TABLE | 16,206 | 4 | SEQ_ID |
| `dbo.PRODUCT_BACKUP` | TABLE | 15,263 | 96 |  |
| `dbo.LineMessageLogs` | TABLE | 15,120 | 8 | id |
| `dbo.BILLPAY` | TABLE | 13,574 | 13 | ID |
| `dbo.LOG_REJECT` | TABLE | 13,535 | 9 |  |
| `dbo.RESERVER_REPAYMENT_BACKUP_220116` | TABLE | 13,375 | 16 |  |
| `dbo.RESERVER_REPAYMENT_BACKUP_220115` | TABLE | 13,375 | 16 |  |
| `dbo.LOG_Person_Data` | TABLE | 13,372 | 24 | ID |
| `dbo.LOG_EDIT_QUOTATION` | TABLE | 13,104 | 10 | LOG_ID |
| `dbo.MT_PACKAGE_SIM` | TABLE | 13,018 | 9 | PACKAGE_ID |
| `dbo.SETUP_CREDIT_LIMIT_DETAIL` | TABLE | 12,995 | 8 | CMT_DET_ID |
| `dbo.GUARANTOR` | TABLE | 12,911 | 43 | GUAR_ID |
| `dbo.ADDRESS_GUARANTOR` | TABLE | 12,905 | 79 | ADD_GUAR_ID |
| `dbo.HISTORY_CALULATE_TERMINATE_BACKUP` | TABLE | 11,793 | 41 |  |
| `dbo.RESERVER_REPAYMENT_20211222` | TABLE | 10,865 | 16 |  |
| `dbo.TRANSACTION_REPAY_BACKUP` | TABLE | 10,301 | 6 |  |
| `dbo.ASSETS_INFORMATION_BACKUP` | TABLE | 10,231 | 27 |  |
| `dbo.TTP_XBANK_LOG` | TABLE | 9,501 | 17 | SEQ_ID |
| `dbo.ACCOUNT_RECEIVABLE_BACKUP` | TABLE | 9,373 | 12 |  |
| `dbo.INSURANCE_DATA_TEMP` | TABLE | 9,372 | 32 | INS_TEMP_ID |
| `dbo.LOG_RETURN_REPAYMENT` | TABLE | 7,985 | 24 | ID |
| `dbo.PDF_FORM_BACKUP` | TABLE | 7,797 | 13 |  |
| `dbo.TTP_JOB_MONITOR` | TABLE | 7,781 | 6 | SEQ_ID |
| `dbo.MT_POST_CODE` | TABLE | 7,537 | 3 | POST_CODE_ID, SUB_DISTRICT_ID |
| `dbo.TTA_SUB_DISTRICT` | TABLE | 7,537 | 12 | SEQ_ID |
| `dbo.MT_SUB_DISTRICT` | TABLE | 7,436 | 3 | SUB_DISTRICT_ID |
| `dbo.LOG_REPAYMENT_RESEVER` | TABLE | 7,325 | 20 | ID |
| `dbo.PAYMENT_BACKUP` | TABLE | 7,125 | 25 |  |
| `dbo.REPAYMENT_Dept` | TABLE | 6,573 | 46 | REPAY_ID |
| `dbo.LOG_MT_SERIES` | TABLE | 6,501 | 12 | ID |
| `dbo.CONTRACT_WRITE_OFF_BackUP` | TABLE | 6,044 | 17 |  |
| `dbo.MT_DownPercent` | TABLE | 5,835 | 27 | CATEGORY_ID, MT_UNIVERSITY_ID, MT_FACULTY_ID, SERIES_ID |
| `dbo.INSURANCE_DATA_Backup` | TABLE | 5,396 | 27 |  |
| `dbo.CONTRACT_DUTY_BACKUP` | TABLE | 5,369 | 17 |  |
| `dbo.ADDRESS_PROSPECT_GUARANTOR` | TABLE | 5,315 | 79 | ADD_PST_GUAR_ID |
| `dbo.ASSETS_INFORMATION` | TABLE | 4,919 | 26 | ASSET_ID |
| `dbo.RECORD_RECEIPT_PAYMENT_BACKUP` | TABLE | 4,464 | 19 |  |
| `dbo.MT_HP_TRADE_IN_CAMPAIGN_Backup` | TABLE | 3,734 | 11 |  |
| `dbo.LOG_SIGNATURE` | TABLE | 3,642 | 7 | SIG_ID |
| `dbo.ACCOUNT_200917_1045` | TABLE | 3,585 | 16 |  |
| `dbo.EFFECTIVE_RATE` | TABLE | 3,360 | 4 | EIR_ID |
| `dbo.ADDRESS_Dept` | TABLE | 3,273 | 81 | ADDRESS_ID |
| `dbo.PRODUCT_Dept` | TABLE | 3,273 | 62 | PRODUCT_ID |
| `dbo.INVOICE_Dept` | TABLE | 3,273 | 24 | INVOICE_ID |
| `dbo.PERSON_Dept` | TABLE | 3,273 | 109 | PERSON_ID |
| `dbo.CONTRACT_Dept` | TABLE | 3,273 | 23 | CONTRACT_ID |
| `dbo.ACCOUNT_LOG_BK20230809` | TABLE | 3,186 | 11 | ID |
| `dbo.MT_COLOR` | TABLE | 3,178 | 5 | MT_COLOR_ID |
| `dbo.LOG_PROSPECT_GUARANTOR_NOTPASS` | TABLE | 3,009 | 39 | LOG_ID |
| `dbo.CUSTOMER_CARD_TEMP_REPAIR` | TABLE | 2,895 | 10 | No |
| `dbo.LOG_RESEND_SMS` | TABLE | 2,877 | 7 | Log_Resend_ID |
| `dbo.LOG_RETRY_FLOW` | TABLE | 2,840 | 5 | LogID |
| `dbo.CUSTOMER_CARD_TEMP_REPAIR_2_3` | TABLE | 2,838 | 10 |  |
| `dbo.LOG_MT_SUB_SERIES` | TABLE | 2,639 | 13 | ID |
| `dbo.MT_UTM` | TABLE | 2,496 | 13 | UTM_ID |
| `dbo.MT_SUB_SERIES` | TABLE | 2,236 | 7 | SUB_SERIES_ID |
| `dbo.AR_CUSTOMER_CARD_2023_4` | TABLE | 2,148 | 12 |  |
| `dbo.CREDIT_NOTE` | TABLE | 2,121 | 17 | CREDIT_NOTE_ID |
| `dbo.TEMP_GEN_PDF_TERMINATE` | TABLE | 2,080 | 21 | ID |
| `dbo.TTP_VAT_RPT_BAK` | TABLE | 1,960 | 18 |  |
| `dbo.BAK_VAT_RPT` | TABLE | 1,960 | 18 |  |
| `dbo.122020` | TABLE | 1,960 | 14 |  |
| `dbo.SETUP_PARTNER_BRANCH` | TABLE | 1,942 | 10 | P_BRANCH_ID |
| `dbo.SETUP_COMPANY_BRANCH` | TABLE | 1,941 | 15 | COMP_BRANCH_ID |
| `dbo.LOG_EDIT_PROSPECT_CUSTOMER` | TABLE | 1,793 | 9 | LOG_ID |
| `dbo.LOG_PROGRESS_PROSPEC` | TABLE | 1,685 | 5 | LOG_ID |
| `dbo.SETUP_COMPANY_BRANCH_BACKUP` | TABLE | 1,563 | 15 |  |
| `dbo.MT_SERIES` | TABLE | 1,442 | 8 | SERIES_ID |
| `dbo.MT_COLOR_BACKUP` | TABLE | 1,374 | 6 |  |
| `dbo.LOG_EDIT_APPLICATION` | TABLE | 1,354 | 10 | LOG_ID |
| `dbo.MT_INSURE_BACKUP` | TABLE | 1,310 | 17 |  |
| `dbo.TTP_PARAMETER_DATA` | TABLE | 1,287 | 21 | SEQ_ID |
| `dbo.CUSTOMER_CARD_TEST` | TABLE | 1,227 | 24 | ID |
| `dbo.APPROVAL_HISTORY_Backup` | TABLE | 1,188 | 10 |  |
| `dbo.PERSON_PHONE_DUP` | TABLE | 1,175 | 5 | ID |
| `dbo.MT_UNIVERSITY_NAME` | TABLE | 1,150 | 8 | MT_UNIVERSITY_ID |
| `dbo.LOG_MT_INSURE` | TABLE | 1,121 | 22 | ID |
| `dbo.MT_HP_TRADE_IN_CAMPAIGN` | TABLE | 1,083 | 10 | HP_TRADE_IN_ID |
| `dbo.LOG_CA_STATUS_REASON` | TABLE | 1,076 | 12 | ID |
| `dbo.TTP_CONTRACT_DUTY_RPT_BACKUP` | TABLE | 1,006 | 27 |  |
| `dbo.ASSETS_INFORMATION_PFUND` | TABLE | 974 | 27 | ASSET_ID |
| `dbo.LOG_EDT_KeySerial_AssetDeliver_IMG` | TABLE | 973 | 12 | ID |
| `dbo.TTA_DISTRICT` | TABLE | 928 | 11 | SEQ_ID |
| `dbo.MT_DISTRICT` | TABLE | 928 | 3 | DISTRICT_ID |
| `dbo.MT_SUB_SERIES_BACKUP` | TABLE | 876 | 8 |  |
| `dbo.CUSTOMER_CARD_TEMP1` | TABLE | 675 | 26 | ID |
| `dbo.LOGGED_EMAIL_HEADER` | TABLE | 667 | 6 | id |
| `dbo.ZZ_PRODUCT_K2_ITOS_mapping` | TABLE | 593 | 12 |  |
| `dbo.LOG_MT_UNIVERSITY_NAME` | TABLE | 561 | 14 | ID |
| `dbo.LOG_MT_COLOR` | TABLE | 539 | 11 | ID |
| `dbo.K2_user` | TABLE | 535 | 3 | id |
| `dbo.backup_LOG_SCB_BILLPAYMENT_AUTO` | TABLE | 519 | 9 |  |
| `dbo.LEGAL_INACTIVECONTRACT_BAC` | TABLE | 488 | 33 |  |
| `dbo.TEMP_DATA_TAXINVOICE` | TABLE | 484 | 29 | ID |
| `dbo.LOG_CA_STATUS_DESCRIPTION` | TABLE | 461 | 12 | ID |
| `dbo.LEGAL_INACTIVECONTRACT` | TABLE | 453 | 33 |  |
| `dbo.PROSPECT_CUSTOMER_20220208` | TABLE | 449 | 50 |  |
| `dbo.TRANSACTION_CREDIT_NOTE` | TABLE | 440 | 10 | TRANSACTION_ID |
| `dbo.MT_RSM_ASM_Backup` | TABLE | 427 | 4 |  |
| `dbo.MT_RSM_ASM` | TABLE | 427 | 3 |  |
| `dbo.MT_INSURE_REVENUE_BACKUP` | TABLE | 420 | 7 | ID |
| `dbo.MT_INSURE_REVENUE` | TABLE | 420 | 7 | ID |
| `dbo.PERSON_BACKUP` | TABLE | 406 | 111 |  |
| `dbo.SETUP_COMPANY_BRANCH_BK_20220721` | TABLE | 401 | 15 |  |
| `dbo.MT_INSURE` | TABLE | 366 | 16 | INSURE_ID |
| `dbo.MT_SERIES_BACKUP` | TABLE | 349 | 6 |  |
| `dbo.LOG_EDIT_PERSON` | TABLE | 332 | 9 | LOG_ID |
| `dbo.CONTRACT_ATTACHED` | TABLE | 295 | 24 | CTA_ID |
| `dbo.Temp_TAX_Down0` | TABLE | 269 | 11 | TAX_ID |
| `dbo.INSURANCE_INFORM` | TABLE | 269 | 6 | INS_INFORM_ID |
| `dbo.HISTORY_CALULATE_CLOSE_CONTRACT_BACKUP` | TABLE | 250 | 23 |  |
| `dbo.ASSETS_INFORMATION_REF` | TABLE | 238 | 11 | ID |
| `dbo.HPAP_CUST_BALANCE` | TABLE | 219 | 12 | SEQ_ID |
| `dbo.CA_STATUS_REASON` | TABLE | 218 | 15 | STR_ID |
| `dbo.MT_DownPercent_AKETEST` | TABLE | 215 | 27 | CATEGORY_ID, MT_UNIVERSITY_ID, MT_FACULTY_ID, SERIES_ID |
| `dbo.LEGAL_INACTIVECONTRACT_BAK` | TABLE | 209 | 25 | CONTRACT_NUMBER |
| `dbo.TTP_CAC_RPT_BACKUP` | TABLE | 163 | 22 | SEQ_ID |
| `dbo.PROSPECT_CUSTOMER_Backup` | TABLE | 163 | 56 |  |
| `dbo.EMPLOYEE` | TABLE | 152 | 32 | EMP_ID |
| `dbo.RECORD_RECEIPT_PAYMENT_200917_1041` | TABLE | 143 | 18 |  |
| `dbo.Temp_Log_SP_GEN_INVOICE` | TABLE | 142 | 10 | ID |
| `dbo.Temp_log_SP_HISTORY_OD` | TABLE | 142 | 8 | ID |
| `dbo.NationalCreditBureau` | TABLE | 136 | 66 | ID |
| `dbo.CIF_PERSON` | TABLE | 134 | 48 | CIF_PERSON_ID |
| `dbo.IMAGE_FILE_Recovery` | TABLE | 130 | 20 |  |
| `dbo.LTO_MT_BusinessType` | TABLE | 120 | 3 | LTO_BSN_Type_ID |
| `dbo.HPAP_CUSTOMER_DETL` | TABLE | 119 | 99 | SEQ_ID |
| `dbo.TEMP_DATA_RECAL` | TABLE | 115 | 17 | SEQ |
| `dbo.MT_INSURE_BACKUPV3` | TABLE | 102 | 16 | INSURE_ID |
| `dbo.20250211_MIS_CustCard` | TABLE | 102 | 12 |  |
| `dbo.Temp_Log_GEN_INVOICEWITHBARCODE` | TABLE | 102 | 14 |  |
| `dbo.HPAP_CUSTOMER_MAST` | TABLE | 100 | 25 | SEQ_ID |
| `dbo.MT_COLLECTION_COLLECTOR` | TABLE | 100 | 8 | CURRENT_DUE_DATE, EMP_Code |
| `dbo.EFFECTIVE_RATE_PFUND` | TABLE | 98 | 4 | EIR_ID |
| `dbo.HPAP_CUSTOMER_SOCIAL` | TABLE | 95 | 9 | SEQ_ID |
| `dbo.IMAGE_FILE_BACKUP` | TABLE | 91 | 20 |  |
| `dbo.MT_INSURE_BACKUPV2` | TABLE | 84 | 16 | INSURE_ID |
| `dbo.RECORD_RECEIPT_PAYMENT_MISSING_AUG20` | TABLE | 79 | 11 |  |
| `dbo.NCB_CONTRACT_CLOSED` | TABLE | 78 | 12 | ID |
| `dbo.Temp_OD_Ratio_Unit_Balance` | TABLE | 77 | 16 | Unit_ID |
| `dbo.Temp_OD_Ratio_Amount_Balance` | TABLE | 77 | 16 | Amount_ID |
| `dbo.MT_PROVINCE` | TABLE | 77 | 3 | PROVINCE_ID |
| `dbo.TTA_PROVINCE` | TABLE | 77 | 11 | SEQ_ID |
| `dbo.MT_OCCUPATION_Backup` | TABLE | 69 | 11 |  |
| `dbo.PERSON_20220208` | TABLE | 67 | 110 |  |
| `dbo.CA_STATUS_DESCRIPTION` | TABLE | 61 | 15 | STD_ID |
| `dbo.MT_STATUS` | TABLE | 61 | 2 | HP_STA_ID |
| `dbo.HISTORY_RETURN_ASSETS` | TABLE | 60 | 7 | HISTY_RETURN_ID |
| `dbo.SETUP_PRODUCT_CONDITION_DETAIL_BACKUP` | TABLE | 60 | 9 |  |
| `dbo.CpuUsageLogs` | TABLE | 56 | 7 | id |
| `dbo.HPAP_CUST_CONTRACT` | TABLE | 54 | 14 | SEQ_ID |
| `dbo.MT_REWORK_TOPIC_KEY` | TABLE | 53 | 8 | KEY_ID |
| `dbo.TTP_BILLPAY_RESULT_IMP` | TABLE | 50 | 12 | SEQ_ID |
| `dbo.SETUP_APPROVAL_HISTORY` | TABLE | 50 | 7 | APR_HISTORY_ID |
| `dbo.INSURANCE_DATA_TEMP_Backup` | TABLE | 50 | 33 |  |
| `dbo.MT_Icare_InsurancePercent` | TABLE | 46 | 14 | ID |
| … อีก 411 ตาราง (แถวน้อย) | | | | ดู `tables.csv` |

[[DB Catalog]] · [[K2 - Query Guide]] · [[K2 - Lookups]]
