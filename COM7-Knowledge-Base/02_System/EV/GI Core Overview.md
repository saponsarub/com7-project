# GI Core Overview

**ระบบขายรถ EV ของกลุ่ม GI (บริษัท โกลด์ อินทิเกรท)** — ลูกค้า · lead · ทดลองขับ · จอง · สัญญา · สต็อกรถ · แท็กซี่ EV7 (Grab / LINE MAN)
ฐาน MySQL ชื่อ **`aion`** = "GI Core" ใน [[EV Business]] · [[System Inventory]] (โครงสร้างตรงกับ `schema.prisma`) · สำรวจและตรวจข้อมูล **2026-11-18** ด้วยสิทธิ์อ่าน
ธุรกิจ → [[EV Business]] · ระบบรอบข้าง → [[EV System Landscape]] · รายการตารางทั้งหมด → [[GI Core - Table Inventory]]

| | |
|---|---|
| Server | MySQL **8.0.45** · DigitalOcean Managed DB `db-com7operation-…ondigitalocean.com:25060` · บังคับ SSL |
| ฐาน | **`aion`** (ฐานเดียวที่เห็น) · **222 ตาราง** · 1,901 คอลัมน์ · 304 FK · ~240 MB · **1,190,183 แถว** (นับจริง) · ว่าง 68 ตาราง |
| สิทธิ์ | account `data_analyst` = `SELECT ON aion.*` เท่านั้น |
| ความสด | ระบบ production — แถวล่าสุดห่างเวลาจริงไม่กี่นาที · **เวลาเก็บเป็น UTC** (+7 = เวลาไทย) |
| ประวัติ | ลูกค้าตั้งแต่ **2024-03** · booking 2024-05 · taxi 2025-03 |
| Schema | Prisma ORM · **367 migrations** (2024-06 → 2026-11-16) แก้ schema เกือบทุกสัปดาห์ · `D:\GI_EV\EV_GI_database\schema.prisma` (ส.ค. 2026) **เก่ากว่าฐานจริง** — ฐานมีตารางที่ไฟล์ไม่มี 57 ตาราง (166 models · ตรงกับฐาน 165) |
| ต่อจากโค้ด | `scripts/db.py` profile **`evgi`** · env **`EVGI_USER` / `EVGI_PWD`** · สคริปต์สำรวจ `scripts/evgi/` (session read-only · จำกัด 30 วินาที/query) |

---

## องค์กรในระบบ

- **บริษัท** (`company`) 12 แห่ง: `GI` สำนักงานใหญ่ + `GI01`–`GI12` (บางแค · มีนบุรี · รามอินทรา · สีลม · อุบลฯ · มหาชัย · ศาลายา · วิภาวดี · พิบูลสงคราม · อยุธยา · เชียงใหม่) — แต่ละบริษัทมีบัญชีรับเงิน TTB ของตัวเอง
- **สถานที่** (`locations`) 230 จุด — `Event` 161 · `HQ` 32 · `Shop` 29 (DN / DS) · `Normal` 7 · `Storage` 1 · ผูกบริษัทแล้วแค่ 20 จุด
- **ผู้ใช้** (`user`) 1,204 — `OrgCode`: Aion 1,175 · Com7 22 · DPI1 7 · CFW 0 · บทบาทหลัก Sales 674 · HQ 104 · AdminAion 107 · Manager 79

---

## เส้นทางลูกค้า (customer journey)

```
customers ─┬─ interesting ── lead ── follow_lead        สนใจรุ่นไหน · สาขาไหน · sales ติดตามกี่รอบ
           ├─ testdrive (+ before / after + รูป)         ทดลองขับ
           ├─ booking ─┬─ booking_contract               จอง → สัญญา (เงินสด / ไฟแนนซ์)
           │           ├─ booking_slip · booking_gift    สลิปมัดจำ · ของแถม
           │           └─ booking_match_car · summary_*  จับคู่รถ (VIN) · สรุปยอด · อนุมัติ
           └─ taxi ── taxi_follow* · taxi_document ·     สมัครแท็กซี่ EV7 → อนุมัติ → สัญญา → ส่งมอบ
                      taxi_guarantor · taxi_signature     (ส่งต่อไปฐาน EV7 Taxi หลังส่งมอบ)
```

