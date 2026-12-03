# EV7 Taxi DB - Lookups

> **สร้างอัตโนมัติ** · ตาราง lookup เล็ก (≤ 500 แถว) ทั้งตาราง ไม่รวมคอลัมน์ข้อมูลส่วนบุคคล · ไฟล์เต็ม `_data/lookups/`
> ใช้แปลรหัส (สถานะ · ประเภท · ยี่ห้อ · ธนาคาร …) โดยไม่ต้องต่อฐาน · แสดงสูงสุด 40 แถว / 8 คอลัมน์แรกต่อตาราง

### `dbo.MAS_BANK_GROUP` · 19 แถว

| Bank_Group_Code | Bank_Group_Description | Active_Status | Create_Datetime | Update_Datetime | Account_Code |
|---|---|---|---|---|---|
| BAAC | ธนาคารเพื่อการเกษตรและสหกรณ์การเกษตร หรือ ธ.ก.ส.(… | False | 2026-04-16 14:22:39.267 | 2026-04-16 14:22:39.267 |  |
| BAY | ธนาคารกรุงศรีอยุธยา (Bank of Ayudhya) | False | 2026-04-16 14:22:39.267 | 2026-04-16 14:22:39.267 |  |
| BBL | ธนาคารกรุงเทพ (Bangkok Bank) | False | 2026-04-16 14:22:39.267 | 2026-04-16 14:22:39.267 |  |
| CIMBT | ธนาคารซีไอเอ็มบีไทย (CIMB Thai Bank) | False | 2026-04-16 14:22:39.267 | 2026-04-16 14:22:39.267 |  |
| EXIM | ธนาคารเพื่อการส่งออกและนำเข้าแห่งประเทศไทย (Expor… | False | 2026-04-16 14:22:39.267 | 2026-04-16 14:22:39.267 |  |
| GHB | ธนาคารอาคารสงเคราะห์ (Government Housing Bank) | False | 2026-04-16 14:22:39.267 | 2026-04-16 14:22:39.267 |  |
| GSB | ธนาคารออมสิน (Government Savings Bank) | False | 2026-04-16 14:22:39.267 | 2026-04-16 14:22:39.267 |  |
| iBank | ธนาคารอิสลามแห่งประเทศไทย (Islamic Bank of Thaila… | False | 2026-04-16 14:22:39.267 | 2026-04-16 14:22:39.267 |  |
| ICBCT | ธนาคารไอซีบีซี (ICBC Thai) | False | 2026-04-16 14:22:39.267 | 2026-04-16 14:22:39.267 |  |
| KBANK | ธนาคารกสิกรไทย (Kasikornbank) | False | 2026-04-16 14:22:39.267 | 2026-04-16 14:22:39.267 |  |
| KKP | ธนาคารเกียรตินาคินภัทร (Kiatnakin Phatra Bank) | False | 2026-04-16 14:22:39.267 | 2026-04-16 14:22:39.267 |  |
| KTB | ธนาคารกรุงไทย (Krungthai Bank) | False | 2026-04-16 14:22:39.267 | 2026-04-16 14:22:39.267 |  |
| LH Bank | ธนาคารแลนด์แอนด์เฮ้าส์ (Land and Houses Bank) | False | 2026-04-16 14:22:39.267 | 2026-04-16 14:22:39.267 |  |
| SCB | ธนาคารไทยพาณิชย์ (Siam Commercial Bank) | True | 2026-04-16 14:22:39.267 | 2026-04-16 14:22:39.267 | SCB-C-3204 |
| SMEBANK  | ธนาคารพัฒนาวิสาหกิจขนาดกลางและขนาดย่อมแห่งประเทศไ… | False | 2026-04-16 14:22:39.267 | 2026-04-16 14:22:39.267 |  |
| TCRB | ธนาคารไทยเครดิตเพื่อรายย่อย (Thai Credit Retail B… | False | 2026-04-16 14:22:39.267 | 2026-04-16 14:22:39.267 |  |
| TISCO | ธนาคารทิสโก้ (TISCO Bank) | False | 2026-04-16 14:22:39.267 | 2026-04-16 14:22:39.267 |  |
| ttb | ธนาคารทหารไทยธนชาต (TMBThanachart Bank) | False | 2026-04-16 14:22:39.267 | 2026-04-16 14:22:39.267 |  |
| UOB | ธนาคารยูโอบี (United Overseas Bank) | False | 2026-04-16 14:22:39.267 | 2026-04-16 14:22:39.267 |  |

### `dbo.MAS_BANK_REF` · 6 แถว

| BANK_REF | REF_CODE | DESCRIPTION | ACTIVE_STATUS |
|---|---|---|---|
| TSTCLC | 5001 | ค่าติดตาม | 1 |
| TSTENT | 2001 | ค่าแรกเข้า | 1 |
| TSTINS | 3001 | ค่าประกันภัย | 1 |
| TSTINT | 1001 | ค่างวด ค่าเช่า | 1 |
| TSTPNT | 4001 | ค่าปรับ | 1 |
| TSTRES | 6001 | ค่ามัดจำ | 1 |

### `dbo.MAS_SearchType` · 4 แถว

| ID | Type | Name | Active |
|---|---|---|---|
| 1 |  | เลขที่สัญญา | True |
| 2 |  | ชื่อ-นามสกุล | True |
| 3 |  | เลขทะเบียนรถ | True |
| 4 |  | ผู้รับผิดชอบ | True |

### `dbo.MAS_STATUS` · 34 แถว

| STATUS_ID | TYPE | ORDER_NO | NAME | ACTIVE_STATUS |
|---|---|---|---|---|
| 1 | COMMON | 1 | Active | T |
| 2 | COMMON | 2 | Inactive | T |
| 3 | COMMON | 3 | Cancel | T |
| 4 | CUST_CARD | 1 | รอชำระ | T |
| 5 | CUST_CARD | 2 | ชำระ | T |
| 6 | CUST_CARD | 3 | Waive | T |
| 7 | CUST_CARD | 4 | Free Day | T |
| 8 | BANK_IMPORT | 1 | Waiting | T |
| 9 | BANK_IMPORT | 2 | Complete | T |
| 10 | BANK_IMPORT | 3 | Not Contract Found | T |
| 11 | BANK_IMPORT | 4 | Auto Bill | T |
| 12 | EXPENSE | 1 | รอชำระ | T |
| 13 | EXPENSE | 2 | ชำระ | T |
| 14 | CONTRACT | 1 | ลูกหนี้ปกติ | T |
| 15 | CONTRACT | 2 | บอกเลิกสัญญา | T |
| 16 | CUST_CARD | 5 | Discount | T |
| 17 | COLLECTION | 1 | ติดตามปกติ | T |
| 18 | COLLECTION | 2 | แจ้งคืนรถ (ค้าง 4 งวด) | T |
| 19 | COLLECTION | 3 | แจ้ง EV7 ตัดไฟ (ค้าง 4+ งวด/ไม่คืนรถ/ไม่ชำระเพิ่ม) | T |
| 20 | COLLECTION | 4 | EV7 ตัดไฟแล้ว | T |
| 21 | COLLECTION | 5 | EV7 ต่อไฟแล้ว | T |
| 22 | COLLECTION | 6 | EV7 ได้รับรถคืนแล้ว | T |
| 23 | COLLECTION | 7 | รถเสียแจ้งซ่อม | T |
| 24 | COLLECTION | 8 | EV7 ซ่อม ไม่มีรถทดแทน (งดจ่าย) | T |
| 25 | COLLECTION | 9 | EV7 ซ่อม มีรถทดแทน (จ่ายปกติ) | T |
| 26 | COLLECTION | 10 | EV7 ตัดไฟไม่ได้ | T |
| 27 | COLLECTION | 11 | EV7 รอรับรถคืน | T |
| 28 | COLLECTION | 12 | สุ่มเสี่ยง NPL - TP | T |
| 29 | COLLECTION | 13 | ป่วยมีใบรับรองแพทย์ (จ่ายช้าได้) | T |
| 30 | COLLECTION | 14 | บอกเลิกสัญญา | T |
| 31 | CONTRACT | 3 | ยกเลิกสัญญา | T |
| 32 | BANK_IMPORT | 5 | Not Contract Found (Insert GL Dummy) | T |
| 33 | BANK_IMPORT | 6 | Add To Contract | T |
| 999 | FILTER | 999 | ทั้งหมด | T |

### `dbo.MAS_USE_SUSPENSE` · 3 แถว

| USE_SUSPENSE_ID | USE_NAME | ACTIVE_STATUS |
|---|---|---|
| 1 | แก้ไขยอด Suspense | True |
| 2 | ตัดรับด้วยยอด Suspense | True |
| 3 | โอนยอด Suspense เข้า 365 | True |

[[DB Catalog]] · [[EV7 Taxi DB - Schema Reference]]
