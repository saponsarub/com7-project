# K2 - Lookups

> **สร้างอัตโนมัติ** · ตาราง lookup เล็ก (≤ 500 แถว) ทั้งตาราง ไม่รวมคอลัมน์ข้อมูลส่วนบุคคล · ไฟล์เต็ม `_data/lookups/`
> ใช้แปลรหัส (สถานะ · ประเภท · ยี่ห้อ · ธนาคาร …) โดยไม่ต้องต่อฐาน · แสดงสูงสุด 40 แถว / 8 คอลัมน์แรกต่อตาราง

### `dbo.CA_STATUS` · 3 แถว

| ID | STATUS_CODE | STATUS_NAME | STATUS_DESCRIPTION | ACTIVE_STATUS | STATUS_ORDER | CreateBy | CreateByName |
|---|---|---|---|---|---|---|---|
| 1 | RW | REWORK | 5 | True |  |  |  |
| 2 | RJ | REJECT | 6 | True |  |  |  |
| 3 | DV | DEVIATE | 4 | True |  |  |  |

_(ตัด · ทั้งหมด 3 แถว × 12 คอลัมน์)_

### `dbo.CA_STATUS_DESCRIPTION` · 61 แถว

| STD_ID | STD_STATUS_CODE | STATUS_CODE | STD_STATUS_NAME | STD_STATUS_DESCRIPTION | STD_ACTIVE_STATUS | STD_STATUS_ORDER | CreateBy |
|---|---|---|---|---|---|---|---|
| 1 | RW1 | RW |  | (1) ข้อมูลไม่ถูกต้อง | True |  | COMSEVEN2019\k2admin |
| 2 | RW2 | RW |  | (2) แก้ไขรูปภาพ ถ่ายรูปใหม่ให้ชัดเจน | True |  | COMSEVEN2019\k2admin |
| 3 | RW3 | RW |  | (3) ติดต่อผู้สมัคร / อ้างอิง / ผู้ค้ำประกันไม่ได้ | True |  | COMSEVEN2019\k2admin |
| 4 | RW4 | RW |  | (4) ขอเอกสารเพิ่มเติมผู้เช่าซื้อ | True |  | COMSEVEN2019\k2admin |
| 5 | RW5 | RW |  | (5) แก้ไขรายละเอียดคำขอ | True |  | COMSEVEN2019\k2admin |
| 6 | RJ1 | RJ |  | (1) ผู้เช่าซื้อไม่น่าเชื่อถือ | True |  | COMSEVEN2019\k2admin |
| 7 | RJ2 | RJ |  | (2) บุคคลอ้างอิง / ผู้ค้ำประกัน ไม่น่าเชื่อถือ | True |  | COMSEVEN2019\k2admin |
| 8 | RJ3 | RJ |  | (3) ข้อมูล/เอกสาร/ลายเซ็น ไม่ใช่ของลูกค้า (ทำรายก… | True |  | COMSEVEN2019\k2admin |
| 9 | RJ4 | RJ |  | (4) สำเร็จการศึกษา | True |  | COMSEVEN2019\k2admin |
| 10 | RJ5 | RJ |  | (5) ระดับการศึกษาไม่ผ่านเกณฑ์ | True |  | COMSEVEN2019\k2admin |
| 11 | RJ6 | RJ |  | (6) ลายเซ็นต์ลูกค้า หรือผู้ค้ำ ไม่แสดง / ไม่ถูกต้… | True |  | COMSEVEN2019\jularat.h |
| 12 | RJ7 | RJ |  | (7) ลูกค้ายกเลิกใบคำขอ / ไม่สนใจทำรายการต่อ | True |  | COMSEVEN2019\jularat.h |
| 13 | RJ8 | RJ |  | (8) ติดต่อผู้เช่าซื้อ / ผู้ค้ำประกัน / อ้างอิงไม่… | True |  | COMSEVEN2019\jularat.h |
| 14 | RJ9 | RJ |  | (9) เปลี่ยนผู้ค้ำประกัน | True |  | COMSEVEN2019\jularat.h |
| 15 | RW6 | RW |  | เปลี่ยนผู้ค้ำประกัน | True |  | COMSEVEN2019\jularat.h |
| 16 | RJ10 | RJ |  | บุคคลอ้างอิงไม่น่าเชื่อถือ | False |  | COMSEVEN2019\jularat.h |
| 17 | RJ11 | RJ |  | (11) เปลี่ยนสาขา | True |  | COMSEVEN2019\jularat.h |
| 18 | RJ12 | RJ |  | (12) เปลี่ยนสินค้า / เปลี่ยนความจุ | False |  | COMSEVEN2019\jularat.h |
| 19 | RJ13 | RJ |  | (13) เปลี่ยนแปลงเงินดาวน์ / ยกเลิกประกัน | False |  | COMSEVEN2019\jularat.h |
| 20 | RJ14 | RJ |  | (14) Ref Reject | True |  | COMSEVEN2019\jularat.h |
| 21 | RJ15 | RJ |  | (15) Blacklist | True |  | COMSEVEN2019\jularat.h |
| 22 | RW7 | RW |  | (6) เปลี่ยนบุคคลอ้างอิง | True |  | COMSEVEN2019\jularat.h |
| 23 | DV1 | DV |  | รหัสนักศึกษา 65 | False |  | COMSEVEN2019\jularat.h |
| 24 | DV2 | DV |  | ลูกค้าหรือบุคคลอ้างอิงเคยมีประวัติค้างชำระ 1-2 งวด | False |  | COMSEVEN2019\jularat.h |
| 25 | RW8 | RW |  | (7) รอการตัดสินใจ | True |  | COMSEVEN2019\jularat.h |
| 26 | RW9 | RW |  | (8) รายการสินค้าไม่แสดง | True |  | COMSEVEN2019\jularat.h |
| 27 | RJ16 | RJ |  | (16) ข้อมูลจากกลุ่ม Facebook | True |  | COMSEVEN2019\jularat.h |
| 28 | RW10 | RW |  | (9) ขอเอกสารเพิ่มเติมของบุคคลอ้างอิง/ผู้ค้ำประกัน | True |  | COMSEVEN2019\jularat.h |
| 29 | RJ17 | RJ |  | (17) ขึ้นระบบใหม่ | True |  | COMSEVEN2019\Nasikan.M |
| 30 | RW11 | RW |  | บัตรประชาชนหมดอายุ | False |  | COMSEVEN2019\Nasikan.M |
| 31 | RW16 | RW |  | (10) ช่องทางยืนยันวงเงิน / สถานะการอนุมัติสินเชื่อ | False |  | COMSEVEN2019\Nasikan.M |
| 32 | RW12 | RW |  | (11) ขอเอกสารเพิ่มเติมบุคคลทั่วไป | True |  | COMSEVEN2019\Nasikan.M |
| 33 | RJ18 | RJ |  | (18) ปรับเปลี่ยนเงื่อนไข | False |  | COMSEVEN2019\Nasikan.M |
| 34 | RW13 | RW |  | (12) เพิ่มข้อมูลบุคคลอ้างอิงคนที่2 | True |  | COMSEVEN2019\Nasikan.M |
| 35 | DV3 | DV |  | ลูกค้าไม่ได้ใช้สินค้าเอง | False |  | COMSEVEN2019\Nasikan.M |
| 36 | DV4 | DV |  | เบอร์ลูกค้าซ้ำกับลูกค้าเคสอื่น | False |  | COMSEVEN2019\Nasikan.M |
| 37 | DV5 | DV |  | เบอร์ลูกค้าซ้ำกับอ้างอิงเคสอื่นแต่เป็นคนละชื่อนาม… | False |  | COMSEVEN2019\Nasikan.M |
| 38 | DV6 | DV |  | เบอร์อ้างอิงซ้ำกับอ้างอิงเคสอื่นแต่เป็นคนละชื่อนา… | False |  | COMSEVEN2019\Nasikan.M |
| 39 | DV7 | DV |  | ใช้บุคคลอ้างอิงคนเดียวกับเคสอื่น | False |  | COMSEVEN2019\Nasikan.M |
| 40 | DV8 | DV |  | Case study | False |  | COMSEVEN2019\Nasikan.M |

_(ตัด · ทั้งหมด 61 แถว × 13 คอลัมน์)_

### `dbo.CA_STATUS_REASON` · 218 แถว

| STR_ID | STR_STATUS_CODE | STD_STATUS_CODE | STATUS_CODE | STR_STATUS_REASON | STR_ACTIVE_STATUS | STR_STATUS_ORDER | CreateBy |
|---|---|---|---|---|---|---|---|
| 1 | RW101 | RW1 | RW | แก้ไขอีเมล์ให้ถูกต้อง ไม่ใช้อีเมล์ของผู้อื่น/มหาว… | True |  | COMSEVEN2019\k2admin |
| 2 | RW102 | RW1 | RW | เบอร์โทรศัพท์ของลูกค้า ไม่ถูกต้อง | True |  | COMSEVEN2019\k2admin |
| 3 | RW103 | RW1 | RW | รหัสนักศึกษา ไม่ถูกต้อง | True |  | COMSEVEN2019\k2admin |
| 4 | RW104 | RW1 | RW | ชื่อมหาวิทยาลัยหรือวิทยาลัย ไม่ถูกต้อง | True |  | COMSEVEN2019\k2admin |
| 5 | RW105 | RW1 | RW | ชื่อคณะไม่ถูกต้อง แก้ไขตามที่ CA โน๊ต | True |  | COMSEVEN2019\k2admin |
| 6 | RW106 | RW1 | RW | ระดับการศึกษาไม่ถูกต้อง | True |  | COMSEVEN2019\k2admin |
| 7 | RW107 | RW1 | RW | ระดับชั้นปีไม่ถูกต้อง | True |  | COMSEVEN2019\k2admin |
| 8 | RW108 | RW1 | RW | ที่อยู่บ้าน / ทะเบียนบ้าน / ที่ทำงานผู้เช่าซื้อ | True |  | COMSEVEN2019\k2admin |
| 9 | RW109 | RW1 | RW | ที่อยู่บ้าน / ทะเบียนบ้าน / ที่ทำงานผู้ค้ำประกัน | True |  | COMSEVEN2019\k2admin |
| 10 | RW110 | RW1 | RW | เปลี่ยนบุคคลอ้างอิง | False |  | COMSEVEN2019\k2admin |
| 11 | RW111 | RW1 | RW | เบอร์โทรศัพท์บุคคลอ้างอิง ไม่ถูกต้อง | True |  | COMSEVEN2019\k2admin |
| 12 | RW112 | RW1 | RW | ชื่อ - นามสกุลลูกค้าไม่ถูกต้อง | True |  | COMSEVEN2019\k2admin |
| 13 | RW201 | RW2 | RW | บัตรนักศึกษาไม่ชัดเจน | True |  | COMSEVEN2019\k2admin |
| 14 | RW202 | RW2 | RW | บัตรประชาชน ไม่ชัดเจน | True |  | COMSEVEN2019\k2admin |
| 15 | RW203 | RW2 | RW | ระเบียนประวัติไม่ชัดเจน | True |  | COMSEVEN2019\k2admin |
| 16 | RW204 | RW2 | RW | รูปลูกค้าถือบัตรประชาชนตัวจริง ไม่ชัดเจน | True |  | COMSEVEN2019\k2admin |
| 17 | RW205 | RW2 | RW | แนบเอกสารรูปภาพผิด / สลับตำแหน่ง | False |  | COMSEVEN2019\k2admin |
| 18 | RW206 | RW2 | RW | ไม่สามารถเปิดรูปภาพได้ กรุณาถ่ายรูปแนบใหม่ | True |  | COMSEVEN2019\k2admin |
| 19 | RW301 | RW3 | RW | ไม่สามารถติดต่อผู้สมัครได้ | True |  | COMSEVEN2019\k2admin |
| 20 | RW302 | RW3 | RW | ไม่สามารถติดต่อบุคคลอ้างอิงได้ | True |  | COMSEVEN2019\k2admin |
| 21 | RW401 | RW4 | RW | ขอใบเสร็จชำระค่าเทอม เทอมล่าสุด แนบคู่ระเบียนประว… | True |  | COMSEVEN2019\k2admin |
| 22 | RW402 | RW4 | RW | ขอหนังสือรับรองสถานภาพฉบับจริง แนบคู่ระเบียนประวั… | True |  | COMSEVEN2019\k2admin |
| 23 | RW403 | RW4 | RW | ขอหนังสือรับรองสถานภาพฉบับจริง หรือ ใบเสร็จชำระค่… | True |  | COMSEVEN2019\k2admin |
| 24 | RW404 | RW4 | RW | ขอตารางเรียนเทอมล่าสุด แนบคู่ระเบียนประวัติ | True |  | COMSEVEN2019\k2admin |
| 25 | RW405 | RW4 | RW | ขอบัตรประชาชนใบใหม่ เนื่องจากบัตรเดิมชำรุด | True |  | COMSEVEN2019\k2admin |
| 26 | RW406 | RW4 | RW | ขอระเบียนประวัติที่มีข้อมูลคณะ รหัสนักศึกษา ระดับ… | True |  | COMSEVEN2019\k2admin |
| 27 | RJ201 | RJ2 | RJ | บุคคลที่รับสายไม่ใช่คนเดียวกันกับข้อมูลที่กรอก | True |  | COMSEVEN2019\k2admin |
| 28 | RJ202 | RJ2 | RJ | ข้อมูลที่กรอกไม่ใช่ บิดา มารดา หรือผู้ปกครอง ของผ… | True |  | COMSEVEN2019\k2admin |
| 29 | RJ203 | RJ2 | RJ | ไม่สามารถตอบข้อมูลส่วนตัวได้/ไม่ให้ข้อมูล | True |  | COMSEVEN2019\k2admin |
| 30 | RJ204 | RJ2 | RJ | ไม่สามารถตอบข้อมูลเกี่ยวกับผู้เช่าซื้อได้ | True |  | COMSEVEN2019\k2admin |
| 31 | RJ501 | RJ5 | RJ | เรียนเกินระยะเวลาหลักสูตร | True |  | COMSEVEN2019\k2admin |
| 32 | RJ502 | RJ5 | RJ | พ้นสภาพการเป็นนักศึกษา | True |  | COMSEVEN2019\k2admin |
| 33 | RJ503 | RJ5 | RJ | ลูกค้า Drop การศึกษา และ ยังไม่ได้ลงทะเบียนใหม่ /… | True |  | COMSEVEN2019\k2admin |
| 34 | RJ504 | RJ5 | RJ | ลูกค้ายังไม่ชำระค่าเทอมการศึกษาปัจจุบัน | True |  | COMSEVEN2019\k2admin |
| 35 | RJ701 | RJ7 | RJ | ซื้อเงินสด / บัตรเครดิต | True |  | COMSEVEN2019\jularat.h |
| 36 | RJ702 | RJ7 | RJ | เปลี่ยนสาขา | False |  | COMSEVEN2019\jularat.h |
| 37 | RJ703 | RJ7 | RJ | เปลี่ยนสินค้า / สี / รุ่น / ความจุ | True |  | COMSEVEN2019\jularat.h |
| 38 | RJ704 | RJ7 | RJ | เปลี่ยนแปลงเงินดาวน์ | True |  | COMSEVEN2019\jularat.h |
| 39 | RJ705 | RJ7 | RJ | เปลี่ยนแปลง  / ยกเลิกประกัน | True |  | COMSEVEN2019\jularat.h |
| 40 | RJ706 | RJ7 | RJ | ไม่สะดวกรอสินค้า | True |  | COMSEVEN2019\jularat.h |

_(ตัด · ทั้งหมด 218 แถว × 13 คอลัมน์)_

### `dbo.ImportBankTransaction` · 15 แถว

| id | bank_No | bank_CustomerName | bank_Ref1 | bank_Ref2 | bank_Amount | bank_Bm | bank_Code |
|---|---|---|---|---|---|---|---|
| 1 | 50734 | นาย มนตร์ศวัส เชษฐไพ                               | 2387263 | 17 | 2700.00 | 0 | NET |
| 2 | 95097 | MISSSUTHATIP NATHAMK                               | 24108198 | 13 | 2305.03 | 0 | NET |
| 3 | 26512 | MISS NATJIRAPORN BUN                               | 24114992 | 12 | 700.38 | 0 | NET |
| 4 | 55496 | MISS SUKANWARA BOONK | 24114992 | 12 | 4085.13 | 0 | NET |
| 5 | 97730 | น.ส. ใบเตย คมขำ                                    | 24118389 | 12 | 1438.71 | 0 | NET |
| 6 | 48079 | MR APICHART LONGJAMN                               | 24171288 | 1 | 15422.00 | 0 | NET |
| 7 | 85053 | นางสาว สุพัตรา คงทวี                               | 2492859 | 16 | 2187.00 | 0 | NET |
| 8 | 51070 | JUTHAMANEE BORISUT                                 | 2493412 | 16 | 2200.00 | 0 | NET |
| 9 | 35190 | MISSKUNLAWADI MOSANT                               | 2496201 | 13 | 1848.01 | 0 | NET |
| 10 | 49815 | นางสาว กุลวดี โม่สัน                               | 2496201 | 13 | 1848.01 | 0 | NET |
| 11 | 23517 | นาย นาวา แซะอาหลำ                                  | 2496375 | 14 | 1783.00 | 0 | NET |
| 12 | 51170 | นาวา แซะอาหลำ                                      | 2496375 | 14 | 140.00 | 509 | NET |
| 13 | 84235 | นาวา แซะอาหลำ                                      | 2496375 | 15 | 2000.00 | 509 | NET |
| 14 | 85447 | MISS SUTHASINEE SUPA                               | 2497503 | 13 | 2390.00 | 0 | NET |
| 15 | 115377 | MISS SUTHASINEE SUPA                               | 2497503 | 14 | 2390.00 | 0 | NET |

_(ตัด · ทั้งหมด 15 แถว × 20 คอลัมน์)_

### `dbo.LTO_MT_BusinessType` · 120 แถว

| LTO_BSN_Type_ID | LTO_BSN_Type_Name | LTO_OCC_Type_ID |
|---|---|---|
| 1 | รัฐสาหกิจ | 8 |
| 2 | รัฐสาหกิจ | 20 |
| 3 | รัฐสาหกิจ | 22 |
| 4 | รัฐสาหกิจ | 27 |
| 5 | ธุรกิจค้าปลีก | 29 |
| 6 | ธุรกิจค้าปลีก | 30 |
| 7 | ธุรกิจIT | 29 |
| 8 | ธุรกิจIT | 30 |
| 9 | ธุรกิจโทรคมนาคม | 18 |
| 10 | ธุรกิจโทรคมนาคม | 19 |
| 11 | ธุรกิจโทรคมนาคม | 20 |
| 12 | ธุรกิจโทรคมนาคม | 29 |
| 13 | ธุรกิจบริการ | 29 |
| 14 | ธุรกิจบริการ | 30 |
| 15 | อสังหาริมทรัพย์ | 25 |
| 16 | อสังหาริมทรัพย์ | 26 |
| 17 | อสังหาริมทรัพย์ | 27 |
| 18 | อสังหาริมทรัพย์ | 28 |
| 19 | อสังหาริมทรัพย์ | 29 |
| 20 | อสังหาริมทรัพย์ | 30 |
| 21 | ธุรกิจขนส่ง | 14 |
| 22 | ธุรกิจขนส่ง | 15 |
| 23 | ธุรกิจขนส่ง | 16 |
| 24 | ธุรกิจขนส่ง | 17 |
| 25 | ธุรกิจขนส่ง | 29 |
| 26 | ธุรกิจขนส่ง | 30 |
| 27 | ธุรกิจเกษตรกรรม | 21 |
| 28 | ธุรกิจเกษตรกรรม | 22 |
| 29 | ธุรกิจเกษตรกรรม | 23 |
| 30 | ธุรกิจเกษตรกรรม | 24 |
| 31 | ธุรกิจเกษตรกรรม | 29 |
| 32 | ธุรกิจเกษตรกรรม | 30 |
| 33 | สถาบันการเงิน | 25 |
| 34 | สถาบันการเงิน | 26 |
| 35 | สถาบันการเงิน | 27 |
| 36 | สถาบันการเงิน | 28 |
| 37 | อื่นๆ | 1 |
| 38 | อื่นๆ | 2 |
| 39 | อื่นๆ | 3 |
| 40 | อื่นๆ | 4 |

_(ตัด · ทั้งหมด 120 แถว × 3 คอลัมน์)_

### `dbo.LTO_MT_OccupationType` · 40 แถว

| LTO_OCC_Type_ID | LTO_OCC_Type_Name | Ocpt_ID |
|---|---|---|
| 1 | ตำรวจ | 64 |
| 2 | ทหาร | 64 |
| 3 | อาจารย์ / ครู / งานด้านวิชาการต่างๆ | 62 |
| 4 | อาจารย์ / ครู / งานด้านวิชาการต่างๆ | 63 |
| 5 | อาจารย์ / ครู / งานด้านวิชาการต่างๆ | 64 |
| 6 | อาจารย์ / ครู / งานด้านวิชาการต่างๆ | 66 |
| 7 | แพทย์ / ทันตแพทย์ / สัตวแพทย์ / พยาบาล / เภสัชกร  | 62 |
| 8 | แพทย์ / ทันตแพทย์ / สัตวแพทย์ / พยาบาล / เภสัชกร  | 63 |
| 9 | แพทย์ / ทันตแพทย์ / สัตวแพทย์ / พยาบาล / เภสัชกร  | 64 |
| 10 | กฎหมาย/ทนายความ | 62 |
| 11 | กฎหมาย/ทนายความ | 66 |
| 12 | กฎหมาย/ทนายความ | 67 |
| 13 | กฎหมาย/ทนายความ | 69 |
| 14 | เจ้าหน้าที่รักษาความปลอดภัย / แม่บ้าน / พนักงานขั… | 62 |
| 15 | เจ้าหน้าที่รักษาความปลอดภัย / แม่บ้าน / พนักงานขั… | 66 |
| 16 | เจ้าหน้าที่รักษาความปลอดภัย / แม่บ้าน / พนักงานขั… | 67 |
| 17 | เจ้าหน้าที่รักษาความปลอดภัย / แม่บ้าน / พนักงานขั… | 69 |
| 18 | นักข่าว / สื่อสารมวลชน | 62 |
| 19 | นักข่าว / สื่อสารมวลชน | 63 |
| 20 | นักข่าว / สื่อสารมวลชน | 66 |
| 21 | เกษตร / จัดสวน / ปศุสัตว์ / ประมง | 63 |
| 22 | เกษตร / จัดสวน / ปศุสัตว์ / ประมง | 67 |
| 23 | เกษตร / จัดสวน / ปศุสัตว์ / ประมง | 69 |
| 24 | เกษตร / จัดสวน / ปศุสัตว์ / ประมง | 70 |
| 25 | ธนาคาร / การเงิน | 62 |
| 26 | ธนาคาร / การเงิน | 63 |
| 27 | ธนาคาร / การเงิน | 66 |
| 28 | ธนาคาร / การเงิน | 67 |
| 29 | อื่นๆ | 70 |
| 30 | อื่นๆ | 67 |
| 31 | อื่นๆ | 69 |
| 32 | อื่นๆ | 68 |
| 33 | อื่นๆ | 65 |
| 34 | พนักงานขาย | 62 |
| 35 | พนักงานขาย | 66 |
| 36 | พนักงานขาย | 61 |
| 37 | พนักงานในสายการผลิต | 62 |
| 38 | พนักงานในสายการผลิต | 66 |
| 39 | พนักงานในสายการผลิต | 61 |
| 41 | อื่นๆ | 66 |

### `dbo.MT_ACCOUNT` · 14 แถว

| MT_ACCOUNT_ID | APAR_CODE | ACCOUNT_CODE | ACCOUNT_CATEGORY | ACCOUNT_DESCIPTION |
|---|---|---|---|---|
| 1 |  |  | 1 | เงินฝากธนาคาร |
| 2 |  |  | 1 | ทรัพย์สินเพื่อการเช่าซื้อ |
| 3 |  |  | 1 | ภาษีซื้อ |
| 4 |  |  | 1 | ลูกหนี้ตามสัญญาเช่าซื้อ |
| 5 |  |  | 1 | รายได้ค่าเช่าซื้อรอตัดบัญชี |
| 6 |  |  | 1 | ลูกหนี้อื่น-เช่าซื้อ(สำรองจ่ายภาษีขาย) |
| 7 |  |  | 1 | คชจ.เช่าซื้อรอตัดบัญชี (เช่น ค่าอากรแสตมป์ ค่าเบี… |
| 8 |  |  | 2 | ภาษีขาย(เงินดาวน์) |
| 9 |  |  | 2 | ภาษีขาย(เช่าซื้อ-ค่างวด) |
| 10 |  |  | 2 | เจ้าหนี้-ทรัพย์สินเพื่อการเช่าซื้อ |
| 11 |  |  | 2 | ภาษีหัก ณ ที่จ่าย ค่านายหน้า |
| 12 |  |  | 4 | รายได้จากการให้เช่าซื้อ |
| 13 |  |  | 5 | ค่านายหน้า-เช่าซื้อ |
| 14 |  |  | 5 | ค่าใช้จ่ายจากการให้เช่าซื้อ |

### `dbo.MT_ACCOUNT_CATEGORY` · 5 แถว

| id | category_nameEN | category_No |
|---|---|---|
| 1 | Assets | 1 |
| 2 | Liability | 2 |
| 3 | Owner’s equity | 3 |
| 4 | Incomes | 4 |
| 5 | Expenses | 5 |

### `dbo.MT_ADDRESS_TYPE` · 5 แถว

| ADRTYPE_ID | ADRTYPE_NAME |
|---|---|
| 1 | ที่อยู่ตามทะเบียน |
| 2 | ที่อยู่ปัจจุบัน |
| 3 | ที่อยู่ติดต่อได้ |
| 4 | ที่อยู่จัดส่งเอกสาร |
| 5 | อื่น ๆ |

### `dbo.MT_AddressKYC` · 2 แถว

| ACTIVE_STATUS | CREATEBY | CREATEBYNAME | CREATEDATE | UPDATEBY | UPDATEBYNAME | UPDATEDATE |
|---|---|---|---|---|---|---|
| False |  |  |  |  |  |  |
| True |  |  |  |  |  |  |

### `dbo.MT_APPROVE_CUSTOMER` · 9 แถว

| APR_CUS_ID | APPROVE_CUSTOMER_TYPE | INTEREST | ACTIVE_SUB_LEVEL | ACTIVE_STATUS |
|---|---|---|---|---|
| 1 | Pay next extra | 0.0 | False | False |
| 2 | Ascend Nano (ลูกค้าผ่อนสัญญาเช่าซื้อดอกเบี้ย 0.99… | 0.0099 | False | False |
| 3 | Trueloan | 0.0 | False | False |
| 4 | อื่น ๆ | 0.0 | False | False |
| 5 | บัตรเครดิตทุกธนาคาร (ลูกค้าผ่อนสัญญาเช่าซื้อดอกเบ… | 0.0099 | False | False |
| 6 | No credit card | 0.0 | False | False |
| 7 | บัตรเครดิตทุกธนาคาร (ลูกค้าผ่อนสัญญาเช่าซื้อดอกเบ… | 0.0099 | False | False |
| 9 | บัตรเครดิตทุกธนาคาร (ดอกเบี้ยเริ่มต้น 0.99%) | 0.0099 | True | True |
| 10 | Ascend Nano (ดอกเบี้ยเริ่มต้น 0.99%) | 0.0099 | True | True |

### `dbo.MT_APPROVE_CUSTOMER_SUB_LEVEL` · 7 แถว

| SEQ_ID | APR_CUS_ID | ORDER_ID | DESCRIPTION | INTEREST | FLAG_CREDIT_LIMIT | ACTIVE_STATUS | EFFECTIVE_DATE |
|---|---|---|---|---|---|---|---|
| 1 | 10 |  | (Apple) มีวงเงิน Pay Next Extra หรือ True Loan (1… | 0.0125 |  | False | 2025-03-26 |
| 2 | 10 | 2.0 | (Android) มีวงเงิน Pay Next Extra หรือ True Loan | 0.0175 | True | True | 2025-03-26 |
| 3 | 10 | 3.0 | (All Brand) ได้ SMS อนุมัติเบื้องต้นแต่ไม่ผ่านอนุ… | 0.0175 | False | True | 2025-03-26 |
| 4 | 9 |  | (Apple) บัตรเครดิตทุกธนาคาร (1.25%) | 0.0125 |  | False | 2025-03-26 |
| 5 | 9 | 2.0 | (Android) บัตรเครดิตทุกธนาคาร | 0.0175 | True | True | 2025-03-26 |
| 6 | 10 | 1.0 | (Apple) มีวงเงิน Pay Next Extra หรือ True Loan | 0.0099 | True | True | 2025-04-07 |
| 7 | 9 | 1.0 | (Apple) บัตรเครดิตทุกธนาคาร | 0.0099 | True | True | 2025-04-07 |

_(ตัด · ทั้งหมด 7 แถว × 11 คอลัมน์)_

### `dbo.MT_APPROVE_TYPE` · 2 แถว

| APR_ID | APPROVE_TYPE |
|---|---|
| 1 | Application |
| 2 | Return Assets |

### `dbo.MT_BALLOON_INSTALLMENT` · 22 แถว

| INSTALL_BALLOON_ID | INSTALL_BALLOON | INSTALL_RETURN | BALLOON_PERCENT | SERIES_ID | ACTIVE_STATUS |
|---|---|---|---|---|---|
| 218 | 22 | 12 |  |  | F |
| 219 | 28 | 18 |  |  | F |
| 220 | 34 | 24 |  |  | F |
| 251 | 14 | 6 |  |  | T |
| 252 | 15 | 7 |  |  | T |
| 253 | 16 | 8 |  |  | T |
| 254 | 17 | 9 |  |  | T |
| 255 | 18 | 10 |  |  | T |
| 256 | 19 | 11 |  |  | T |
| 257 | 20 | 12 |  |  | T |
| 258 | 21 | 13 |  |  | T |
| 259 | 22 | 14 |  |  | T |
| 260 | 23 | 15 |  |  | T |
| 261 | 24 | 16 |  |  | T |
| 262 | 25 | 17 |  |  | T |
| 263 | 26 | 18 |  |  | T |
| 264 | 27 | 19 |  |  | T |
| 265 | 28 | 20 |  |  | T |
| 266 | 29 | 21 |  |  | T |
| 267 | 30 | 22 |  |  | T |
| 268 | 31 | 23 |  |  | T |
| 269 | 32 | 24 |  |  | T |

### `dbo.MT_BANK` · 10 แถว

| MT_BANK_ID | BANK_NAME | ABBV |
|---|---|---|
| 1 | ธนาคารกรุงเทพ | BBL |
| 2 | ธนาคารกสิกรไทย | KBANK |
| 3 | ธนาคารกรุงไทย | KTB |
| 4 | ธนาคารไทยพาณิชย์ | SCB |
| 5 | ธนาคารกรุงศรีอยุธยา | BAY |
| 6 | ธนาคารออมสิน | GSB |
| 7 | ธนาคารทหารไทยธนชาต | TTB |
| 8 | ธนาคารยูโอบี | UOB |
| 9 | ธนาคารเพื่อการเกษตรและสหกรณ์การเกษตร | BAAC |
| 10 | สถาบันการเงินอื่นๆ | OTH |

### `dbo.MT_BANK_ACCOUNT` · 11 แถว

| BANK_ID | BANK_NAME | ABBV | BANK_CODE |
|---|---|---|---|
| 1 | ธนาคารไทยพาณิชย์ | SCB | SCB-C-1548 |
| 2 | ธนาคารกรุงไทย | KTB | KTB-C-4789 |
| 3 | ธนาคารกสิกรไทย | KBANK | KBK-C-9643 |
| 4 | ธนาคารกรุงเทพ | BBL | BBL-C-5616 |
| 5 | ธนาคารกรุงศรีอยุธยา | BAY | BAY-C-6350 |
| 6 | อื่นๆ |  | อื่นๆ |
| 7 | ธนาคารไทยธนชาต | TMB | TMB-C_7540 |
| 8 | ธนาคารกสิกรไทย | KBANK | KBK-S-3584 |
| 9 | ธนาคารไทยพาณิชย์ | SCB | SCB-S-5436 |
| 10 | ธนาคารกรุงศรีอยุธยา | BAY | BAY-S-4022 |
| 11 | ธนาคารกรุงไทย | BBL | BBL-S-3084 |

### `dbo.MT_BLACKLIST_LEVEL` · 5 แถว

| BLACKLIST_LEVEL_ID | BLACKLIST_LEVEL_Code | BLACKLIST_LEVEL_Name | BLACKLIST_LEVEL_StopFlow | BLACKLIST_LEVEL_Active |
|---|---|---|---|---|
| 3 | L | Low | False | True |
| 4 | M | Meduim | True | True |
| 5 | H | High | True | True |
| 6 | WO | Write Off | True | True |
| 7 | WF | White Flow | False | True |

### `dbo.MT_BRANCH_TYPE` · 13 แถว

| BRANCH_TYPE_ID | BRANCH_NAME | ACTIVE_STATUS | PS_GROUP_BU_ID | GROUP_BRAND |
|---|---|---|---|---|
| 1 | U-Store | T | 1.0 | 1.0 |
| 2 | BaNANA | T | 1.0 | 3.0 |
| 3 | Studio 7 | T | 1.0 | 1.0 |
| 4 | Prime | F | 1.0 |  |
| 5 | BKK | T | 1.0 | 3.0 |
| 6 | Kingkong | T | 1.0 | 3.0 |
| 7 | Samsung | T | 1.0 | 2.0 |
| 8 | BN Pop Up Store | F | 1.0 |  |
| 9 | Event - UFund | T | 1.0 | 3.0 |
| 10 | Messenger | F | 1.0 |  |
| 11 | UFicon | T | 2.0 | 4.0 |
| 12 | Solar Cell | F |  |  |
| 13 | SPVI | T | 2.0 | 5.0 |

### `dbo.MT_BRAND` · 40 แถว

| BRAND_ID | BRAND_CODE | BRAND_NAME | PRODUCT_CATEGORY_ID | PRODUCT_CATEGORY_NAME | ACTIVE_STATUS | ACTIVE_STATUS_PFUND |
|---|---|---|---|---|---|---|
| 1 | 01 | Apple | 2 | Smart Phone | True | True |
| 9 | 09 | Apple | 3 | Tablet | True | True |
| 15 | 15 | Apple | 4 | Laptop | True | True |
| 16 | 16 | Samsung | 5 | Smart Phone | False | False |
| 17 | 17 | Samsung | 6 | Tablet | False | False |
| 18 | 18 | Lenovo | 7 | Laptop | False | False |
| 19 | 19 | Samsung | 8 | Smart Phone | False | False |
| 20 | 20 | Samsung | 2 | Smart Phone | True | False |
| 21 | 21 | Samsung | 3 | Tablet | True | False |
| 22 | 22 | Xiaomi | 2 | Smart Phone | True | True |
| 23 | 23 | Xiaomi | 3 | Tablet | False | True |
| 24 | 24 | Vivo | 2 | Smart Phone | True | True |
| 25 | 25 | OPPO | 2 | Smart Phone | True | True |
| 26 | 26 | Apple (UFicon) | 2 | Smart Phone (UFicon) | True | False |
| 27 | 27 | Realme | 2 | Smart Phone | True | True |
| 28 | 28 | Realme | 3 | Tablet | False | False |
| 29 | 29 | Realme | 4 | Laptop | False | True |
| 30 | 30 | Apple (UFicon) | 3 | Tablet (UFicon) | True | False |
| 31 | 31 | Apple (UFicon) | 4 | Laptop (UFicon) | True | False |
| 32 | 32 | Apple (SPVI) | 2 | Smart Phone (SPVI) | True | False |
| 33 | 33 | Apple (SPVI) | 3 | Tablet (SPVI) | True | False |
| 34 | 34 | Apple (SPVI) | 4 | Laptop (SPVI) | True | False |
| 35 | 35 | OPPO | 3 | Tablet | True | False |
| 36 | 36 | Honor | 2 | Smart Phone | True | True |
| 37 | 37 | Honor | 3 | Tablet | True | True |
| 38 | 38 | Huawei | 2 | Smart Phone | True | False |
| 39 | 39 | Huawei | 3 | Tablet | True | False |
| 40 | 40 | Infinix | 2 | Smart Phone | True | True |
| 41 | 41 | iQOO | 2 | Smart Phone | True | True |
| 42 | 42 | ZTE | 2 | Smart Phone | True | False |
| 43 | 43 | Infinix | 3 | Tablet | False | True |
| 44 | 44 | Nothing | 2 | Smart Phone | False | False |
| 45 | 45 | ASUS | 4 | Laptop | True | True |
| 46 | 46 | HP | 4 | Laptop | True | True |
| 47 | 47 | LENOVO | 4 | Laptop | True | True |
| 48 | 48 | MSI | 4 | Laptop | True | True |
| 49 | 49 | TECNO | 2 | Smart Phone | True | False |
| 50 | 50 | TECNO | 3 | Tablet | True | False |
| 51 | 51 | Acer | 4 | Laptop | False | False |
| 99 | 99 | Other Brand | 99 | Other Category | True | True |

### `dbo.MT_Cal_Down` · 3 แถว

| Down_ID | Down_Name | Down_Description | Down_Percent | Down_Order | Down_Active | Down_CreateBy | Down_CreateByName |
|---|---|---|---|---|---|---|---|
| 1 | 10 | 10 | 10 | 1 | True |  |  |
| 2 | 15 | 15 | 15 | 2 | True |  |  |
| 3 | 20 | 20 | 20 | 3 | True |  |  |

_(ตัด · ทั้งหมด 3 แถว × 11 คอลัมน์)_

### `dbo.MT_Cal_Install` · 4 แถว

| Install_ID | Install_Name | Install_Description | Install_Install | Install_Order | Install_Active | Install_CreateBy | Install_CreateByName |
|---|---|---|---|---|---|---|---|
| 1 | 6 | 6 | 6 | 1 | True |  |  |
| 2 | 12 | 12 | 12 | 2 | True |  |  |
| 3 | 18 | 18 | 18 | 3 | True |  |  |
| 4 | 24 | 24 | 24 | 4 | True |  |  |

_(ตัด · ทั้งหมด 4 แถว × 11 คอลัมน์)_

### `dbo.MT_Cal_Interest` · 2 แถว

| Interest_ID | Interest_Name | Interest_Description | Interest_Percent | Interest_Order | Interest_Active | Interest_CreateBy | Interest_CreateByName |
|---|---|---|---|---|---|---|---|
| 1 | 2.5 | 2.5 | 2.50 | 1 | True |  |  |
| 2 | 2.75 | 2.75 | 2.75 | 2 | True |  |  |

_(ตัด · ทั้งหมด 2 แถว × 11 คอลัมน์)_

### `dbo.MT_CAMPUS` · 1 แถว

| MT_CAMPUS_ID | CAMPUS_CODE | MT_UNIVERSITY_ID | CAMPUS_NAME |
|---|---|---|---|
| 1 | 00 | 0 | ไม่ระบุ |

### `dbo.MT_CATEGORY` · 8 แถว

| CATEGORY_ID | CATEGORY_CODE | CATEGORY_NAME | GROUP_CATE_ID | BUNDLE_WARRANTY_STATUS | ACTIVE_STATUS |
|---|---|---|---|---|---|
| 2 | 01 | Smart Phone | 1.0 | F | T |
| 3 | 02 | Tablet | 1.0 | F | T |
| 4 | 03 | Laptop | 1.0 | F | T |
| 5 | 05 | Smart Phone | 2.0 | F | F |
| 6 | 06 | Tablet | 2.0 | F | F |
| 7 | 07 | Laptop | 2.0 | F | F |
| 8 | 08 | Smart Phone | 2.0 | F | F |
| 99 | 99 | Other Category |  | F |  |

### `dbo.MT_COLLECTION` · 11 แถว

| RESULT_DEBT_ID | RESULT_DEBT_NAME |
|---|---|
| 1 | ติดต่อลูกค้าสำเร็จ |
| 2 | ติดต่อลูกหนี้ไม่ได้ |
| 3 | ยินยอมพร้อมนัดหมายชำระหนี้ |
| 4 | ไม่ชำระหนี้ขอคืนเครื่องพร้อมนัดหมาย |
| 5 | ลูกหนี้ขอเจรจาปรับปรุงโครงสร้างหนี้ |
| 6 | ลงพื้นที่ไม่พบลูกหนี้ |
| 7 | ยินยอมชำระหนี้ทั้งหมด |
| 8 | ยึดเครื่องไม่ได้ลูกหนี้ไม่ยินยอม |
| 9 | ยึดเครื่องได้พร้อมนำส่งสต๊อก |
| 10 | ยืนยันส่งมอบเครื่องตามที่นัดหมาย |
| 11 | ไม่ยืนยันการส่งมอบเครื่อง |

### `dbo.MT_COLLECTION_COLLECTOR` · 100 แถว

| CURRENT_DUE_DATE | EMP_Code | EMP_Name | Team | OA_Score | OA_Rank | Percent_OA_Assign | OA_Performance_Date |
|---|---|---|---|---|---|---|---|
| 2026-06-04 | 12 | นางสาว ณิชชาอร สิงห์ดี | OD2-STU&PL |  |  |  |  |
| 2026-07-01 | 12 | นางสาว ณิชชาอร สิงห์ดี | OD2-STU&PL |  |  |  |  |
| 2026-06-04 | 17 | นางสาว บงกช โชติรัตน์ | OD1-STU |  |  |  |  |
| 2026-07-01 | 17 | นางสาว บงกช โชติรัตน์ | OD1-PL |  |  |  |  |
| 2026-06-04 | 20 | นางสาว สุพัตรา รอดทอง | OD2-STU&PL |  |  |  |  |
| 2026-07-01 | 20 | นางสาว สุพัตรา รอดทอง | OD2-STU&PL |  |  |  |  |
| 2026-06-04 | 21 | นาย อธิพัชร์ ธันยภัทรพงษ์ | OD1-STU |  |  |  |  |
| 2026-07-01 | 21 | นาย อธิพัชร์ ธันยภัทรพงษ์ | OD1-STU |  |  |  |  |
| 2026-06-04 | 22 | นาย วรายุส์ สังขารัน | OD1-STU |  |  |  |  |
| 2026-07-01 | 22 | นาย วรายุส์ สังขารัน | OD1-STU |  |  |  |  |
| 2026-06-04 | 31 | นางสาว กัลย์ทิชา วรเวชธาดา | OD1-STU |  |  |  |  |
| 2026-07-01 | 31 | นางสาว กัลย์ทิชา วรเวชธาดา | OD1-STU |  |  |  |  |
| 2026-06-04 | 61 | นางสาว นราพร มิ่งขวัญ | OD2-STU&PL |  |  |  |  |
| 2026-07-01 | 61 | นางสาว นราพร มิ่งขวัญ | OD2-STU&PL |  |  |  |  |
| 2026-06-04 | 79 | นางสาว เพชรา ป้องเขต | OD1-STU |  |  |  |  |
| 2026-07-01 | 79 | นางสาว เพชรา ป้องเขต | OD1-STU |  |  |  |  |
| 2026-06-04 | 86 | นาย ณัฐพงษ์ ศรีชมภู | OD1-STU |  |  |  |  |
| 2026-07-01 | 86 | นาย ณัฐพงษ์ ศรีชมภู | OD1-STU |  |  |  |  |
| 2026-06-04 | 89 | นาย กิตตินันท์ พิมพิโส | OD1-STU |  |  |  |  |
| 2026-07-01 | 89 | นาย กิตตินันท์ พิมพิโส | OD1-STU |  |  |  |  |
| 2026-06-04 | 106 | นางสาว อรุณสม แสงเสวก | OD1-STU |  |  |  |  |
| 2026-07-01 | 106 | นางสาว อรุณสม แสงเสวก | OD1-STU |  |  |  |  |
| 2026-06-04 | 144 | นาย เจษฎา ศรีสวัสดิ์ | OD1-STU |  |  |  |  |
| 2026-07-01 | 144 | นาย เจษฎา ศรีสวัสดิ์ | OD1-STU |  |  |  |  |
| 2026-06-04 | 174 | ว่าที่ ร.ต.หญิง จันทร์สุดา เลขมิตร | OD1-PL |  |  |  |  |
| 2026-07-01 | 174 | ว่าที่ ร.ต.หญิง จันทร์สุดา เลขมิตร | OD1-PL |  |  |  |  |
| 2026-06-04 | 177 | นาย ธัญธร ตาลเพชร | OD1-STU |  |  |  |  |
| 2026-07-01 | 177 | นาย ธัญธร ตาลเพชร | OD1-STU |  |  |  |  |
| 2026-06-04 | 192 | นางสาว กรรณิการ์ คำดีวัน | OD1-PL |  |  |  |  |
| 2026-07-01 | 192 | นางสาว กรรณิการ์ คำดีวัน | OD1-PL |  |  |  |  |
| 2026-06-04 | 223 | นางสาว พิทยารัตน์ คอคง | OD1-PL |  |  |  |  |
| 2026-07-01 | 223 | นางสาว พิทยารัตน์ คอคง | OD1-PL |  |  |  |  |
| 2026-06-04 | 238 | นางสาว ภคมน จิระภิญโญ | OD1-PL |  |  |  |  |
| 2026-07-01 | 238 | นางสาว ภคมน จิระภิญโญ | OD1-PL |  |  |  |  |
| 2026-06-04 | 275 | นางสาว ไอลดา ดวงเอก | OD1-PL |  |  |  |  |
| 2026-07-01 | 275 | นางสาว ไอลดา ดวงเอก | OD1-PL |  |  |  |  |
| 2026-06-04 | 276 | นางสาว นิตยา หอมสนิท | OD2-STU&PL |  |  |  |  |
| 2026-07-01 | 276 | นางสาว นิตยา หอมสนิท | OD2-STU&PL |  |  |  |  |
| 2026-06-04 | 277 | นางสาว ฐิรญาดา วังกรานต์ | OD1-STU |  |  |  |  |
| 2026-07-01 | 277 | นางสาว ฐิรญาดา วังกรานต์ | OD1-STU |  |  |  |  |

_(ตัด · ทั้งหมด 100 แถว × 8 คอลัมน์)_

### `dbo.MT_CONTACT_CATEGORY` · 3 แถว

| CONTACT_CATEGORY_ID | CONTACT_CATEGORY_NAME | ACTIVE_STATUS | ORDERBY | CREATEBY | CREATEBYNAME | CREATEDATE | UPDATEBY |
|---|---|---|---|---|---|---|---|
| 1 | ผู้เช่าซื้อ |  | 1 |  |  |  |  |
| 2 | ผู้ค้ำประกัน |  | 2 |  |  |  |  |
| 3 | ผู้อ้างอิง |  | 3 |  |  |  |  |

_(ตัด · ทั้งหมด 3 แถว × 10 คอลัมน์)_

### `dbo.MT_CONTACT_RESULT` · 2 แถว

| MT_CONTACT_ID | CONTACT_TYPE |
|---|---|
| 1 | ติดต่อได้ |
| 2 | ติดต่อไม่ได้ |

### `dbo.MT_CUSTOMER_SIM` · 3 แถว

| MT_CUSTOMER_SIM_ID | MT_CUSTOMER_SIM_DETAIL | ACTIVE_STATUS |
|---|---|---|
| 1 | ลูกค้าย้ายค่าย | T |
| 2 | ลูกค้าปัจจุบัน | T |
| 3 | อื่นๆ | T |

### `dbo.MT_CUSTOMER_TYPE` · 4 แถว

| CUST_TYPE_ID | TYPE_NAME |
|---|---|
| 1 | บุคคลธรรมดา |
| 2 | นิติบุคคล |
| 3 | ผู้ค้ำประกันคนที่1 |
| 4 | ผู้ค้ำประกันคนที่2 |

### `dbo.MT_Debt_Group_Status` · 2 แถว

| id | GroupName | Active_Status |
|---|---|---|
| 1 | SaveDue | True |
| 2 | NonSaveDue | True |

### `dbo.MT_DebtContactStatus` · 15 แถว

| ID | Debt_Contact_Status_Name | StatusGroup | ActiveStatus |
|---|---|---|---|
| 1 | นัดชำระ | 1 | True |
| 2 | ติดต่อไม่ได้ | 2 | True |
| 3 | ติดต่อได้แต่ยังไม่นัดชำระ (Not Promise to pay) | 2 | True |
| 4 | ผิดนัดชำระ (Broken Promise  to pay) | 2 | True |
| 5 | ไม่รับสาย (No Answer) | 2 | True |
| 6 | ฝากเรื่องให้ติดต่อกลับ (Leave Message) | 2 | True |
| 7 | ชำระขาด (Partial Payment) | 2 | True |
| 8 | ชำระแล้ว (Already Paid) | 1 | True |
| 9 | ติดต่อไม่ได้ทุกกรณี(Skip) | 2 | True |
| 10 | ติดต่อไม่ได้ทั้งลูกค้าและผู้ค้ำ Can't contact (CM… | 2 | True |
| 11 | หัวหน้างานตรวจสอบ (Sup. Review) | 2 | True |
| 12 | ลูกค้าฟอร์ด(Fraud customer) | 2 | True |
| 13 | ยึดเครื่อง (Repo) | 2 | True |
| 14 | ขายขาดทุน (Loss on Sale) | 2 | True |
| 15 | งานกฏหมาย (Legal Process) | 2 | True |

### `dbo.MT_DELIVERY_TYPE` · 2 แถว

| Delivery_ID | Delivery_Code | Delivery_Name | Delivery_Description | Delivery_Order | Delivery_Active | Delivery_CreateBy | Delivery_CreateByName |
|---|---|---|---|---|---|---|---|
| 1 | Storefronts | รับสินค้าที่สาขา |  | 1 | True |  |  |
| 2 | Delivery | รับสินค้าที่บ้าน |  | 2 | False |  |  |

_(ตัด · ทั้งหมด 2 แถว × 12 คอลัมน์)_

### `dbo.MT_DISEASE` · 9 แถว

| ID | Disease_NAME | Active_Status |
|---|---|---|
| 1 | ไม่มีโรคประจำตัว | True |
| 2 | โรคหัวใจ | True |
| 3 | โรคความดันโลหิต | True |
| 4 | โรคไต | True |
| 5 | โรคเบาหวาน | True |
| 6 | โรคลมชัก | True |
| 7 | โรคเอดส์ | True |
| 8 | โรคมะเร็ง | True |
| 9 | ไม่เป็นโรคในตัวเลือก | True |

### `dbo.MT_DOWN` · 7 แถว

| DOWN_ID | DOWN |
|---|---|
| 2 | 20 |
| 3 | 30 |
| 4 | 40 |
| 5 | 50 |
| 6 | 60 |
| 7 | 70 |
| 8 | 25 |

### `dbo.MT_DOWN_TYPE` · 2 แถว

| MT_DOWN_TYPE_ID | MT_DOWN_TYPE_NAME | ACTIVE_STATUS |
|---|---|---|
| 1 | เงินสด | T |
| 2 | บัตรเครดิต | T |

### `dbo.MT_DownPercent_Pfund` · 1 แถว

| CATEGORY_ID | CATEGORY_NAME | Ocpt_ID | Ocpt_name | LTO_OCC_Type_ID | LTO_OCC_Type_Name | SERIES_ID | SERIES_NAME |
|---|---|---|---|---|---|---|---|
| 0 | Default | 0 | Default | 0 | Default | 0 | Default |

_(ตัด · ทั้งหมด 1 แถว × 25 คอลัมน์)_

### `dbo.MT_GENDER` · 2 แถว

| Gender_ID | Gender |
|---|---|
| 1 | ชาย        |
| 2 | หญิง       |

### `dbo.MT_GROUP_BRAND` · 40 แถว

| ID | GROUP_BRAND | BRAND_ID | DESCRIPTION | ACTIVE_STATUS | PROJECT_CODE | CREATEBY | CREATEBYNAME |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | Apple only | 1 | 01 |  |  |
| 2 | 1 | 9 | Apple only | 1 | 01 |  |  |
| 3 | 1 | 15 | Apple only | 1 | 01 |  |  |
| 4 | 2 | 20 | Samsung only | 1 | 01 |  |  |
| 5 | 2 | 21 | Samsung only | 1 | 01 |  |  |
| 6 | 3 | 1 | Apple android | 1 | 01 |  |  |
| 7 | 3 | 9 | Apple android | 1 | 01 |  |  |
| 8 | 3 | 15 | Apple android | 1 | 01 |  |  |
| 9 | 3 | 20 | Apple android | 1 | 01 |  |  |
| 10 | 3 | 21 | Apple android | 1 | 01 |  |  |
| 11 | 3 | 22 | Apple android | 1 | 01 |  |  |
| 12 | 3 | 24 | Apple android | 1 | 01 |  |  |
| 13 | 3 | 25 | Apple android | 1 | 01 |  |  |
| 14 | 3 | 27 | Apple android | 1 | 01 |  |  |
| 15 | 3 | 28 | Apple android | 1 | 01 |  |  |
| 16 | 3 | 29 | Apple android | 1 | 01 |  |  |
| 17 | 4 | 26 | Apple (UFicon) | 1 | 02 |  |  |
| 18 | 4 | 30 | Apple (UFicon) | 1 | 02 |  |  |
| 19 | 4 | 31 | Apple (UFicon) | 1 | 02 |  |  |
| 20 | 5 | 32 | Apple (SPVI) | 1 | 02 |  |  |
| 21 | 5 | 33 | Apple (SPVI) | 1 | 02 |  |  |
| 22 | 5 | 34 | Apple (SPVI) | 1 | 02 |  |  |
| 23 | 3 | 41 | Apple android | 1 | 01 |  |  |
| 24 | 3 | 40 | Apple android | 1 | 01 |  |  |
| 25 | 3 | 36 | Apple android | 1 | 01 |  |  |
| 26 | 3 | 37 | Apple android | 1 | 01 |  |  |
| 27 | 3 | 23 | Apple android | 1 | 01 |  |  |
| 28 | 3 | 42 | Apple android | 1 | 01 |  |  |
| 29 | 3 | 43 | Apple android | 1 | 01 |  |  |
| 31 | 3 | 44 | Apple android | 1 | 01 |  |  |
| 32 | 3 | 49 | Apple android | 1 | 01 |  |  |
| 33 | 3 | 50 | Apple android | 1 | 01 |  |  |
| 34 | 3 | 45 | Apple android | 1 | 01 |  |  |
| 35 | 3 | 46 | Apple android | 1 | 01 |  |  |
| 41 | 3 | 51 | Apple android | 1 | 01 |  |  |
| 36 | 3 | 47 | Apple android | 1 | 01 |  |  |
| 37 | 3 | 48 | Apple android | 1 | 01 |  |  |
| 38 | 3 | 35 | Apple android | 1 | 01 |  |  |
| 39 | 3 | 38 | Apple android | 1 | 01 |  |  |
| 40 | 3 | 39 | Apple android | 1 | 01 |  |  |

_(ตัด · ทั้งหมด 40 แถว × 12 คอลัมน์)_

### `dbo.MT_GROUP_CA` · 11 แถว

| SEQ_ID | PROJECT_CODE | TYPE_CODE | GROUP_NAME | DESCRIPTION | SCRIPT_CA | ACTIVE_STATUS |
|---|---|---|---|---|---|---|
| 1 | 01 | CUST | Cust GroupA | ลูกค้า Group A | Test Update 1. 2. 3.  | False |
| 2 | 01 | REF-G | REF/G GroupA | ผู้อ้างอิงและผู้ค้ำกลุ่มA | Test 1. 2. | False |
| 3 | 01 | REF-G | REF : A |  | 1.ยืนยัน ชื่อ-สกุลของบุคคลอ้างอิง	 2.ยืนยันว่ารู้… | False |
| 4 | 01 | REF-G | Ref : L | โทรหาอ้างอิง : เสี่ยงต่ำ | 1.สวัสดีค่ะ (ชื่อพนักงาน) เรียนสายคุณ (ชื่ออ้างอิ… | True |
| 5 | 01 | REF-G | Ref : M | โทรหาอ้างอิง เสี่ยงปานกลาง ราคาสินค้า <30k   เสี่… | 1.สวัสดีค่ะ (ชื่อพนักงาน) เรียนสายคุณ (ชื่ออ้างอิ… | True |
| 6 | 01 | REF-G | Ref : H & >40k | โทรหาอ้างอิง : เสี่ยงสูง และ ราคาสินค้า >40K | 1.สวัสดีค่ะ (ชื่อพนักงาน) เรียนสายคุณ (ชื่ออ้างอิ… | True |
| 7 | 01 | CUST | CusT A | โทรหาลูกค้ากลุ่ม A | 1.สวัสดีค่ะ/ครับ (ชื่อพนักงาน) โทรจาก ufund สำนัก… | True |
| 8 | 01 | CUST | CusT B | โทรหาลูกค้ากลุ่ม B | 1.สวัสดีค่ะ/ครับ (ชื่อพนักงาน) โทรจาก ufund สำนัก… | True |
| 9 | 01 | CUST | CusT C | โทรหาลูกค้ากลุ่ม C | 1.สวัสดีค่ะ/ครับ (ชื่อพนักงาน) โทรจาก ufund สำนัก… | True |
| 10 | 01 | CUST | Cust D | โทรหาลูกค้า เสี่ยงกลาง ราคาสินค้า 30-40k | 1.สวัสดีค่ะ/ครับ (ชื่อพนักงาน) โทรจาก ufund สำนัก… | True |
| 11 | 01 | REF-G | Ref : M 30-40k | โทรหาอ้างอิง เสี่ยงกลาง ราคาสินค้า 30-40k (ลูกค้า… | 1.สวัสดีค่ะ (ชื่อพนักงาน) เรียนสายคุณ (ชื่ออ้างอิ… | True |

### `dbo.MT_GROUP_CA_CONDITION` · 9 แถว

| SEQ_ID | PROJECT_CODE | DISPLAY_VALUE | ORDER_NO | CUST_GROUP_ID | REF_GROUP_ID |
|---|---|---|---|---|---|
| 1 | 01 | B | 1 | 8 | 5 |
| 2 | 01 | C | 2 | 9 | 6 |
| 3 | 01 | C | 3 | 9 | 6 |
| 4 | 01 | B | 4 | 8 | 5 |
| 5 | 01 | D | 5 | 10 | 11 |
| 6 | 01 | D | 6 | 10 | 11 |
| 7 | 01 | D | 7 | 10 | 11 |
| 8 | 01 | D | 8 | 10 | 11 |
| 9 | 01 | D | 9 | 10 | 11 |

### `dbo.MT_GROUP_CA_TYPE` · 2 แถว

| SEQ_ID | TYPE_CODE | DESCRIPTION | ACTIVE_STATUS |
|---|---|---|---|
| 1 | CUST | ลูกค้า | True |
| 2 | REF-G | ผู้อ้างอิง/ผู้ค้ำ | True |

### `dbo.MT_HP_BALLOON` · 2 แถว

| HP_BALLOON_ID | HP_BALLOON_TYPE |
|---|---|
| 1 | UFund ดาวน์น้อย ผ่อนสบาย |
| 2 | UPhone ไม่พลาดทุกเทรนด์ อัพเกรดใหม่ทุกปี |

### `dbo.MT_HP_INTEREST_TYPE` · 2 แถว

| TYPE_INT_ID | HP_INTEREST_TYPE |
|---|---|
| 1 | Fix Rate |
| 2 | Balloon |

### `dbo.MT_HP_LOAN` · 2 แถว

| HP_LOAN_ID | HP_LOAN | TYPE_HP_LOAN |
|---|---|---|
| 1 | 1 | HP |
| 2 | 2 | LOAN |

### `dbo.MT_HUB` · 7 แถว

| HUB_ID | HUB_NAME |
|---|---|
| 1 | All |
| 2 | กรุงเทพมหานคร |
| 3 | นนทบุรี |
| 4 | นครปฐม |
| 7 | ปทุมธานี |
| 5 | ชลบุรี |
| 6 | ฉะเชิงเทรา |

### `dbo.MT_Icare_InsurancePercent` · 46 แถว

| ID | Insurance_Name | Project_id | Minimum_age | Maximum_age | Minimun_Tenor | Maximun_Tenor | Icare_Percent |
|---|---|---|---|---|---|---|---|
| 1 |  | 2 | 0.0 | 19.0 | 0 | 11 | 0.0080 |
| 2 |  | 2 | 0.0 | 19.0 | 12 | 18 | 0.0135 |
| 3 |  | 2 | 0.0 | 19.0 | 19 | 99 | 0.0180 |
| 4 |  | 2 | 20.0 | 45.0 | 0 | 11 | 0.0100 |
| 5 |  | 2 | 20.0 | 45.0 | 12 | 18 | 0.0165 |
| 6 |  | 2 | 20.0 | 45.0 | 19 | 99 | 0.0220 |
| 7 |  | 2 | 46.0 | 55.0 | 0 | 11 | 0.0120 |
| 8 |  | 2 | 46.0 | 55.0 | 12 | 18 | 0.0195 |
| 9 |  | 2 | 46.0 | 55.0 | 19 | 99 | 0.0260 |
| 10 |  | 2 | 56.0 | 65.0 | 0 | 11 | 0.0150 |
| 11 |  | 2 | 56.0 | 65.0 | 12 | 18 | 0.0235 |
| 12 |  | 2 | 56.0 | 65.0 | 19 | 99 | 0.0300 |
| 13 |  | 2 | 0.0 | 0.0 | 9 | 9 |  |
| 14 |  | 2 | 0.0 | 0.0 | 12 | 12 |  |
| 15 |  | 2 | 0.0 | 0.0 | 18 | 18 |  |
| 16 |  | 2 | 0.0 | 0.0 | 24 | 24 |  |
| 17 |  | 2 | 0.0 | 0.0 | 22 | 22 |  |
| 18 |  | 2 | 0.0 | 0.0 | 28 | 28 |  |
| 19 |  | 2 | 0.0 | 0.0 | 34 | 34 |  |
| 20 |  | 2 |  |  | 1 | 1 |  |
| 21 |  | 2 |  |  | 2 | 2 |  |
| 22 |  | 2 |  |  | 3 | 3 |  |
| 23 |  | 2 |  |  | 4 | 4 |  |
| 24 |  | 2 |  |  | 5 | 5 |  |
| 25 |  | 2 |  |  | 6 | 6 |  |
| 26 |  | 2 |  |  | 7 | 7 |  |
| 27 |  | 2 |  |  | 8 | 8 |  |
| 28 |  | 2 |  |  | 10 | 10 |  |
| 29 |  | 2 |  |  | 11 | 11 |  |
| 30 |  | 2 |  |  | 13 | 13 |  |
| 31 |  | 2 |  |  | 14 | 14 |  |
| 32 |  | 2 |  |  | 15 | 15 |  |
| 33 |  | 2 |  |  | 16 | 16 |  |
| 34 |  | 2 |  |  | 17 | 17 |  |
| 35 |  | 2 |  |  | 19 | 19 |  |
| 36 |  | 2 |  |  | 20 | 20 |  |
| 37 |  | 2 |  |  | 21 | 21 |  |
| 38 |  | 2 |  |  | 23 | 23 |  |
| 39 |  | 2 |  |  | 25 | 25 |  |
| 40 |  | 2 |  |  | 26 | 26 |  |

_(ตัด · ทั้งหมด 46 แถว × 14 คอลัมน์)_

### `dbo.MT_ICARE_InsurancePercent_master` · 12 แถว

| ID | Minimun_Age | Maximun_Age | Minimun_Tenor | Maximun_Tenor | Icare_Percent | Active_Status |
|---|---|---|---|---|---|---|
| 1 | 0 | 19 | 0 | 11 | 0.80 | True |
| 2 | 0 | 19 | 12 | 18 | 1.35 | True |
| 3 | 0 | 19 | 19 | 99 | 1.80 | True |
| 4 | 20 | 45 | 0 | 11 | 1.00 | True |
| 5 | 20 | 45 | 12 | 18 | 1.65 | True |
| 6 | 20 | 45 | 19 | 99 | 2.20 | True |
| 7 | 46 | 55 | 0 | 11 | 1.20 | True |
| 8 | 46 | 55 | 12 | 18 | 1.95 | True |
| 9 | 46 | 55 | 19 | 99 | 2.60 | True |
| 10 | 56 | 99 | 0 | 11 | 1.50 | True |
| 11 | 56 | 99 | 12 | 18 | 2.35 | True |
| 12 | 56 | 99 | 19 | 99 | 3.00 | True |

### `dbo.MT_IDCARD_TYPE` · 3 แถว

| Cardtype_ID | Cardtype |
|---|---|
| 1 | บัตรประชาชน |
| 2 | หนังสือเดินทาง |
| 3 | บัตรข้าราชการ |

### `dbo.MT_INSTALLMENT` · 9 แถว

| INSTALL_ID | INSTALL | ACTIVE_UFUND | ACTIVE_PFUND |
|---|---|---|---|
| 1 | 3 | False | False |
| 2 | 6 | False | False |
| 3 | 9 | True | True |
| 4 | 12 | True | True |
| 5 | 18 | True | True |
| 6 | 15 | False | False |
| 7 | 24 | True | True |
| 8 | 36 | True | True |
| 9 | 48 | False | True |

### `dbo.MT_INSURE` · 366 แถว

| INSURE_ID | INSURE_CODE | INSURE_COM_ID | INSURE_BRAND_ID | INSURE_PRODUCT_CODE | INSURE_PRODUCT_NAME | INSURE_PRICE | INSURE_PRICE_PREMIUM |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | 1 | 7CAREPLUS001 | 7 Care+ for Apple iPhone 11 | 1990.0 | 1990.0 |
| 2 | 2 | 1 | 1 | 7CAREPLUS003 | 7 Care+ for Apple iPhone SE | 1990.0 | 1065.0 |
| 3 | 3 | 1 | 1 | 7CAREPLUS001 | 7 Care+ for Apple iPhone12 mini | 3790.0 | 1725.0 |
| 4 | 4 | 1 | 1 | 7CAREPLUS001 | 7 Care+ for Apple iPhone 12 | 3790.0 | 1725.0 |
| 5 | 5 | 1 | 1 | 7CAREPLUS002 | 7 Care+ for Apple iPhone 12 Pro | 3990.0 | 1725.0 |
| 6 | 6 | 1 | 1 | 7CAREPLUS002 | 7 Care+ for Apple iPhone 12 Pro Max | 3990.0 | 1725.0 |
| 7 | 7 | 1 | 1 | 7CAREPLUS004 | 7 Care+ for Apple iPhone XR | 2990.0 | 1065.0 |
| 8 | 8 | 2 | 2 | S8406ZX/A | AppleCare+ for iPhone 11 | 6490.0 | 6490.0 |
| 9 | 9 | 2 | 2 | S8424ZX/A | AppleCare+ for iPhone SE | 2990.0 | 2990.0 |
| 10 | 10 | 2 | 2 | S8930ZX/A | AppleCare+ for iPhone 12 mini | 6490.0 | 6490.0 |
| 11 | 11 | 2 | 2 | S8945ZX/A | AppleCare+ for iPhone 12 | 6490.0 | 6490.0 |
| 12 | 12 | 2 | 2 | S8963ZX/A | AppleCare+ for iPhone 12 Pro | 8300.0 | 8300.0 |
| 13 | 13 | 2 | 2 | S8979ZX/A | AppleCare+ for iPhone 12 Pro Max | 8300.0 | 8300.0 |
| 14 | 14 | 2 | 2 | S8428ZX/A | AppleCare+ for iPhone XR | 6200.0 | 6200.0 |
| 15 | 15 | 2 | 2 | S6539ZX/A | AppleCare+ for iPad 7th Gen / 8th Gen/ iPad Air /… | 2590.0 | 2590.0 |
| 16 | 16 | 2 | 2 | S6539ZX/A | AppleCare+ for iPad 7th Gen / 8th Gen/ iPad Air /… | 2590.0 | 2590.0 |
| 17 | 17 | 2 | 2 | S6539ZX/A | AppleCare+ for iPad 7th Gen / 8th Gen/ iPad Air /… | 2590.0 | 2590.0 |
| 18 | 18 | 2 | 2 | S6539ZX/A | AppleCare+ for iPad 7th Gen / 8th Gen/ iPad Air /… | 2590.0 | 2590.0 |
| 19 | 19 | 2 | 2 | S8622ZX/A | AppleCare+ for iPad Air 10.9 inch | 2330.0 | 2330.0 |
| 20 | 20 | 2 | 2 | S8622ZX/A | AppleCare+ for iPad Air 10.9 inch | 2330.0 | 2330.0 |
| 21 | 21 | 2 | 2 | S6540ZX/A | AppleCare+ for iPad Pro 11 | 5190.0 | 5190.0 |
| 22 | 22 | 2 | 2 | S6540ZX/A | AppleCare+ for iPad Pro 12.9 | 6290.0 | 6290.0 |
| 23 | 23 | 2 | 2 | S6540ZX/A | AppleCare+ for iPad Pro 11 | 5190.0 | 5190.0 |
| 24 | 24 | 2 | 2 | S6540ZX/A | AppleCare+ for iPad Pro 12.9 | 6290.0 | 6290.0 |
| 25 | 25 | 2 | 2 | S6048ZX/A | AppleCare+ for iMac | 5900.0 | 5900.0 |
| 26 | 26 | 2 | 2 | S6048ZX/A | AppleCare+ for iMac | 5900.0 | 5900.0 |
| 27 | 27 | 2 | 2 | S6048ZX/A | AppleCare+ for iMac | 5900.0 | 5900.0 |
| 28 | 28 | 2 | 2 | S6048ZX/A | AppleCare+ for iMac | 5900.0 | 5900.0 |
| 29 | 29 | 2 | 2 | S6048ZX/A | AppleCare+ for iMac | 5900.0 | 5900.0 |
| 30 | 30 | 2 | 2 | S6034ZX/A | AppleCare+ for MacBook / MacBook Air | 6500.0 | 6500.0 |
| 31 | 31 | 2 | 2 | S6034ZX/A | AppleCare+ for MacBook / MacBook Air | 6500.0 | 6500.0 |
| 32 | 32 | 2 | 2 | S6201ZX/A | AppleCare+ for 13-inch MacBook Pro | 9500.0 | 9500.0 |
| 33 | 33 | 2 | 2 | S6201ZX/A | AppleCare+ for 13-inch MacBook Pro | 9500.0 | 9500.0 |
| 34 | 34 | 2 | 2 | S6048ZX/A | AppleCare+ for iMac | 5900.0 | 5900.0 |
| 35 | 35 | 2 | 2 | S6048ZX/A | AppleCare+ for iMac | 5900.0 | 5900.0 |
| 36 | 36 | 2 | 2 | S6048ZX/A | AppleCare+ for iMac | 5900.0 | 5900.0 |
| 37 | 37 | 2 | 2 | S6048ZX/A | AppleCare+ for iMac | 5900.0 | 5900.0 |
| 38 | 38 | 1 | 1 | 7CAREPLUS005 | 7 Care+ for Apple iPhone 13 | 3790.0 | 3790.0 |
| 39 | 39 | 1 | 1 | 7CAREPLUS006 | 7 Care+ for Apple iPhone 13 mini | 3790.0 | 3790.0 |
| 40 | 40 | 1 | 1 | 7CAREPLUS007 | 7 Care+ for Apple iPhone 13 Pro | 3990.0 | 1725.0 |

_(ตัด · ทั้งหมด 366 แถว × 16 คอลัมน์)_

### `dbo.MT_INSURE_BRAND` · 8 แถว

| INSURE_BRAND_ID | INSURE_BRAND_CODE | INSURE_BRAND_NAME | INSURE_COM_ID | INSURE_COMPANY | ACTIVE_STATUS |
|---|---|---|---|---|---|
| 1 | 1 | 7 Care +   | 1 | บริษัท ไอแคร์ ประกันภัย จำกัด (มหาชน) | True |
| 2 | 2 | Apple Care +   | 2 | บริษัท คอมเซเว่น จํากัด (มหาชน) | True |
| 3 | 3 |  | 3 |  | False |
| 1001 | 4 | 7 Care + | 1002 | บริษัท ยูฟิคอน จำกัด | False |
| 1002 | 5 | Apple care + | 1002 | บริษัท ยูฟิคอน จำกัด | True |
| 1003 | 6 | 7 Care + | 1004 | บริษัท เอส พี วี ไอ จำกัด (มหาชน)   | False |
| 1004 | 7 | Apple care + | 1004 | บริษัท เอส พี วี ไอ จำกัด (มหาชน)   | True |
| 1005 | 8 | Cover + | 2 | บริษัท คอมเซเว่น จํากัด (มหาชน) | True |

### `dbo.MT_INSURE_COMPANY` · 5 แถว

| INSURE_COM_ID | INSURE_COM_CODE | COMPANY_NAME | COMPANY_CONTACT_NAME |
|---|---|---|---|
| 1 |  | บริษัท ไอแคร์ ประกันภัย จำกัด (มหาชน) |  |
| 2 |  | บริษัท คอมเซเว่น จํากัด (มหาชน) |  |
| 3 |  |  |  |
| 1002 |  | บริษัท ยูฟิคอน จำกัด |  |
| 1004 |  | บริษัท เอส พี วี ไอ จำกัด (มหาชน)   |  |

### `dbo.MT_INSURE_REVENUE` · 420 แถว

| ID | GROUP_ID | INS_MARGIN | PERIODS_NUMBER_FINAL | INSTALL_NUM | REVENUE_INS_MARGIN | REVENUE_INS_MARGIN_OUTSTD |
|---|---|---|---|---|---|---|
| 1 | 1 | 2265.0 | 6 | 1 | 557.12 | 1559.71 |
| 2 | 1 | 2265.0 | 6 | 2 | 486.93 | 1072.78 |
| 3 | 1 | 2265.0 | 6 | 3 | 408.59 | 664.19 |
| 4 | 1 | 2265.0 | 6 | 4 | 321.45 | 342.74 |
| 5 | 1 | 2265.0 | 6 | 5 | 224.81 | 117.93 |
| 6 | 1 | 2265.0 | 6 | 6 | 117.93 | 0.0 |
| 7 | 2 | 2265.0 | 9 | 1 | 374.25 | 1742.57 |
| 8 | 2 | 2265.0 | 9 | 2 | 347.75 | 1394.82 |
| 9 | 2 | 2265.0 | 9 | 3 | 318.08 | 1076.74 |
| 10 | 2 | 2265.0 | 9 | 4 | 285.02 | 791.72 |
| 11 | 2 | 2265.0 | 9 | 5 | 248.31 | 543.41 |
| 12 | 2 | 2265.0 | 9 | 6 | 207.69 | 335.72 |
| 13 | 2 | 2265.0 | 9 | 7 | 162.86 | 172.87 |
| 14 | 2 | 2265.0 | 9 | 8 | 113.52 | 59.35 |
| 15 | 2 | 2265.0 | 9 | 9 | 59.35 | 0.0 |
| 16 | 3 | 2265.0 | 12 | 1 | 276.58 | 1840.24 |
| 17 | 3 | 2265.0 | 12 | 2 | 264.5 | 1575.75 |
| 18 | 3 | 2265.0 | 12 | 3 | 250.86 | 1324.89 |
| 19 | 3 | 2265.0 | 12 | 4 | 235.55 | 1089.34 |
| 20 | 3 | 2265.0 | 12 | 5 | 218.45 | 870.89 |
| 21 | 3 | 2265.0 | 12 | 6 | 199.43 | 671.46 |
| 22 | 3 | 2265.0 | 12 | 7 | 178.36 | 493.1 |
| 23 | 3 | 2265.0 | 12 | 8 | 155.08 | 338.02 |
| 24 | 3 | 2265.0 | 12 | 9 | 129.46 | 208.56 |
| 25 | 3 | 2265.0 | 12 | 10 | 101.31 | 107.25 |
| 26 | 3 | 2265.0 | 12 | 11 | 70.48 | 36.77 |
| 27 | 3 | 2265.0 | 12 | 12 | 36.77 | 0.0 |
| 28 | 4 | 2265.0 | 18 | 1 | 175.13 | 1941.69 |
| 29 | 4 | 2265.0 | 18 | 2 | 172.11 | 1769.58 |
| 30 | 4 | 2265.0 | 18 | 3 | 168.55 | 1601.03 |
| 31 | 4 | 2265.0 | 18 | 4 | 164.42 | 1436.61 |
| 32 | 4 | 2265.0 | 18 | 5 | 159.69 | 1276.92 |
| 33 | 4 | 2265.0 | 18 | 6 | 154.3 | 1122.62 |
| 34 | 4 | 2265.0 | 18 | 7 | 148.21 | 974.41 |
| 35 | 4 | 2265.0 | 18 | 8 | 141.38 | 833.04 |
| 36 | 4 | 2265.0 | 18 | 9 | 133.74 | 699.29 |
| 37 | 4 | 2265.0 | 18 | 10 | 125.26 | 574.03 |
| 38 | 4 | 2265.0 | 18 | 11 | 115.87 | 458.17 |
| 39 | 4 | 2265.0 | 18 | 12 | 105.51 | 352.66 |
| 40 | 4 | 2265.0 | 18 | 13 | 94.11 | 258.55 |

_(ตัด · ทั้งหมด 420 แถว × 7 คอลัมน์)_

### `dbo.MT_LEVEL` · 8 แถว

| LEVEL_ID | LEVEL |
|---|---|
| 1 | 1 |
| 2 | 2 |
| 3 | 3 |
| 4 | 4 |
| 5 | 5 |
| 6 | 6 |
| 7 | 7 |
| 8 | 8 |

### `dbo.MT_LEVEL_TYPE` · 8 แถว

| LEVEL_TYPE_ID | LEVEL_TYPE |
|---|---|
| 1 | ปริญญาตรี |
| 2 | ปริญญาโท |
| 3 | ปริญญาเอก |
| 4 | ประถมศึกษา |
| 5 | มัธยมศึกษาตอนต้น |
| 6 | มัธยมศึกษาตอนปลาย/ปวช. |
| 7 | อนุปริญญา/ปวส. |
| 8 | เทียบเท่าปริญญาตรี |

### `dbo.MT_MARITAL_STATUS` · 6 แถว

| Mst_ID | MaritalStatus |
|---|---|
| 1 | โสด |
| 2 | สมรส |
| 3 | สมรสไม่จดทะเบียน |
| 4 | หม้าย |
| 5 | หย่า |
| 6 | แยกกันอยู่ |

### `dbo.MT_Narcotic` · 2 แถว

| ID | Narcotic_NAME | Active_Status |
|---|---|---|
| 1 | ไม่เคยมีประวัติการเสพสารเสพติด | True |
| 2 | เคยมีประวัติการเสพสารเสพติด | True |

### `dbo.MT_NATIONALITY` · 1 แถว

| Nation_ID | Nationality |
|---|---|
| 1 | ไทย |

### `dbo.MT_OCCU_GROUP_INCOME` · 2 แถว

| GROUP_INCOME_ID | GROUP_INCOME_NAME |
|---|---|
| 1 | บุคคลทั่วไป |
| 2 | ผู้ประกอบการธุรกิจ (จดทะเบียนบริษัท หรือ ห้างหุ้น… |

### `dbo.MT_OCCU_GROUP_RISK` · 3 แถว

| GROUP_RISK_ID | GROUP_RISK_NAME |
|---|---|
| 1 | ความเสี่ยงปกติ |
| 2 | ความเสี่ยงสูง |
| 3 | ไม่รับพิจารณา |

### `dbo.MT_OCCU_GROUP_TYPE` · 4 แถว

| GROUP_TYPE_ID | GROUP_TYPE_NAME |
|---|---|
| 1 | พนักงานประจำบริษัท  |
| 2 | พนักงานรายวัน / สัญญาจ้าง  |
| 3 | กลุ่มบุคคลทั่วไป ที่อาชีพรายได้ไม่แน่นอน   |
| 4 | ผู้ประกอบการธุรกิจ (จดทะเบียนบริษัท หรือ ห้างหุ้น… |

### `dbo.MT_OCCUPATION` · 43 แถว

| Ocpt_ID | Ocpt_name | Flag_Ocpt | GROUP_INCOME | GROUP_TYPE | GROUP_RISK | Ocpt_Active | Ascend_Name_En |
|---|---|---|---|---|---|---|---|
| 0 | อื่นๆ |  | 1 | 1 | 3 | F          | Others |
| 1 | นักเรียน/นักศึกษา |  | 1 | 3 | 3 | T          | Student |
| 2 | ข้าราชการ |  | 1 | 1 | 1 | T          | Government Officer |
| 3 | พนักงานรัฐวิสาหกิจ |  | 1 | 1 | 1 | T          | State Enterprise Employee |
| 4 | ข้าราชการเกษียณอายุ |  | 1 | 1 | 2 | T          | Retired Government Officer |
| 5 | พนักงานบริษัท/ลูกจ้าง |  | 1 | 1 | 1 | T          | Employee |
| 6 | พ่อบ้าน/แม่บ้าน/ว่างงาน |  | 1 | 3 | 2 | T          | Househusband/Housewife/Unemployed |
| 7 | แพทย์/พยาบาล/เภสัชกร |  | 1 | 1 | 1 | T          | Doctor/Nurse/Pharmacist |
| 8 | ครู/อาจารย์ |  | 1 | 1 | 1 | T          | Teacher/Instructor |
| 9 | นักการเมือง |  | 1 | 1 | 3 | T          | Politician/Family Members or Close Associates |
| 10 | ตำรวจ/ทหาร |  | 1 | 1 | 3 | T          | Police/Military |
| 11 | ผู้พิพากษา/อัยการ |  | 1 | 1 | 3 | T          | Judge/Attorney |
| 12 | นักกฎหมาย/ทนายความ/นักบัญชี |  | 1 | 1 | 3 | T          | Lawyer/Accountant |
| 13 | ค้าขายหาบเร่/แผงลอย |  | 1 | 3 | 2 | T          | Street Vendor |
| 14 | มัคคุเทศก์/นำเที่ยว |  | 1 | 3 | 2 | T          | Tour Guide |
| 15 | ตัวแทน/นายหน้าขายตรงหรือขายประกัน |  | 1 | 3 | 1 | T          | Agent/Insurance Broker |
| 16 | เจ้าหน้าที่ในองค์กรการกุศล/มูลนิธิที่ไม่แสวงหากำไร |  | 1 | 1 | 1 | T          | Charity Officer |
| 17 | สถานบริการที่จำหน่ายสุรา เช่น ผับ บาร์ อาบอบนวด |  | 2 | 4 | 3 | T          | Service place that sells liquor units (pubs, bars… |
| 18 | ค้าอัญมณี/ค้าเพชรพลอย/ค้าทองคำ |  | 2 | 4 | 1 | T          | Gold/Jewellery/Gem/Precious Stone Trading |
| 19 | ธุรกิจขายทอดตลาด/ค้าของเก่า |  | 2 | 4 | 1 | T          | Auction/Antiques Trader |
| 20 | ธุรกิจนำเที่ยว/บริษัททัวร์ |  | 2 | 4 | 1 | T          | Tour/Travel Agency |
| 21 | นายหน้าจัดหางานระหว่างประเทศ |  | 2 | 4 | 1 | T          | International Recruitment Agency |
| 22 | ธุรกิจให้เงินกู้ |  | 2 | 4 | 3 | T          | Financing/Lending Business |
| 23 | ธุรกิจคาสิโน บ่อนการพนัน |  | 2 | 4 | 3 | T          | Casino/Gambling |
| 24 | ธุรกิจรับแลกเปลี่ยนเงิน |  | 2 | 4 | 1 | T          | Money Exchange Business |
| 25 | ธุรกิจรับโอนเงินเข้า-ออกระหว่างประเทศ |  | 2 | 4 | 1 | T          | International Money Transfer Services |
| 26 | ธุรกิจขายอาวุธยุทธภัณฑ์ |  | 2 | 4 | 3 | T          | Arms Dealer/Armaments Trade |
| 27 | ธุรกิจที่ปรึกษาทางการเงิน |  | 2 | 4 | 1 | T          | Financial Couselor |
| 28 | นายหน้าซื้อขายอสังหาริมทรัพย์ |  | 2 | 4 | 1 | T          | Property Agency |
| 29 | ธุรกิจค้าหรือให้เช่ารถยนต์หรือรถจักรยานยนต์ |  | 2 | 4 | 1 | T          | Car, Motorcycle Dealer/Car, Motorcycle Leasing |
| 30 | ธุรกิจการผลิต โรงงาน |  | 2 | 4 | 1 | T          | Manufacturer |
| 31 | โรงพยาบาล คลินิก สถาบันเสริมความงามหรือส่งเสริมสุ… |  | 2 | 4 | 1 | T          | Hospital/Clinic/Beauty Parlor |
| 32 | โรงรับจำนำ |  | 2 | 4 | 1 | T          | Pawn Shop |
| 33 | องค์กรการกุศล |  | 2 | 4 | 2 | T          | Foundations/Charities |
| 34 | ธุรกิจค้าอุปกรณ์อิเล็กทรอนิกส์ เครื่องใช้ไฟฟ้า |  | 2 | 4 | 1 | T          | Electronics Business |
| 35 | ธุรกิจนำเข้าส่งออก |  | 2 | 4 | 1 | T          | Importer/Exporter |
| 36 | ธุรกิจรับเหมาก่อสร้าง |  | 2 | 4 | 1 | T          | Construction Business |
| 37 | ธุรกิจอาหาร/เครื่องดื่ม/กาแฟ |  | 2 | 4 | 1 | T          | Restaurant/Coffee Shop Business |
| 38 | ธุรกิจค้าปลีก/ค้าส่ง |  | 2 | 4 | 1 | T          | Retailer/Wholesaler |
| 39 | ภิกษุ/นักบวช |  | 1 | 3 | 3 | T          | Monk/Priest |

_(ตัด · ทั้งหมด 43 แถว × 10 คอลัมน์)_

### `dbo.MT_PACKAGE_SIM_GROUP_BU` · 3 แถว

| PS_GROUP_BU_ID | PS_GROUP_NAME | DESCRIPTION | ACTIVE_STATUS |
|---|---|---|---|
| 1 | Campaign SIM Normal | เข้าร่วมปกติ | True |
| 2 | Not join Campaign SIM | ไม่เข้าร่วมรายการโปร SIM | True |
| 3 | Campaign SIM Special | เข้าร่วมเงื่อนไขพิเศษ | True |

### `dbo.MT_PARTNER_TYPE` · 12 แถว

| PARTNER_TYPE_ID | PARTNER_TYPE_NAME |
|---|---|
| 1 | Dealer |
| 2 | Insurance |
| 3 | Call Phone Agent |
| 4 | Field Collector Agent |
| 5 | Repossess Agent |
| 6 | Auction Agent |
| 7 | Product Information |
| 8 | Product Condition |
| 9 | Credit Limit |
| 10 | Renew Setup |
| 11 | Model Scoring |
| 12 | Authorized Approve |

### `dbo.MT_PASS_NOTPASS` · 6 แถว

| CHECK_ID | CHECKER_NAME |
|---|---|
| 1 | PASS       |
| 2 | NOT PASS   |
| 3 | เอกสารครบถ้วนเตรียมนำฝาก |
| 4 | เอกสารไม่ครบรอเอกสาร |
| 5 | มีเอกสาร |
| 6 | ไม่มีเอกสาร |

### `dbo.MT_PAY_DOWN_TYPE` · 1 แถว

| PAY_DOWN_ID | PAY_DOWN_TYPE |
|---|---|
| 1 | ชำระเงินสดหน้าร้าน |

### `dbo.MT_PAY_TYPE` · 3 แถว

| PAY_TYPE_ID | PAY_TYPE_NAME |
|---|---|
| 1 | Transfer Bank |
| 2 | Cash |
| 3 | Cheque |

### `dbo.MT_PAY_TYPE_INSURANCE` · 2 แถว

| PAY_INS | PAY_TYPE_NAME |
|---|---|
| 1 | ชำระที่ผ่านบริษัท |
| 2 | ทำประกันภัยเอง |

### `dbo.MT_PERFORMANCE_TYPE` · 6 แถว

| PERFORMANCE_TYPE_ID | PERFORMANCE_TYPE |
|---|---|
| 1 | Welcome Call |
| 2 | Call Phone Bucket 1 |
| 3 | Call Phone Bucket 2 |
| 4 | Call Phone Bucket 3 |
| 5 | Fied Collator |
| 6 | Repossess |

### `dbo.MT_PREFIX` · 4 แถว

| Prefix_ID | Prefix_name |
|---|---|
| 1 | นาย |
| 2 | นาง |
| 3 | นางสาว |
| 4 | อื่น ๆ |

### `dbo.MT_PREFIX_ENG` · 3 แถว

| Prefix_eng_ID | Prefix_name_eng | Prefix_ID |
|---|---|---|
| 1 | Mr. | 1 |
| 2 | Mrs. | 2 |
| 3 | Ms. | 3 |

### `dbo.MT_PRODUCT_TYPE` · 2 แถว

| MT_PRODUCT_TYPE | PRODUCT_TYPE_CODE | PRODUCT_TYPE_NAME |
|---|---|---|
| 2 | 01 | New Product |
| 3 | 02 | Used Product |

### `dbo.MT_Project` · 3 แถว

| ID | Code | Name | Active_Status | CreateDate | CreateBy | UpdateDate | UpdateBy |
|---|---|---|---|---|---|---|---|
| 1 | 01 | UFUND | True | 2024-03-19 | SYSTEM |  |  |
| 2 | 02 | PARTNER | True | 2024-03-19 | SYSTEM |  |  |
| 3 | 03 | PFUND | True | 2024-03-19 | SYSTEM |  |  |

_(ตัด · ทั้งหมด 3 แถว × 9 คอลัมน์)_

### `dbo.MT_PROVINCE` · 77 แถว

| ZONE_ID |
|---|
| 1 |
| 1 |
| 1 |
| 1 |
| 1 |
| 1 |
| 1 |
| 1 |
| 1 |
| 2 |
| 2 |
| 2 |
| 2 |
| 2 |
| 2 |
| 2 |
| 2 |
| 2 |
| 2 |
| 2 |
| 2 |
| 2 |
| 2 |
| 3 |
| 3 |
| 3 |
| 3 |
| 3 |
| 3 |
| 3 |
| 3 |
| 3 |
| 3 |
| 3 |
| 3 |
| 3 |
| 3 |
| 3 |
| 3 |
| 4 |

_(ตัด · ทั้งหมด 77 แถว × 1 คอลัมน์)_

### `dbo.MT_RACE` · 1 แถว

| Race_ID | Race |
|---|---|
| 1 | ไทย |

### `dbo.MT_REASON_RETURN_ASSETS` · 2 แถว

| REASON_CTA_ID | REASON_RETURN_ASSETS |
|---|---|
| 1 | เครื่องมีปัญหา (Software) |
| 2 | เครื่องมีปัญหา (Hardware) |

### `dbo.MT_RELATIONSHIP_REF` · 5 แถว

| RELATION_REF_ID | RELATION_REF_NAME |
|---|---|
| 1 | บิดา / มารดา |
| 2 | ญาติ |
| 3 | เพื่อน |
| 4 | ครูที่ปรึกษา |
| 5 | พี่/น้อง |

### `dbo.MT_REMARK_CREDIT_NOTE` · 2 แถว

| REMARK_CREDIT_NOTE_ID | REMARK_CREDIT_NOTE_NAME | ACTIVE_STATUS |
|---|---|---|
| 1 | สินค้าผิดข้อกำหนดที่ตกลงกัน | True |
| 2 | คำนวณราคาผิดพลาด | True |

### `dbo.MT_REPAY_TYPE` · 5 แถว

| MT_REPAY_TYPE | REPAY_TYPE_NAME |
|---|---|
| 1 | เงินดาวน์ |
| 2 | ค่างวดเช่าซื้อ |
| 3 | ค่าเบี้ยปรับ |
| 4 | ค่าติดตามทวงถาม |
| 5 | ค่าเช่าซื้อ |

### `dbo.MT_RESIDENCE_STATUS` · 16 แถว

| RESIDENCE_ID | RESIDENCE_NAME | PROJECT_NAME |
|---|---|---|
| 1 | เจ้าของบ้าน | STUDENDT |
| 2 | เจ้าบ้าน | STUDENDT |
| 3 | บ้านพ่อ,แม่ | STUDENDT |
| 4 | บ้านพี่,น้อง | STUDENDT |
| 5 | บ้านคู่สมรส | STUDENDT |
| 6 | อาศัยอยู่กับญาติ | STUDENDT |
| 7 | อาศัยอยู่กับเพื่อน | STUDENDT |
| 8 | หอพัก | STUDENDT |
| 9 | บ้านเช่า | STUDENDT |
| 10 | บ้านสวัสดิการ | STUDENDT |
| 11 | บ้านตนเอง | PERSONAL |
| 12 | กำลังผ่อน | PERSONAL |
| 13 | อยู่กับครอบครัว | PERSONAL |
| 14 | บ้านเช่า | PERSONAL |
| 15 | อยู่กับเพื่อน | PERSONAL |
| 16 | บ้านพักสวัสดิการ | PERSONAL |

### `dbo.MT_REWORK_TOPIC_KEY` · 53 แถว

| KEY_ID | NAME | VALUE_TYPE | ACTIVE_STATUS |
|---|---|---|---|
| A_PHONE_WORK | เบอร์โทรศัพท์ที่ทำงาน |  | False |
| A1_BUILDING | อาคาร |  | False |
| A1_DISTRICT | เขต/อำเภอ |  | False |
| A1_FLOOR | ชั้น |  | False |
| A1_LIVEING_TIME | ระยะเวลาที่อาศัย (ปี) |  | False |
| A1_MOI | หมู่ที่ |  | False |
| A1_NO | บ้านเลขที่ |  | False |
| A1_OWNER_TYPE | ลักษณะที่อยู่อาศัย |  | False |
| A1_POSTALCODE | รหัสไปรษณีย์ |  | False |
| A1_PROVINCE | จังหวัด |  | False |
| A1_ROAD | ถนน |  | False |
| A1_SOI | ซอย |  | False |
| A1_SUBDISTRICT | แขวง/ตำบล |  | False |
| A1_VILLAGE | หมู่บ้าน/โครงการ |  | False |
| ACKNOWLEDGE_ID | รู้จัก UFUND จากช่องทางไหน |  | False |
| ACTUAL_CREDIT | วงเงินที่ได้รับ | NUMBER | False |
| AGE | อายุ |  | False |
| BANK_NAME | ชื่อธนาคารที่รับเงินเดือน |  | True |
| BIRTHDAY | วันเกิด |  | False |
| CAR_PAYMENT | ค่าผ่อนยานพาหนะ |  | False |
| COMPANY_ADDRESS | ที่อยู่ที่ทำงาน |  | False |
| COMPANY_NAME | ชื่อบริษัท | TEXT | True |
| CREDIT_CARD_PAYMENT | ค่างวดบัตรเครดิต |  | False |
| DOC_CREDIT | เอกสารประกอบสินเชื่อ |  | True |
| DOC_CREDIT_LEVEL_TYPE | ประเภทเอกสารประกอบสินเชื่อ (หลัก) |  | False |
| DOC_CREDIT_OTHER | เอกสารประกอบสินเชื่อเพิ่มเติม |  | True |
| DOC_CREDIT_TYPE | ประเภทเอกสารประกอบสินเชื่อ | CREDIT_TYPE | True |
| DOC_OTHER | เอกสารอื่นๆ |  | True |
| EMAIL | อีเมล |  | False |
| FACE_FILE | ภาพถ่ายคู่กับสำเนาบัตรประชาชน |  | True |
| FIRST_NAME | ชื่อ |  | False |
| HOUSE_PAYMENT | ค่าผ่อนบ้าน |  | False |
| IDCARD_FILE | สำเนาบัตรประชาชน |  | True |
| JOB_EXPEREINCE_MONTH | อายุงาน เดือน |  | False |
| JOB_EXPEREINCE_YEAR | อายุงาน ปี |  | False |
| JOB_POSITION | ต่ำแหน่งงาน |  | False |
| LAST_NAME | นามสกุล |  | False |
| LEVEL_TYPE | ระดับการศึกษา |  | False |
| MARITAL_STATUS | สถานะภาพ |  | False |
| NUMBER_OF_CHILDREN | จำนวนบุตร |  | False |

_(ตัด · ทั้งหมด 53 แถว × 4 คอลัมน์)_

### `dbo.MT_RQ_TYPE_REJECT` · 4 แถว

| id | RQ_TYPE_REJECT_ID | RQ_TYPE_REJECT_NAME | ACTIVE |
|---|---|---|---|
| 1 | 1 | สร้างใบคำขอซ้ำ | T |
| 2 | 2 | เปลี่ยนข้อมูลสินค้า | T |
| 3 | 3 | แก้ไขจำนวนเงินดาวน์ | T |
| 4 | 99 | อื่นๆ | T |

### `dbo.MT_RSM_ASM` · 427 แถว

| BRANCH_ID | RSM | ASM |
|---|---|---|
| 859 | กฤตยาภรณ์ | สุวิมล |
| 1071 | ธนธัส | วรเดช |
| 704 | ธนธัส | วรเดช |
| 705 | ธัญพัฒน์ | พงษ์ศักดิ์ |
| 706 | ทัชชกร | พฤฒิชัย |
| 707 | อรรณพ | ทศพล |
| 708 | อรรณพ | ปรินาท |
| 709 | อรรณพ | ปรินาท |
| 766 | ธนธัส | วรเดช |
| 260 | ธนธัส | วรรณวนัส |
| 417 | ชัยชนะ | พีระศักดิ์ |
| 865 | ชัยชนะ | พีระศักดิ์ |
| 1564 | ชัยรัตน์ | อลิสา |
| 1179 | ชัยชนะ | สุมณฑาณัช |
| 1558 | ธนธัส | ภูมิวัฒน์ |
| 1559 | ธนธัส | พีรัชชญาร์ |
| 565 | อรรณพ | ฤทธิรงค์ |
| 1567 | ธัญพัฒน์ | วัชราภรณ์ |
| 103 | ธัญพัฒน์ | พงษ์ศักดิ์ |
| 106 | นิติธร | วีรานุวัติ |
| 109 | นิติธร | วีรานุวัติ |
| 112 | นิติธร | วีรานุวัติ |
| 114 | นิติธร | วีรานุวัติ |
| 115 | นิติธร | วีรานุวัติ |
| 116 | อรรณพ | ปรินาท |
| 118 | นิติธร | วีรานุวัติ |
| 134 | อรรณพ | ปรินาท |
| 197 | จามร | ณัฐกานต์ |
| 243 | อรรณพ | ทศพล |
| 246 | ชัยชนะ | สมยศ |
| 249 | ทัชชกร | นงนุช |
| 251 | นิติธร | วีรานุวัติ |
| 255 | ชัยรัตน์ | ฐิติรัตน์ |
| 272 | ทัชชกร | ณรงค์ |
| 273 | ทัชชกร | ธรรญ์ภิสิษฐ์ |
| 282 | ชัยชนะ | เลิศลักษณ์ |
| 298 | ทัชชกร | ธรรญ์ภิสิษฐ์ |
| 315 | ธัญพัฒน์ | จิตรา |
| 335 | นิติธร | วีรานุวัติ |
| 362 | ธัญพัฒน์ | จิตรา |

_(ตัด · ทั้งหมด 427 แถว × 3 คอลัมน์)_

### `dbo.MT_SALARY_RANGE` · 11 แถว

| SALARY_RANGE_ID | SALARY_RANGE_MAX | SALARY_RANGE_MIN | SALARY_RANGE_CODE |
|---|---|---|---|
| 1 | 7999.99 | 1 | 01 |
| 2 | 9999.99 | 8000 | 02 |
| 3 | 11999.99 | 10000 | 03 |
| 4 | 14999.99 | 12000 | 04 |
| 5 | 19999.99 | 15000 | 05 |
| 6 | 29999.99 | 20000 | 06 |
| 7 | 49999.99 | 30000 | 07 |
| 8 | 79999.99 | 50000 | 08 |
| 9 | 99999.99 | 80000 | 09 |
| 10 | 199999.99 | 100000 | 10 |
| 11 | 99999999.00 | 200000 | 11 |

### `dbo.MT_SETUP_STATUS` · 7 แถว

| SETUP_STATUS_ID | SETUP_STATUS_NAME |
|---|---|
| 1 | Save Draft |
| 2 | Wait Manager Approve |
| 3 | Approve |
| 4 | Rework |
| 5 | Reject |
| 6 | Active |
| 7 | In-active |

### `dbo.MT_SMS` · 9 แถว

| SMS_ID | MESSAGE | DETAIL |
|---|---|---|
| 1 | ท่านได้ทำการสมัครขอเช่าซื้อเรียบร้อยแล้ว กรุณารอต… | KCY/Application |
| 2 | รายการของท่านได้รับการอนุมัติแล้ว กรุณาชำระเงินดา… | CA/APPROVE/USTORE |
| 3 | รายการของท่านได้รับการอนุมัติแล้ว กรุณาชำระเงินดา… | CA/APPROVE/Studio7/MAC/IPAD |
| 4 | รายการของท่านได้รับการอนุมัติแล้ว กรุณาชำระเงินดา… | CA/APPROVE/Studio7/IPHNOE |
| 5 | รายการของท่านได้รับการอนุมัติแล้ว กรุณาชำระเงินดา… | CA/APPROVE/Studio7/IPHNOE |
| 6 | รายการของท่านยังไม่สมบูรณ์ กรุณาติดต่อสาขาเพื่อแก… | CA/Rework |
| 7 | รายการของท่านไม่ผ่านเงื่อนไขบริษัท ขอบคุณที่ให้คว… | CA/Reject |
| 8 | สัญญาเช่าซื้อของท่านเลขที่ [CONTRACT_NUMBER] ตรวจ… |  |
| 9 | ขอบคุณที่ให้ความสนใจสมัคร UFund Approve Code ของค… | Pre-Approve   |

### `dbo.MT_SMS_OTP` · 10 แถว

| ID | STATUS | REF_CODE | OTP_CODE | EXPIRYDATE | USED_AT | MESSAGE_ID | SCB_REF_NO |
|---|---|---|---|---|---|---|---|
| 14 | NEW | xxyZpI | 299238 | 2024-06-25 15:16:46.640 |  | 05916f04-5c77-409d-8fd8-eb2783b4a239 |  |
| 15 | NEW | UUwYhh | 681083 | 2024-06-25 15:18:20.837 |  | 8e34c8de-c6da-4366-a1ab-8d7b2dc1c972 |  |
| 16 | NEW | rgVIJM | 130755 | 2024-06-25 15:19:50.597 |  | 3c4b0681-d10e-44b7-8331-0eb3c5a66ac3 |  |
| 17 | NEW | MwtLeU | 794367 | 2024-06-25 15:21:55.660 |  | 786e69da-7129-4fae-8ccb-6f02645fe939 |  |
| 18 | UESED | JDOyqo | 718923 | 2024-06-25 15:48:07.687 | 2024-06-25 15:47:42.147 | 4b6d4b31-9b5b-4e35-9a1e-c45989554d00 |  |
| 19 | NEW | LSTxBV | 449457 | 2025-05-29 13:57:06.777 |  | bbc44f7e-32b9-4e2e-ae29-4cbe695e05b8 |  |
| 20 | NEW | uZeaOS | 861292 | 2026-11-14 08:19:51.207 |  | 983f86be-8812-4d15-8050-f12ff73ee888 |  |
| 21 | NEW | eXxfvN | 835019 | 2026-11-14 08:49:00.790 |  | 6a36323f-6ad4-4a87-b6e1-bfd6081de237 |  |
| 22 | NEW | KQsWGa | 230404 | 2026-11-14 08:49:59.047 |  | 86461479-7b5c-438f-836e-f1b417fa2940 |  |
| 23 | NEW | AmptCt | 102890 | 2026-11-14 08:51:28.507 |  | d23c6230-2f03-40d0-9f0e-2357b9174bc7 |  |

### `dbo.MT_SOURCE_INCOME` · 2 แถว

| SOURCE_INCOME_ID | SOURCE_INCOME |
|---|---|
| 1 | บิดามารดา |
| 2 | เงินรายเดือน |

### `dbo.MT_STATUS` · 61 แถว

| HP_STA_ID | STA_NAME |
|---|---|
| 1 | Save draft |
| 2 | Wait Checker |
| 3 | Wait Approve |
| 4 | Approve |
| 5 | Rework |
| 6 | Reject |
| 7 | Wait Registration ABM |
| 8 | Wait Deliver |
| 9 | ลูกหนี้ปกติ |
| 10 | Delived |
| 11 | Auto Approve |
| 12 | Wait Key Serial Number |
| 13 | Approve Return Assets |
| 14 | Rework Return Assets |
| 15 | Reject Return Assets |
| 16 | Wait Registration ABM |
| 17 | Wait Deliver |
| 18 | Wait Return Assets |
| 19 | Wait Generate |
| 20 | Generate |
| 21 | Wait Deposit Contract |
| 22 | Deposit Complete |
| 23 | Wait Welcome Call |
| 24 | Wait Contact Again |
| 25 | New Import |
| 26 | Import Complete |
| 27 | Quotation |
| 28 | Convert Application |
| 29 | Active |
| 30 | In active |
| 31 | Wait Repay |
| 32 | Wait Repay by Transaction |
| 33 | Repay Complete |
| 34 | Wait Generate |
| 35 | Generate Complete |
| 36 | Confirm Payment Complete |
| 37 | Not Confirm Payment |
| 38 | Wait Payment |
| 39 | Payment Complete |
| 40 | Close Contract |

_(ตัด · ทั้งหมด 61 แถว × 2 คอลัมน์)_

### `dbo.MT_SUBJECT` · 1 แถว

| MT_SUBJECT | SUBJECT_CODE | SUBJECT_NAME | MT_FACULTY_ID |
|---|---|---|---|
| 1 | 00 | ไม่ระบุ | 1 |

### `dbo.MT_TFF_PROJECT` · 1 แถว

| ID | ProjectName | ActiveStatus | CreateDate | UpdateDate | CreateBy | UpdateBy |
|---|---|---|---|---|---|---|
| 2 | Global | 1 | 2023-01-20 11:26:24.690 | 2023-01-20 11:26:24.690 | SYSTEM | SYSTEM |

### `dbo.MT_TRADE_IN_TYPE` · 2 แถว

| TRADE_IN_TYPE_ID | TRADE_IN_TYPE_DETAIL |
|---|---|
| 1 | เข้าร่วม |
| 2 | ไม่เข้าร่วม |

### `dbo.MT_TYPE_APPROVAL` · 3 แถว

| ID | DESCRIPTION_TYPE | ACTIVE_STATUS | CREATEDATE |
|---|---|---|---|
| 1 | Egg Digital | True | 2025-06-10 |
| 2 | Pay Next Extra | True | 2025-06-10 |
| 3 | Credit Card | True | 2025-06-23 |

### `dbo.MT_TYPE_PAYMENT` · 5 แถว

| TYPE_PAY_ID | TYPE_PAYMENT |
|---|---|
| 1 | ค่ารถยนต์ |
| 2 | ค่า Commission |
| 3 | ค่า Commission Extra 1 |
| 4 | ค่า Commission Extra 2 |
| 5 | ค่า Commission Extra 3 |

### `dbo.MT_Ufund_Acknwoledge` · 25 แถว

| ID | Acknowledge_Name | Active_Status |
|---|---|---|
| 1 | Facebook UFund | True |
| 2 | Facebook Ustore | True |
| 3 | Facebook Group UFund | True |
| 4 | Facebook Studio7 | True |
| 5 | Facebook BNN | True |
| 6 | Instagram | True |
| 7 | Google Search | True |
| 8 | โฆษณาบนเว็ปอื่นๆ | True |
| 9 | Tiktok | True |
| 10 | Twitter | True |
| 11 | website UFund.in.th | True |
| 12 | Line | True |
| 13 | เพื่อนแนะนำ | True |
| 14 | พนักงานสาขาแนะนำ | True |
| 15 | Thailand Mobile Expo | True |
| 16 | Big Bonus 2025@Mega Bangna | False |
| 17 | BaNANA Commart Thailand 2025 #3 | False |
| 18 | BaNANA Mobile & Gadget Fest 2025 @T21 Asok | False |
| 19 | BaNANA Big Bonus 2025 @Future Park | False |
| 20 | BaNANA Com & Mobile Fest 2025 @The Mall Bangkapi | False |
| 21 | Commart Thailand 2026 #1 @Bitec Bangna (BaNANA) | False |
| 22 | BaNANA Mobile & Com Fest 2026 @Central Rama 2 | False |
| 23 | BaNANA Outlet x Studio7 ลดทลายคลัง 2026 @BaNANA O… | False |
| 24 | BaNANA IT & Mobile Expo 2026 @Central Ayutthaya | False |
| 25 | BaNANA MegaCom 2026 @Fashion Island  | True |

### `dbo.MT_WORK_SCHEDULE` · 1 แถว

| ID | FORM_NAME | ACTIVE_STATUS | SCHEDULE_DATE | REMARK | CREATE_ByName | UPDATE_ByName |
|---|---|---|---|---|---|---|
| 1 | Privilege | True | 2021-09-30 20:00:00 | Disable Form Privilege | SYSTEMS | SYSTEMS |

### `dbo.MT_ZONE` · 7 แถว

| MT_ZONE_ID | ZONE_ENG |
|---|---|
| 1 | N |
| 2 | S |
| 3 | C |
| 4 | W |
| 5 | E |
| 6 | EN |
| 7 | GT |

### `dbo.SETUP_APPROVAL_HISTORY` · 50 แถว

| APR_HISTORY_ID | PARTNER_ID | APR_TYPE | APR_DATE | APR_NAME | STATUS_ID | MEMO |
|---|---|---|---|---|---|---|
| 115 | 116 | 9 | 2020-06-24 | k2admin | 2 |  |
| 116 | 116 | 9 | 2020-06-24 | Super Manager | 3 |  |
| 117 | 119 | 9 | 2020-06-24 | k2admin | 2 |  |
| 118 | 119 | 9 | 2020-06-24 | Super Manager | 3 |  |
| 119 | 121 | 9 | 2020-06-24 | k2admin | 2 |  |
| 120 | 122 | 9 | 2020-06-24 | k2admin | 2 |  |
| 121 | 123 | 9 | 2020-06-24 | k2admin | 2 |  |
| 122 | 124 | 9 | 2020-06-24 | k2admin | 2 |  |
| 123 | 125 | 9 | 2020-06-24 | k2admin | 2 |  |
| 124 | 126 | 9 | 2020-06-24 | k2admin | 2 |  |
| 125 | 126 | 9 | 2020-06-24 | Super Manager | 3 |  |
| 126 | 125 | 9 | 2020-06-24 | Super Manager | 3 |  |
| 127 | 124 | 9 | 2020-06-24 | Super Manager | 3 |  |
| 128 | 123 | 9 | 2020-06-24 | Super Manager | 3 |  |
| 129 | 122 | 9 | 2020-06-24 | Super Manager | 3 |  |
| 130 | 121 | 9 | 2020-06-24 | Super Manager | 3 |  |
| 131 | 131 | 9 | 2020-07-18 | K2Admin | 2 |  |
| 132 | 131 | 9 | 2020-07-18 | Super Manager | 3 |  |
| 133 | 132 | 9 | 2020-07-18 | K2Admin | 2 |  |
| 134 | 133 | 9 | 2020-07-18 | K2Admin | 2 |  |
| 135 | 134 | 9 | 2020-07-18 | K2Admin | 2 |  |
| 136 | 135 | 9 | 2020-07-18 | K2Admin | 2 |  |
| 137 | 136 | 9 | 2020-07-18 | K2Admin | 2 |  |
| 138 | 137 | 9 | 2020-07-18 | K2Admin | 2 |  |
| 139 | 138 | 9 | 2020-07-18 | K2Admin | 2 |  |
| 140 | 139 | 9 | 2020-07-18 | K2Admin | 2 |  |
| 141 | 139 | 9 | 2020-07-18 | Super Manager | 3 |  |
| 142 | 138 | 9 | 2020-07-18 | Super Manager | 3 |  |
| 143 | 137 | 9 | 2020-07-18 | Super Manager | 3 |  |
| 144 | 136 | 9 | 2020-07-18 | Super Manager | 3 |  |
| 145 | 135 | 9 | 2020-07-18 | Super Manager | 3 |  |
| 146 | 134 | 9 | 2020-07-18 | Super Manager | 3 |  |
| 147 | 133 | 9 | 2020-07-18 | Super Manager | 3 |  |
| 148 | 132 | 9 | 2020-07-18 | Super Manager | 3 |  |
| 149 | 140 | 9 | 2020-07-18 | K2Admin | 2 |  |
| 150 | 141 | 9 | 2020-07-18 | K2Admin | 2 |  |
| 151 | 142 | 9 | 2020-07-18 | K2Admin | 2 |  |
| 152 | 143 | 9 | 2020-07-18 | K2Admin | 2 |  |
| 153 | 144 | 9 | 2020-07-18 | K2Admin | 2 |  |
| 154 | 145 | 9 | 2020-07-18 | K2Admin | 2 |  |

_(ตัด · ทั้งหมด 50 แถว × 7 คอลัมน์)_

### `dbo.SETUP_AUTHORIZED_APPROVE` · 2 แถว

| SETUP_APR_ID | APPROVE_CODE | APPROVE_NAME | EFFECTIVE_DATE | END_DATE | NOTICE_MONTH | REMARK | STATUS_ID |
|---|---|---|---|---|---|---|---|
| 101 | 2020102 | APPROVE2020102 | 2020-05-11 | 2021-05-11 | 90 | ไม่มี | 6 |
| 102 | 2020103 | APPROVE2020103 | 2020-05-31 | 2021-05-31 | 90 |  | 6 |

_(ตัด · ทั้งหมด 2 แถว × 9 คอลัมน์)_

### `dbo.SETUP_AUTHORIZED_APPROVE_LIST` · 6 แถว

| LIST_APR_ID | SETUP_APR_ID | LIST_HP_AMT | LIST_SCORING | LIST_APPROVE |
|---|---|---|---|---|
| 1 | 101 | มากกว่า 40,000 บาท | มากกว่าเท่ากับ 60 คะแนน | Auto Approve |
| 2 | 101 | มากกว่า 40,000 บาท | อยู่ระหว่าง 41 ถึง 59 คะแนน | Authorized Group 1 |
| 3 | 101 | มากกว่า 40,000 บาท | อยู่ระหว่าง 30 ถึง 40 คะแนน | Authorized Group 1 |
| 4 | 101 | ไม่เกิน 40,000 บาท | มากกว่าเท่ากับ 50 คะแนน | Auto Approve |
| 5 | 101 | ไม่เกิน 40,000 บาท | อยู่ระหว่าง 30 ถึง 49 คะแนน | Authorized Group 1 |
| 6 | 102 | มากกว่า 20,000 บาทขึ้นไป | มากกว่า 50 คะแนน | Authorized Group 1 |

### `dbo.SETUP_COMPANY` · 4 แถว

| COMPANY_ID | COMPANY_CODE | C_NAME_EN | C_BUSINESS_SIZE | C_REGIST_NO | C_BUSINESS_INCOME | C_EXPENSE | C_BUSINESS_YEAR |
|---|---|---|---|---|---|---|---|
| 121 | 20200122 |  |  | 0105558011806 |  |  |  |
| 123 |  |  |  |  |  |  |  |
| 124 |  |  |  |  |  |  |  |
| 125 |  |  |  |  |  |  |  |

_(ตัด · ทั้งหมด 4 แถว × 30 คอลัมน์)_

### `dbo.SETUP_CREDIT_LIMIT` · 27 แถว

| CREDIT_LIMT_ID | CREDIT_LIMT_CODE | PRODUCT_TYPE | PROJECT_NAME | OCCUPATION_ID | UNIVERSITY_ID | CAMPUS_ID | FACULTY_ID |
|---|---|---|---|---|---|---|---|
| 115 | 01CU1 | 2 | เงื่อนไขจุฬาลงกรณ์มหาวิทยาลัย | 2 | 2 |  |  |
| 116 | 01RSU1 | 2 | เงื่อนไขมหาวิทยาลัยรังสิต | 2 | 3 |  |  |
| 119 | 01UTCC1 | 2 | เงื่อนไขมหาวิทยาลัยหอการค้าไทย | 2 | 4 |  |  |
| 121 | 01CMU1 | 2 | เงื่อนไขมหาวิทยาลัยเชียงใหม่ | 2 | 7 |  |  |
| 122 | 01KMUTT1 | 2 | เงื่อนไขมหาวิทยาลัยเทคโนโลยีพระจอมเกล้าธนบุรี | 2 | 6 |  |  |
| 123 | 01KKU1 | 2 | เงื่อนไขมหาวิทยาลัยขอนแก่น | 2 | 8 |  |  |
| 124 | 01SPU1 | 2 | เงื่อนไขมหาวิทยาลัยศรีปทุม | 2 | 5 |  |  |
| 125 | 01SDU1 | 2 | เงื่อนไขมหาวิทยาลัยสวนดุสิต | 2 | 10 |  |  |
| 126 | 01KMITL1 | 2 | เงื่อนไขสถาบันเทคโนโลยีพระจอมเกล้าเจ้าคุณทหารลาดก… | 2 | 9 |  |  |
| 131 | 01CU1 | 2 | จุฬาลงกรณ์มหาวิทยาลัย | 2 | 2 |  |  |
| 132 | 01RSU1 | 2 | มหาวิทยาลัยรังสิต | 2 | 3 |  |  |
| 133 | 01UTCC1 | 2 | มหาวิทยาลัยหอการค้าไทย | 2 | 4 |  |  |
| 134 | 01CMU1 | 2 | มหาวิทยาลัยเชียงใหม่ | 2 | 7 |  |  |
| 135 | 01KMUTT1 | 2 | มหาวิทยาลัยเทคโนโลยีพระจอมเกล้าธนบุรี | 2 | 6 |  |  |
| 136 | 01KKU1 | 2 | มหาวิทยาลัยขอนแก่น | 2 | 8 |  |  |
| 137 | 01SPU1 | 2 | มหาวิทยาลัยศรีปทุม | 2 | 5 |  |  |
| 138 | 01SDU1 | 2 | มหาวิทยาลัยสวนดุสิต | 2 | 10 |  |  |
| 139 | 01KMITL1 | 2 | สถาบันเทคโนโลยีพระจอมเกล้าเจ้าคุณทหารลาดกระบัง | 2 | 9 |  |  |
| 140 | 01TU1 | 2 | มหาวิทยาลัยธรรมศาสตร์ | 2 | 11 |  |  |
| 141 | 01MU1 | 2 | มหาวิทยาลัยมหิดล | 2 | 12 |  |  |
| 142 | 01KU1 | 2 | มหาวิทยาลัยเกษตรศาสตร์ | 2 | 13 |  |  |
| 143 | 01SWU1 | 2 | มหาวิทยาลัยศรีนครินทรวิโรฒ | 2 | 14 |  |  |
| 144 | 01ABAC1 | 2 | มหาวิทยาลัยอัสสัมชัญ | 2 | 15 |  |  |
| 145 | 01BU1 | 2 | มหาวิทยาลัยกรุงเทพ | 2 | 16 |  |  |
| 146 | 01BUU1 | 2 | มหาวิทยาลัยบูรพา | 2 | 17 |  |  |
| 147 | 01SSRU1 | 2 | มหาวิทยาลัยราชภัฏสวนสุนันทา | 2 | 18 |  |  |
| 148 | 01149 | 2 | มหาวิทยาลัยอื่น ๆ | 2 | 0 |  |  |

_(ตัด · ทั้งหมด 27 แถว × 19 คอลัมน์)_

### `dbo.SETUP_GUARANTOR_CONDITION` · 10 แถว

| SETUP_GUAR_ID | SETUP_TYPE | SETUP_GROUP_OCCU | CONDITION_DES | CONDITION_MIN | CONDITION_MAX | CONDITION_VALUE | RESULT |
|---|---|---|---|---|---|---|---|
| 1 | AGE | 0 | อายุผู้ค้ำประกัน   | 20 | 60 |  | PASS |
| 2 | INCOME | 1 | รายได้ผู้ค้ำประกัน  บุคคลทั่วไป  | 8000 | 999999999 |  | PASS |
| 3 | INCOME | 2 | รายได้ผู้ค้ำประกัน  ผู้ประกอบการธุรกิจ  | 20000 | 999999999 |  | PASS |
| 4 | WORKAGE | 1 | อายุงาน  พนักงานประจำบริษัท  | 4 | 9999 |  | PASS |
| 5 | WORKAGE | 2 | อายุงาน  พนักงานรายวัน / สัญญาจ้าง  | 6 | 9999 |  | PASS |
| 6 | WORKAGE | 3 | อายุงานกลุ่มบุคคลทั่วไป | 12 | 9999 |  | PASS |
| 7 | WORKAGE | 4 | อายุงานผู้ประกอบการธุรกิจ | 12 | 9999 |  | PASS |
| 8 | RISK | 1 | กลุ่มอาชีพความเสี่ยงปกติ   |  |  |  | PASS |
| 9 | RISK | 2 | กลุ่มอาชีพความเสี่ยงสูง   |  |  |  | PASS |
| 10 | RISK | 3 | กลุ่มอาชีพที่ไม่รับพิจารณา   |  |  |  | NOTPASS |

### `dbo.SETUP_MT_MODEL` · 1 แถว

| MODEL_ID | MODEL_NAME | START_DATE | END_DATE | ACTIVE_STATUS |
|---|---|---|---|---|
| 1 | MODEL20220301 | 2022-03-23 |  | True |

### `dbo.SETUP_MT_MODEL_CONDITION` · 6 แถว

| CONDITION_ID | MODEL_ID | CONDITION_NAME | INPUT_REFERENCE | ACTIVE_STATUS |
|---|---|---|---|---|
| 1 | 1 | Product price (Inc. VAT) | PROD_SUM_PRICE | True |
| 2 | 1 | Down amount (Inc. VAT) | DOWN_SUM_AMT | True |
| 3 | 1 | Customer age | AGE | True |
| 4 | 1 | Gender | SEX | True |
| 5 | 1 | Tenor | INSTALL_NUM | True |
| 6 | 1 | Total Band | BAND | True |

### `dbo.SETUP_MT_MODEL_CONDITION_DETAIL` · 24 แถว

| CONDITION_DETAIL_ID | MODEL_ID | CONDITION_ID | DETAIL_MINSCORE | DETAIL_MAXSCORE | DETAIL_TYPE | DETAIL_DESCRIPTION | SCORE |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | 0.0000 | 0.0000 | Missing | Missing | 118 |
| 2 | 1 | 1 | -10000000.0000 | 20000.0000 | Length | x<=20000 | 139 |
| 3 | 1 | 1 | 20000.0000 | 30000.0000 | Length | 20000<x<=30000 | 136 |
| 4 | 1 | 1 | 30000.0000 | 10000000.0000 | Length | x>30000 | 118 |
| 5 | 1 | 2 | 0.0000 | 0.0000 | Missing | Missing | 123 |
| 6 | 1 | 2 | -10000000.0000 | 4500.0000 | Length | x<=4500 | 123 |
| 7 | 1 | 2 | 4500.0000 | 10000000.0000 | Length | x>4500 | 137 |
| 8 | 1 | 3 | 0.0000 | 0.0000 | Missing | Missing | 121 |
| 9 | 1 | 3 | -10000000.0000 | 19.0000 | Length | x<=19 | 140 |
| 10 | 1 | 3 | 19.0000 | 20.0000 | Length | 19<x<=20 | 137 |
| 11 | 1 | 3 | 20.0000 | 21.0000 | Length | 20<x<=21 | 132 |
| 12 | 1 | 3 | 21.0000 | 22.0000 | Length | 21<x<=22 | 130 |
| 13 | 1 | 3 | 22.0000 | 10000000.0000 | Length | x>22 | 121 |
| 14 | 1 | 4 | 0.0000 | 0.0000 | Missing | Missing | 123 |
| 15 | 1 | 4 | 1.0000 | 1.0000 | Equal | ชาย | 123 |
| 16 | 1 | 4 | 2.0000 | 2.0000 | Equal | หญิง | 135 |
| 17 | 1 | 5 | 0.0000 | 0.0000 | Missing | Missing | 127 |
| 18 | 1 | 5 | -10000000.0000 | 12.0000 | Length | x<=12 | 140 |
| 19 | 1 | 5 | 12.0000 | 10000000.0000 | Length | x>12 | 127 |
| 20 | 1 | 6 | 0.0000 | 630.0000 | Length | BAND1:x<=630 | 1 |
| 21 | 1 | 6 | 630.0000 | 650.0000 | Length | BAND2:630<x<=650 | 2 |
| 22 | 1 | 6 | 650.0000 | 660.0000 | Length | BAND3:650<x<=660 | 3 |
| 23 | 1 | 6 | 660.0000 | 670.0000 | Length | BAND4:660<x<=670 | 4 |
| 24 | 1 | 6 | 670.0000 | 9999.0000 | Length | BAND5:x>670 | 5 |

_(ตัด · ทั้งหมด 24 แถว × 9 คอลัมน์)_

### `dbo.SETUP_PARTNER` · 6 แถว

| PARTNER_ID | PARTNER_CODE | PARTNER_TYPE | PARTNER_NAME | FAX | FACEBOOK | WEBSITE | REGIST_NO |
|---|---|---|---|---|---|---|---|
| 1024 | D20201025 | 1.0 | บริษัท คอมเซเว่น จำกัด (มหาชน) | 020177770 | comseven | www.comseven.com | 0107557000462 |
| 1026 | D20201027 | 1.0 | บริษัท ไพร์ม โซลูชั่น แอนด์ เซอร์วิส จำกัด | 029997777 | prime | www.prime.com | 0125548005447 |
| 1027 |  |  |  |  |  |  |  |
| 1028 |  |  |  |  |  |  |  |
| 1029 |  | 1.0 | บริษัท ยูฟิคอน จำกัด |  |  |  | 0105530027279 |
| 1030 |  | 1.0 | บริษัท เอส พี วี ไอ จำกัด (มหาชน) |  |  |  | 0107556000264 |

_(ตัด · ทั้งหมด 6 แถว × 43 คอลัมน์)_

### `dbo.SETUP_PRODUCT_CONDITION` · 3 แถว

| HP_PRODUCT_ID | PROD_CODE | PRODUCT_TYPE | PROJECT_NAME | OCCUPATION_ID | UNIVERSITY_ID | CAMPUS_ID | FACULTY_ID |
|---|---|---|---|---|---|---|---|
| 10028 | 01010110029 | 2 | เงื่อนไขที่ 1 วันที่16/6/63 | 2 |  |  |  |
| 10029 | 0108195210030 | 2 | เงื่อนไข Banana Samsung A51 15/10/63 | 2 |  |  |  |
| 10030 | 0108195310031 | 2 | เงื่อนไข Banana Samsung A71 15/10/63 | 2 |  |  |  |

_(ตัด · ทั้งหมด 3 แถว × 19 คอลัมน์)_

### `dbo.SETUP_PRODUCT_CONDITION_DETAIL` · 44 แถว

| PROD_DETAIL_ID | HP_PRODUCT_ID | DOWN_ID | INTALLMENT_ID | INTEREST | COMMISSION | EXTRA_1 | EXTRA_2 |
|---|---|---|---|---|---|---|---|
| 180 | 10028 | 2 | 3 | 0.0275 |  |  |  |
| 181 | 10028 | 2 | 6 | 0.0275 |  |  |  |
| 182 | 10028 | 2 | 9 | 0.0275 |  |  |  |
| 183 | 10028 | 2 | 12 | 0.0275 |  |  |  |
| 184 | 10028 | 2 | 18 | 0.0275 |  |  |  |
| 185 | 10028 | 3 | 3 | 0.0275 |  |  |  |
| 186 | 10028 | 3 | 6 | 0.0275 |  |  |  |
| 187 | 10028 | 3 | 9 | 0.0275 |  |  |  |
| 188 | 10028 | 3 | 12 | 0.0275 |  |  |  |
| 189 | 10028 | 3 | 18 | 0.0275 |  |  |  |
| 190 | 10028 | 4 | 3 | 0.0275 |  |  |  |
| 191 | 10028 | 4 | 6 | 0.0275 |  |  |  |
| 192 | 10028 | 4 | 9 | 0.0275 |  |  |  |
| 193 | 10028 | 4 | 12 | 0.0275 |  |  |  |
| 194 | 10028 | 4 | 18 | 0.0275 |  |  |  |
| 195 | 10028 | 5 | 3 | 0.0275 |  |  |  |
| 196 | 10028 | 5 | 6 | 0.0275 |  |  |  |
| 197 | 10028 | 5 | 9 | 0.0275 |  |  |  |
| 198 | 10028 | 5 | 12 | 0.0275 |  |  |  |
| 199 | 10028 | 5 | 18 | 0.0275 |  |  |  |
| 200 | 10028 | 6 | 3 | 0.0275 |  |  |  |
| 201 | 10028 | 6 | 6 | 0.0275 |  |  |  |
| 202 | 10028 | 6 | 9 | 0.0275 |  |  |  |
| 203 | 10028 | 6 | 12 | 0.0275 |  |  |  |
| 204 | 10028 | 6 | 18 | 0.0275 |  |  |  |
| 205 | 10028 | 7 | 3 | 0.0275 |  |  |  |
| 206 | 10028 | 7 | 6 | 0.0275 |  |  |  |
| 207 | 10028 | 7 | 9 | 0.0275 |  |  |  |
| 208 | 10028 | 7 | 12 | 0.0275 |  |  |  |
| 209 | 10028 | 7 | 18 | 0.0275 |  |  |  |
| 210 | 10029 | 2 | 15 | 0.0 |  |  |  |
| 211 | 10029 | 3 | 15 | 0.0 |  |  |  |
| 212 | 10029 | 4 | 15 | 0.0 |  |  |  |
| 213 | 10029 | 5 | 15 | 0.0 |  |  |  |
| 214 | 10029 | 6 | 15 | 0.0 |  |  |  |
| 215 | 10029 | 7 | 15 | 0.0 |  |  |  |
| 216 | 10029 | 8 | 15 | 0.0 |  |  |  |
| 217 | 10030 | 2 | 15 | 0.0 |  |  |  |
| 218 | 10030 | 3 | 15 | 0.0 |  |  |  |
| 219 | 10030 | 4 | 15 | 0.0 |  |  |  |

_(ตัด · ทั้งหมด 44 แถว × 9 คอลัมน์)_

### `dbo.SETUP_SCORING` · 2 แถว

| SETUP_SCORING_ID | SCORING_CODE | SCORING_NAME | EFFECTIVE_DATE | END_DATE | NOTICE_MONTH | REMARK | STATUS_ID |
|---|---|---|---|---|---|---|---|
| 105 | 2020106 | SCORING2020106 | 2020-05-11 | 2021-05-11 | 90 | ไม่มี | 6 |
| 106 | 2020107 | SCORING2020107 | 2020-05-31 | 2021-05-31 | 90 |  | 6 |

_(ตัด · ทั้งหมด 2 แถว × 9 คอลัมน์)_

### `dbo.SETUP_SCORING_LIST` · 10 แถว

| LIST_SCR_ID | SETUP_SCORING_ID | LIST_SUBJECT | LIST_SUBJECT_NAME | LIST_SCORE |
|---|---|---|---|---|
| 15 | 105 |  | อาชีพ | 10.0 |
| 17 | 105 |  | มหาวิทยาลัย | 20.0 |
| 19 | 105 |  | คณะ | 10.0 |
| 21 | 105 |  | ปีการศึกษา | 20.0 |
| 23 | 105 |  | เงินดาวน์ (%) | 10.0 |
| 25 | 105 |  | ระยะเวลาผ่อน | 10.0 |
| 29 | 105 |  | การกู้ (กยศ) | 10.0 |
| 33 | 105 |  | บุคคลอ้างอิง | 10.0 |
| 34 | 106 |  | อาชีพ | 50.0 |
| 35 | 106 |  | มหาวิทยาลัย | 50.0 |

### `dbo.SETUP_SCORING_SUBLIST` · 38 แถว

| SUBLIST_SCR_ID | LIST_SCR_ID | SETUP_SCORING_ID | SUBLIST_SUBJECT | SUBLIST_SUBJECT_NAME | SUBLIST_SCORE |
|---|---|---|---|---|---|
| 15 | 23 |  |  | มากกว่า 10 % | 10.0 |
| 16 | 23 |  |  | 10 % | 5.0 |
| 17 | 23 |  |  | 5 % | 3.0 |
| 18 | 15 |  |  | นักศึกษา | 10.0 |
| 19 | 15 |  |  | ข้าราชการ | 8.0 |
| 20 | 15 |  |  | พนักงานบริษัท | 8.0 |
| 21 | 15 |  |  | อาชีพอิสระ | 5.0 |
| 22 | 21 |  |  | ปี 1 | 20.0 |
| 23 | 21 |  |  | ปี 2 | 15.0 |
| 24 | 21 |  |  | ปี 3 | 10.0 |
| 25 | 21 |  |  | ตั้งแต่ปี 4 ขึ้นไป | 5.0 |
| 26 | 29 |  |  | ไม่กู้ (กยศ) | 10.0 |
| 27 | 29 |  |  | กู้ (กยศ) | 0.0 |
| 31 | 25 |  |  | 12 งวด | 10.0 |
| 32 | 25 |  |  | 18 งวด | 8.0 |
| 33 | 25 |  |  | 24 งวด | 5.0 |
| 34 | 25 |  |  | 36 งวด | 3.0 |
| 35 | 19 |  |  | คณะแพทยศาสตร์ | 10.0 |
| 36 | 19 |  |  | คณะวิศวกรรมศาสตร์ | 5.0 |
| 38 | 19 |  |  | คณะบัญชี | 5.0 |
| 39 | 19 |  |  | คณะวิทยาศาสตร์ | 5.0 |
| 41 | 19 |  |  | คณะครุศาสตร์ | 5.0 |
| 42 | 19 |  |  | คณะศิลปกรรมศาสตร์ | 5.0 |
| 44 | 19 |  |  | คณะอักษรศาสตร์ | 5.0 |
| 45 | 19 |  |  | คณะเทคโนโลยีสารสนเทศ | 10.0 |
| 46 | 19 |  |  | คณะบริหารธุรกิจ | 10.0 |
| 47 | 19 |  |  | คณะธุรกิจการบิน | 10.0 |
| 48 | 17 |  |  | มหาวิทยาจุฬาลงกรณ์มหาวิทยาลัย | 20.0 |
| 49 | 17 |  |  | มหาวิทยาลัยรังสิต | 10.0 |
| 50 | 17 |  |  | มหาวิทยาลัยหอการค้าไทย | 10.0 |
| 51 | 17 |  |  | มหาวิทยาลัยศรีปทุม | 10.0 |
| 52 | 17 |  |  | มหาวิทยาลัยเทคโนโลยีพระจอมเกล้าธนบุรี | 20.0 |
| 53 | 17 |  |  | มหาวิทยาลัยเชียงใหม่ | 10.0 |
| 54 | 17 |  |  | มหาวิทยาลัยขอนแก่น | 20.0 |
| 55 | 17 |  |  | สถาบันเทคโนโลยีพระจอมเกล้าเจ้าคุณทหารลาดกระบัง | 20.0 |
| 56 | 17 |  |  | มหาวิทยาลัยสวนดุสิต | 20.0 |
| 59 | 33 |  |  | มีบุคคลอ้างอิง | 10.0 |
| 60 | 33 |  |  | ไม่มีบุคคลอ้างอิง | 0.0 |

### `dbo.SETUP_UW_APR` · 1 แถว

| UW_APR_ID | APR_CRITERIA_ID | UW_APR_NAME | EFFECTIVE_DATE | EXPIRE_DATE | PRODUCT_ID | HUB_ID | REMARK |
|---|---|---|---|---|---|---|---|
| 16 |  | Authorized 01 | 2020-01-01 | 2020-12-31 | 1 | 1 | ใช้กับทุกผลิตภัณฑ์ |

### `dbo.SETUP_UW_APR_CRITERIA` · 24 แถว

| APR_CRITERIA_ID | UW_APR_ID | SCORING | CDLIST_RESULT | NCB_RESULT | CHECKER_RESULT | APR_RESULT | AUTHORIZED |
|---|---|---|---|---|---|---|---|
| 21 | 16 | G01 | Not Found | 1 | PASS | 4 | Auto Approve |
| 22 | 16 | G02 | Not Found | 1 | PASS | 4 | Auto Approve |
| 23 | 16 | G03 | Not Found | 1 | PASS | 4 | Auto Approve |
| 24 | 16 | G04 | Not Found | 1 | PASS | 4 | Auto Approve |
| 25 | 16 | G05 | Not Found | 1 | PASS | 4 | Authorized Group 1 |
| 26 | 16 | G06 | Not Found | 1 | PASS | 4 | Authorized Group 1 |
| 27 | 16 | G07 | Not Found | 1 | PASS | 4 | Authorized Group 1 |
| 28 | 16 | G08 | Not Found | 1 | PASS | 4 | Authorized Group 2 |
| 29 | 16 | G09 | Not Found | 1 | PASS | 4 | Authorized Group 2 |
| 30 | 16 | G02 | Found | 2 | PASS | 4 | Authorized Group 1 |
| 31 | 16 | G05 | Found | 2 | PASS | 4 | Authorized Group 1 |
| 32 | 16 | G04 | Found | 2 | PASS | 4 | Authorized Group 2 |
| 33 | 16 | G01 | Found | 2 | PASS | 4 | Authorized Group 1 |
| 34 | 16 | G02 | Found | 2 | PASS | 4 | Authorized Group 1 |
| 35 | 16 | G03 | Found | 2 | PASS | 4 | Authorized Group 1 |
| 36 | 16 | G04 | Found | 2 | PASS | 4 | Authorized Group 1 |
| 37 | 16 | G05 | Found | 2 | PASS | 4 | Authorized Group 1 |
| 38 | 16 | G06 | Found | 2 | PASS | 4 | Authorized Group 2 |
| 39 | 16 | G07 | Found | 2 | PASS | 4 | Authorized Group 2 |
| 40 | 16 | G08 | Found | 2 | PASS | 4 | Authorized Group 2 |
| 41 | 16 | G09 | Found | 2 | PASS | 4 | Authorized Group 2 |
| 42 | 16 | G08 | Not Found | 2 | PASS | 4 | Authorized Group 2 |
| 43 | 16 | G07 | Not Found | 2 | PASS | 4 | Authorized Group 1 |
| 44 | 16 | G04 | Not Found | 2 | PASS | 4 | Authorized Group 1 |

### `dbo.TTA_PROVINCE` · 77 แถว

| SEQ_ID | COUNTRY_CODE | NAME_EN | NAME_WEB | STATUS |
|---|---|---|---|---|
| 1 | NA-195 | กรุงเทพมหานคร | กรุงเทพมหานคร | A |
| 2 | NA-195 | สมุทรปราการ | สมุทรปราการ | A |
| 3 | NA-195 | นนทบุรี | นนทบุรี | A |
| 4 | NA-195 | ปทุมธานี | ปทุมธานี | A |
| 5 | NA-195 | พระนครศรีอยุธยา | พระนครศรีอยุธยา | A |
| 6 | NA-195 | อ่างทอง | อ่างทอง | A |
| 7 | NA-195 | ลพบุรี | ลพบุรี | A |
| 8 | NA-195 | สิงห์บุรี | สิงห์บุรี | A |
| 9 | NA-195 | ชัยนาท | ชัยนาท | A |
| 10 | NA-195 | สระบุรี | สระบุรี | A |
| 11 | NA-195 | ชลบุรี | ชลบุรี | A |
| 12 | NA-195 | ระยอง | ระยอง | A |
| 13 | NA-195 | จันทบุรี | จันทบุรี | A |
| 14 | NA-195 | ตราด | ตราด | A |
| 15 | NA-195 | ฉะเชิงเทรา | ฉะเชิงเทรา | A |
| 16 | NA-195 | ปราจีนบุรี | ปราจีนบุรี | A |
| 17 | NA-195 | นครนายก | นครนายก | A |
| 18 | NA-195 | สระแก้ว | สระแก้ว | A |
| 19 | NA-195 | นครราชสีมา | นครราชสีมา | A |
| 20 | NA-195 | บุรีรัมย์ | บุรีรัมย์ | A |
| 21 | NA-195 | สุรินทร์ | สุรินทร์ | A |
| 22 | NA-195 | ศรีสะเกษ | ศรีสะเกษ | A |
| 23 | NA-195 | อุบลราชธานี | อุบลราชธานี | A |
| 24 | NA-195 | ยโสธร | ยโสธร | A |
| 25 | NA-195 | ชัยภูมิ | ชัยภูมิ | A |
| 26 | NA-195 | อำนาจเจริญ | อำนาจเจริญ | A |
| 27 | NA-195 | บึงกาฬ | บึงกาฬ | A |
| 28 | NA-195 | หนองบัวลำภู | หนองบัวลำภู | A |
| 29 | NA-195 | ขอนแก่น | ขอนแก่น | A |
| 30 | NA-195 | อุดรธานี | อุดรธานี | A |
| 31 | NA-195 | เลย | เลย | A |
| 32 | NA-195 | หนองคาย | หนองคาย | A |
| 33 | NA-195 | มหาสารคาม | มหาสารคาม | A |
| 34 | NA-195 | ร้อยเอ็ด | ร้อยเอ็ด | A |
| 35 | NA-195 | กาฬสินธุ์ | กาฬสินธุ์ | A |
| 36 | NA-195 | สกลนคร | สกลนคร | A |
| 37 | NA-195 | นครพนม | นครพนม | A |
| 38 | NA-195 | มุกดาหาร | มุกดาหาร | A |
| 39 | NA-195 | เชียงใหม่ | เชียงใหม่ | A |
| 40 | NA-195 | ลำพูน | ลำพูน | A |

_(ตัด · ทั้งหมด 77 แถว × 5 คอลัมน์)_

### `dbo.TTP_COMPANY_DATA` · 1 แถว

| COMP_CODE | COMP_STS | COMP_NAME_EN | COMP_ABBV | COMP_PREFIX | COMP_CLOSE_FLG | COMP_DATE1 | COMP_DATE2 |
|---|---|---|---|---|---|---|---|
| 121 | A |  | 20200122 |  |  | 2020-09-05 14:27:32.867 |  |

_(ตัด · ทั้งหมด 1 แถว × 19 คอลัมน์)_

### `dbo.TTP_PARAMETER_GROUP` · 16 แถว

| SEQ_ID | GROUP_CODE | GROUP_NAME | GROUP_TYPE | STATUS |
|---|---|---|---|---|
| 1 | PAYMENT_TYPE | Payment Type | P | A |
| 2 | INSTALL_MODE | Installment Mode | P | A |
| 3 | POLICY_TYPE | Policy Type | P | A |
| 4 | PRODUCT_TYPE | Product Type | P | A |
| 5 | CHANNEL | Channel | P | A |
| 6 | CAR_LICENSE_TYPE | Car License Type | X | A |
| 7 | PAYMENT_NOTIFY | Payment Notify | X | A |
| 8 | BANK | Bank | P | A |
| 9 | SMS_TEMPLATE | SMS Template | X | A |
| 10 | TA_RELATE | TA Beneficiary Relationship | P | A |
| 11 | TA_PACKAGE_NAME | TA Package Name | P | A |
| 12 | EDC_ERROR | EDC_ERROR | X | A |
| 13 | PAYMENT_STATUS | PAYMENT_STATUS | X | A |
| 14 | PAYMENT_BY | PAYMENT_BY | X | A |
| 15 | DUTY_TYPE | Duty Type | P | A |
| 16 | STATUS | Status | P | A |

[[DB Catalog]] · [[K2 - Schema Reference]]