| ขั้น | ตาราง | แถว | ลูกค้าที่มี |
|---|---|--:|--:|
| ลูกค้า | `customers` | 88,078 | — |
| สนใจรถ | `interesting` | 80,500 | 74,413 |
| lead · ติดตาม | `lead` · `follow_lead` | 75,967 · 239,207 | — |
| ทดลองขับ | `testdrive` | 22,536 | 20,964 |
| จอง | `booking` | 13,630 | 12,430 |
| สมัครแท็กซี่ | `taxi` | 20,258 | 5,680 (ที่ผูกกับ `customers`) |

**ช่องทางที่ลูกค้ามา** (`customers.channel`): Event 43% · Facebook 19% · Walk-in 18% · Taxi 7% · อื่นๆ / Call in / Line / Aion Thai / Booth / Tiktok

---

## ตารางแกน

| ตาราง | PK | เก็บอะไร | FK สำคัญ |
|---|---|---|---|
| `customers` | `id_customer` | ชื่อ (`prefix` · **`fisrt_name`** สะกดผิด · `last_name`) · `tel` · `email` · `IdentityCard` · `passport` · `company_name` · `birthday` · `line_id` · `address` · `channel` | `id_district_2` → `districts` |
| `interesting` | `id_in` | ความสนใจ: รุ่น/สี · สาขา · ช่องทาง · คาดว่าจะซื้อเมื่อไร · sales ที่ดูแล | `id_customer_2` · `id_color_2` |
| `lead` · `follow_lead` | `id_lead` · `id_folow` | สถานะ lead · การติดตามแต่ละรอบ (`round` · `follow_sla`) | `id_in_2` · `id_lead_2` |
| `testdrive` | `id_test` | วันทดลองขับ · รุ่น · สาขา · `is_cancel` (ข้อความเหตุผล) | `id_customer_2` · `id_serie_2` · `id_user_2` |
| `booking` | `id_booking` | การจอง: รุ่น/สี · มัดจำ (`deposit`) · ช่องทางจ่าย · `status_match` · `order_type` (normal / fleet) · `is_cancel` (ข้อความเหตุผล) | `id_customer_2` · `id_car_color` · `id_location_2` · `id_user_2` |
| `booking_contract` | `id_contract` | สัญญา: `mode` cash / leasing · ราคารถ · ดาวน์ · งวด · ดอกเบี้ย · บริษัทไฟแนนซ์ · ประกัน | `id_booking_2` |
| `taxi` | `id_taxi` | ใบสมัครแท็กซี่ 84 คอลัมน์: สถานะ · ใบขับขี่ · แท็กซี่เดิม · VIN · ค่าธรรมเนียม · ประกัน · **ชื่อ/เบอร์ลูกค้าในตัวเอง** (`customer_name` · `new_tel`) | `id_cus_2` (มีแค่ 28%) · `id_promotion_2` · `id_series_real` |
| `cars_series` · `cars_colors` | `id_serie` · `id_color` | รุ่น 20 รุ่น (ราคา · ยังขายอยู่ไหม) · สี + `product_code` + `bcls_item_no` | `id_model_2` · `id_serie_2` |
| `locations` · `company` · `user` | — | สาขา / อีเวนต์ · บริษัท GI · พนักงาน | — |

**รุ่นที่จองมากสุด** (`booking` → `cars_colors` → `cars_series`): 602 Luxury 3,793 · 420 Standard 3,499 · 500 Premium 2,722 · HT 620 Premium 1,785 · 490 Premium 842

**สถานะ (enum)**
- `booking.status_match`: `a_wait_match` → `b_wait_approve` → `c_wait_create_c` → `d_create_c` → `f_wait_check_c` → `g_wait_approve_c` → `h_approve_c` → `h2_wait_gi` / `h3_gi_reject` / `h4_gi_pass` → `h5_sa_pass` → `h6_wait_delivery` · ตก: `e_reject` · `i_reject_c` · `j_cancel_c` · `gg_gm_cancel` · **95% ยังเป็น NULL** (ใช้กับ booking ใหม่เท่านั้น)
- `taxi.status`: `Wait` 15,176 · `delivery` 2,759 · `Approve` 1,090 · `Rework` 377 · `Reject` 282 · `pre_approve` 252 · `Not_interest` 183 · `wait_match_car` 102 · `wait_contract` 30 · `check_slip_delivery` 6 (+ `document_policy` · `create_contract` · `not_confirm_date` · `wait_change_car` ที่ยังไม่มีแถว)

---

## ตัวเลขธุรกิจ

| | 2024 | 2025 | 2026 (ถึง 18 พ.ย.) |
|---|--:|--:|--:|
| booking | 1,885 | 6,882 | 4,863 (fleet 92) |
| สมัครแท็กซี่ | — | 4,326 | 15,932 |
| แท็กซี่ส่งมอบ | — | 1,257 | 1,502 |

- **สัญญา** (`booking_contract` 5,658): leasing 3,604 (ราคาเฉลี่ย 898,858 · ดาวน์เฉลี่ย 207,197 · 60 งวด · ไฟแนนซ์ 17 บริษัท) · cash 2,054 (ราคาเฉลี่ย 819,238)
- **มัดจำ**: รวม 22.9 ล้านบาท · 9,764 booking มัดจำ 0
- **แท็กซี่ขาเข้า** (`taxi.channel`): Facebook EV7 12,619 · เบอร์ท้ายรถ EV7 1,773 · Line OA 1,174 · Facebook Sales 830 · เพื่อนแนะนำ 521

---

## คุณภาพข้อมูลลูกค้า (ตรวจ 2026-11-18 · `scripts/evgi/verify_gicore.py`)

`customers` 88,078 แถว

| ช่อง | ใช้ได้ | หมายเหตุ |
|---|--:|---|
| มือถือ (06/08/09 + 8 หลัก) | 86,530 (98%) | คีย์หลักของระบบนี้ · ซ้ำ 2,126 ค่า (4,500 แถว · สูงสุด 9 แถว/เบอร์) · เบอร์ที่ ≥ 5 ชื่อใช้ร่วม 8 เบอร์ |
| เลขบัตร (13 หลัก ผ่าน checksum) | 23,497 (27%) | มีค่าในช่อง 25,349 · 13 หลัก 24,826 · **ผ่าน checksum 23,497** · ไม่ซ้ำ 21,594 คน · ค่าซ้ำ 1,530 (สูงสุด 32 แถว/เลข) |
| อีเมล | ❌ ใช้จับคู่ไม่ได้ | ช่องบังคับกรอก → พนักงานใส่อีเมลบริษัทแทน: ค่าเดียวใช้ 2,660 แถว (`@goldintegrate.com`) · 3,965 ค่าซ้ำรวม 43,206 แถว |
| ชื่อ / นามสกุล | 100% / 86% | |
| ที่อยู่ · ตำบล | 31% · 34% | `id_district_2` ชี้ `districts` ถูกต้องทุกแถว |
| วันเกิด · LINE | 7% · 7% | ไม่พบวันเกิดผิดปกติ |
| นิติบุคคล (`company_name`) | 444 | |

**ความครบของความสัมพันธ์ (orphan)** — สะอาด: `interesting` · `testdrive` · `booking` · `booking_contract` → แม่ครบ 100% · `lead` / `follow_lead` หลุด 2 แถว
- ⚠️ **`taxi.id_cus_2` ว่าง 14,513 แถว (72%)** — ใบสมัครแท็กซี่ช่วงต้น (lead) เก็บชื่อ/เบอร์ในตาราง `taxi` เอง (`customer_name` 18,677 · `new_tel` 18,969) ไม่สร้าง `customers` · ผูก `customers` เมื่อเดินหน้า (ส่งมอบแล้ว 2,754 / 2,759 ผูกครบ)
- `taxi_guarantor` (ผู้ค้ำ) 231 แถว — เลขบัตร/มือถือถูกต้อง 100%

**ตรวจข้ามฐานกับ [[EV7 Taxi DB Overview|ฐาน EV7 Taxi]]** (hash ในหน่วยความจำ · `scripts/evgi/crosscheck_gi_ev7.py`)
- ลูกค้า EV7 **2,839 / 2,840 (100%)** มีใน GI Core · แท็กซี่ที่ GI บันทึกว่าส่งมอบ **2,752 / 2,754** มีในฐาน EV7
- ⇒ **GI Core = ต้นน้ำ** (lead → ส่งมอบ) · ฐาน EV7 รับต่อหลังส่งมอบ (สัญญา · ค่างวด · GPS) — ข้อมูล 2 ฐานสอดคล้องกัน

---

## สิ่งที่ยังไม่ได้ใช้ / เพิ่งเริ่ม

| ส่วน | สถานะในฐาน |
|---|---|
| ตรวจรถ · PDI · ส่งมอบ (`task_*` · `check_*` · `car_delivery` · `answer_*` · 29 ตาราง) | รวม 25 แถว — โมดูลยังไม่ถูกใช้ |
| เลขเอกสาร MIS ใน `booking` (`ft_no` · `so_no` · `si_no`) · `booking_mis_document` | ว่างทั้งหมด |
| `booking_delivery` | 11 แถว (2024) — การส่งมอบปัจจุบันดูจาก `booking.status_match` |
| `stock_serial` (VIN) | 36 แถว (มี.ค. 2024) — สต็อกปัจจุบันอยู่ที่ `cars_colors_stock` · `gr_car_*` |
| สั่งรถเข้า (`gr_car_*` · 15 ตาราง 🆕) | 75 ใบสั่ง (general 54 · fleet 20 · ev7 1) |
| `mis_api_log` | log เรียก API ไป MIS ราย company (endpoint · request/response · status) 18.6k แถว — น่าจะเป็นตัวเชื่อม D365 / RPA ที่บันทึกประชุมพูดถึง `[อนุมาน]` |

---

## ข้อควรระวังเวลา query

- ชื่อตาราง **`lead`** และคำว่า `groups` เป็นคำสงวน MySQL 8 → ต้องครอบ backtick
- `customers.fisrt_name` สะกดผิดใน production
- `is_cancel` (booking / testdrive) เป็น **ข้อความเหตุผล** ไม่ใช่ flag — NULL = ไม่ยกเลิก
- ⚠️ **ห้าม select** `user.password` · `user.totp_secret` · ช่อง path รูปบัตร (`booking.IdentityCard_Image`) — ไม่จำเป็นต่องานข้อมูล
- ข้อมูลส่วนบุคคล (ชื่อ · เบอร์ · เลขบัตร · ที่อยู่) → ใช้ตาม [[Consent & PDPA]] · คีย์ต้อง hash (HMAC) ก่อนเก็บ

---

## ใช้กับ SSOT Customer Master

- เป็นแหล่ง **ลูกค้า EV (Aion + แท็กซี่ EV7)** ที่ SSOT รอมาตลอด ("GI Core no access" → **ได้สิทธิ์ 2026-11-18**)
- คีย์จับคู่: **มือถือ** (98%) → ชื่อ + มือถือ · **เลขบัตร** 27% (ผ่าน checksum) · อีเมล**ห้ามใช้**
- ลูกค้าแท็กซี่ต้องดึงจาก 2 ที่: `customers` (ที่ผูกแล้ว) + `taxi.customer_name` / `new_tel` (lead ที่ยังไม่ผูก) · ผู้ค้ำจาก `taxi_guarantor`
- ข้อมูลเล็ก (~240 MB) → snapshot ทั้งตารางทุกคืนได้ หรือ incr ด้วย `updatedAt`
- **migrate แล้ว 20 พ.ย. 2026** → `raw_gicore` บน 250 (11 ตาราง · 137,590 แถว · CDC ด้วย `updatedAt`) · โค้ด `D:\SSOT_TEST\02_code\bronze\gicore`
- **silver** (26 พ.ย. 2026): `silver.gicore_customers` · `silver.gicore_taxi` โค้ดพร้อม · dry-run ผ่าน · ยังไม่สร้างตาราง → เข้า gold รวมกับ CRM → [[SSOT Customer Pipeline]]
- **วันเกิด (`customers.birthday`) เก็บเป็น UTC**: ทุกแถวเป็นเวลา 17:00 ของวันก่อน (5,944 แถว) → ต้องบวก 7 ชม. ก่อนใช้เป็นวันที่

### แยก ซื้อรถทั่วไป (GI · Aion) กับ สมัครแท็กซี่ (EVSEVEN / EV7) — วัด 20 พ.ย. 2026

| | ซื้อรถทั่วไป | สมัครแท็กซี่ |
|---|---|---|
| ตาราง | `booking` (+ `booking_contract`) | `taxi` |
| จำนวน | 13,673 · `order_type` normal 13,580 · fleet 93 | 20,479 · delivery 2,778 · Wait 15,376 · Approve 1,094 · Reject 282 |

`customers` 88,620: จองซื้อรถอย่างเดียว 12,446 · สมัครแท็กซี่อย่างเดียว 5,680 · ทั้งสอง 23 · ไม่มีทั้งสอง (lead · ทดลองขับ · อีเวนต์) 70,471 · `channel = 'Taxi'` 5,808
`taxi.id_cus_2` มีค่าแค่ 5,767 / 20,479 → ลูกค้าแท็กซี่ส่วนใหญ่ต้องเอาจาก `taxi.customer_name` / `new_tel`
ข้อเสนอชั้น CLEAN: `segment` = `GI_CAR` · `EV7_TAXI` · `BOTH` · `LEAD`

### ❓ คำถามค้าง — ถามทีม GI / EV7
1. **`taxi.pass_buro` · `taxi.pass_statement` คืออะไร** — น่าจะเป็นรหัสผ่านเปิดไฟล์เครดิตบูโร / statement ธนาคารของผู้สมัคร `[อนุมาน]` (ค่าตัวอย่างเป็นตัวเลข 8 หลักคล้ายวันเกิด) · **ตอนนี้ติดมาใน `raw_gicore.taxi` บน 250 แล้ว** → ถ้าใช่ ต้องล้างค่า + ตัดออกจาก migrate (แบบเดียวกับ K2 `STATEMENT_FILE_PASSWORD`) · ยังไม่ได้ลบ รอคำตอบ
2. `taxi.is_taxi` (1 = 53% · 0 = 47%) หมายถึงอะไร — ผู้สมัครเป็นคนขับแท็กซี่อยู่แล้ว? ใช้แบ่งกลุ่มได้ไหม
3. `booking.order_type = 'fleet'` (93) คือขายองค์กร/ฝูงรถ — นับเป็นลูกค้า GI หรือแยกเป็น B2B
4. ใบสมัครแท็กซี่ที่ยังไม่ผูก `customers` (72%) — ระบบจะสร้าง `customers` เมื่อไหร่ · ใช้ `new_tel` เป็นตัวตนได้ไหม
5. ลูกค้าที่มีทั้งจองรถและสมัครแท็กซี่ (23 คน) — เป็นคนเดียวกันจริงหรือพนักงานกรอกแทน

[[EV System Landscape]] · [[GI Core - Table Inventory]] · [[EV7 Taxi DB Overview]] · [[EV Business]] · [[Master Customer - Profile & Matching]] · [[System Inventory]]
