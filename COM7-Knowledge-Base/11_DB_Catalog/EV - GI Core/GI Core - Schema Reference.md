# GI Core - Schema Reference

> **สร้างอัตโนมัติ** จาก `_data/` ในโฟลเดอร์นี้ · snapshot 2026-11-18 · profile 2026-11-18
> สร้างใหม่: `python scripts/dbdoc/catalog.py --db gicore` → `profile.py --db gicore` → `render_md.py` · **วิธี query / join / ข้อควรระวัง → [[GI Core - Query Guide]]**

| | |
|---|---|
| ฐาน | GI Core (MySQL aion) |
| Engine | mysql · 8.0.45 |
| เข้าถึง | `scripts/db.py` profile `evgi` · database `aion` |
| ขนาด | 222 ตาราง · 0 view · 1,901 คอลัมน์ · 304 FK · แถวรวม ~1,132,535 |
| Profile | 23 ตารางสำคัญ (ตัวอย่างแถวล่าสุด ≤ 20,000) · lookup 17 ตาราง → [[GI Core - Lookups]] |

**อ่านตารางคอลัมน์**: `null%` = % แถวในตัวอย่างที่ว่าง (NULL / '') · `distinct` = ค่าไม่ซ้ำในตัวอย่าง · ค่า = ค่าที่พบบ่อย (รหัส/สถานะ) หรือช่วง min → max หรือรูปแบบ (mobile / id13 / email / thai / masked = % ของค่าที่ไม่ว่าง) · 🔒 = ข้อมูลส่วนบุคคล (ไม่เก็บค่า)

## ตารางสำคัญ

### `aion.customers`

แถว ~77,279 · PK `id_customer` · ตัวอย่าง 20,000 แถว (latest by id_customer)
FK: `id_district_2` → `districts.id_district`
ถูกอ้างโดย: `booking.id_customer_2` · `booking_summary_customer.id_customer_2` · `crm.id_customer_2` · `customer_identify.id_customer_1` · `interesting.id_customer_2` · `testdrive.id_customer_2`

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_customer` 🔑 | int | 0 | 20,000 | 68139 → 88138 |
| `fisrt_name` 🔒 | varchar(255) | 0 | 10,372 | thai 93% · len ~6 |
| `last_name` 🔒 | varchar(255) | 0 | 8,758 | thai 55% · len ~5 |
| `address` 🔒 | longtext | 72 | 4,911 | digits_only 12% · thai 67% · len ~46 |
| `email` 🔒 | varchar(255) | 0 | 12,211 | mobile 15% · email 100% · len ~17 |
| `tel` 🔒 | varchar(255) | 0 | 19,824 | mobile 98% · digits_only 100% · len ~10 |
| `IdentityCard` 🔒 | varchar(13) | 72 | 5,316 | id13 98% · digits_only 99% · len ~13 |
| `id_district_2` | int | 70 | 1,808 | 100102.0 → 961338.0 |
| `channel` | varchar(191) | 0 | 13 | Event (40%) / Walk in (18%) / Facebook (17%) / Taxi (11%) / อื่นๆ (5%) / Call in (4%) / Line (3%) / Tiktok (1… |
| `passport` 🔒 | varchar(255) | 100 | 21 | digits_only 23% · len ~9 |
| `company_name` 🔒 | varchar(255) | 100 | 94 | thai 95% · len ~27 |
| `createdAt` | datetime(3) | 0 | 20,000 | 2026-04-08 06:02:10 → 2026-11-18 04:22:30 |
| `updatedAt` | datetime(3) | 0 | 20,000 | 2026-04-08 06:25:56 → 2026-11-18 04:27:51 |
| `birthday` 🔒 | datetime(3) | 89 | 2,039 |  |
| `line_id` 🔒 | varchar(255) | 89 | 2,218 | mobile 89% · digits_only 89% · len ~10 |
| `prefix` 🔒 | varchar(255) | 89 | 3 | thai 100% · len ~3 |

### `aion.customer_identify`

แถว ~5,956 · PK `id_customer_identify` · ตัวอย่าง 5,845 แถว (latest by id_customer_identify)
FK: `id_customer_1` → `customers.id_customer` · `id_district_2` → `districts.id_district`

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_customer_identify` 🔑 | int | 0 | 5,845 | 14 → 27717 |
| `address` 🔒 | longtext | 0 | 5,753 | thai 100% · len ~84 |
| `id_district_2` | int | 0 | 547 | 100101 → 961338 |
| `createdAt` | datetime(3) | 0 | 5,845 | 2025-03-09 14:02:48 → 2026-11-18 03:36:23 |
| `id_customer_1` | int | 0 | 5,835 | 3435 → 88132 |

### `aion.interesting`

แถว ~77,149 · PK `id_in` · ตัวอย่าง 20,000 แถว (latest by id_in)
FK: `id_color_2` → `cars_colors.id_color` · `id_customer_2` → `customers.id_customer`

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_in` 🔑 | int | 0 | 20,000 | 60597 → 80596 |
| `id_customer_2` | int | 0 | 19,362 | 81 → 88138 |
| `id_color_2` | int | 0 | 294 | 23 → 667 |
| `createdAt` | datetime(3) | 0 | 20,000 | 2026-03-18 10:13:20 → 2026-11-18 04:22:30 |
| `updatedAt` | datetime(3) | 0 | 20,000 | 2026-03-18 10:13:20 → 2026-11-18 04:22:30 |
| `id_location_2` | int | 0 | 77 | 5.0 → 261.0 |
| `channel` | varchar(191) | 0 | 14 | Event (49%) / Walk in (19%) / Facebook (17%) / อื่นๆ (5%) / Call in (4%) / Line (3%) / Tiktok (1%) / BaNANA (… |
| `estimated_purchase` | datetime(3) | 0 | 414 | 2025-04-04 17:00:00 → 2570-08-30 17:00:00 |
| `id_user_2` | int | 0 | 215 | 37.0 → 4457.0 |
| `interest` | varchar(191) | 0 | 2 | สนใจทดลองขับ (87%) / สนใจจองรถ (13%) |
| `member_assign` | int | 100 | 11 | 358.0 (27%) / 399.0 (18%) / 37.0 (14%) / 4256.0 (12%) / 366.0 (6%) / 794.0 (5%) / 807.0 (5%) / 4239.0 (5%) |
| `assign_date` | datetime(3) | 0 | 19,989 | 2026-03-18 10:13:20 → 2026-11-18 04:22:30 |
| `id_cus_location_2` | int | 0 | 17 | 5 → 256 |

### `aion.lead`

แถว ~72,674 · PK `id_lead` · ตัวอย่าง 20,000 แถว (latest by id_lead)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_lead` 🔑 | int | 0 | 20,000 | 55976 → 75975 |
| `id_in_2` | int | 0 | 20,000 | 16729 → 80596 |
| `status` | tinyint(1) | 0 | 2 | 1 (92%) / 0 (8%) |
| `createdAt` | datetime(3) | 0 | 20,000 | 2026-03-19 05:37:45 → 2026-11-18 04:22:30 |
| `updatedAt` | datetime(3) | 0 | 19,756 | 2026-03-19 06:50:50 → 2026-11-18 04:22:30 |

### `aion.follow_lead`

แถว ~218,292 · PK `id_folow` · ตัวอย่าง 20,000 แถว (latest by id_folow)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_folow` 🔑 | int | 0 | 20,000 | 219234 → 239233 |
| `id_lead_2` | int | 0 | 8,899 | 14366 → 75975 |
| `round` | int | 0 | 5 | 1 (96%) / 2 (4%) / 3 (0%) / 5 (0%) / 4 (0%) |
| `follow_sla` | int | 0 | 6 | 2 (39%) / 3 (33%) / 7 (12%) / 14 (8%) / 30 (5%) / 0 (3%) |
| `follow_title` | varchar(191) | 0 | 5 | สนใจทดลองขับ (35%) / ลูกค้าไม่สนใจแล้ว (27%) / ลูกค้ายังไม่แน่ใจ (26%) / ติดต่อลูกค้าไม่ได้ (6%) / สนใจจองรถ … |
| `follow_detail` 🔒 | varchar(255) | 0 | 1,368 | thai 76% · len ~15 |
| `createdAt` | datetime(3) | 0 | 20,000 | 2026-08-18 01:35:29 → 2026-11-18 04:22:30 |
| `updatedAt` | datetime(3) | 0 | 20,000 | 2026-08-18 01:35:29 → 2026-11-18 04:22:30 |

### `aion.testdrive`

แถว ~21,823 · PK `id_test` · ตัวอย่าง 20,000 แถว (latest by id_test)
FK: `id_customer_2` → `customers.id_customer` · `id_location_2` → `locations.location_id` · `id_serie_2` → `cars_series.id_serie` · `id_user_2` → `user.id_user`
ถูกอ้างโดย: `testdrive_after.id_test_2` · `testdrive_before.id_test_2`

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_test` 🔑 | int | 0 | 20,000 | 2615 → 22614 |
| `id_user_2` | int | 0 | 319 | 1 → 4450 |
| `id_location_2` | int | 0 | 22 | 5 → 208 |
| `id_work_location_2` | int | 0 | 102 | 5 → 261 |
| `id_customer_2` | int | 0 | 18,733 | 29 → 88138 |
| `date` | datetime(3) | 0 | 18,582 | 2025-01-03 02:36:00 → 2568-02-20 04:40:00 |
| `is_cancel` | varchar(255) | 100 | 34 | thai 100% · len ~13 |
| `createdAt` | datetime(3) | 0 | 19,999 | 2025-01-16 08:29:49 → 2026-11-18 04:24:04 |
| `updatedAt` | datetime(3) | 0 | 19,999 | 2025-01-16 08:40:29 → 2026-11-18 04:27:52 |
| `id_serie_2` | int | 0 | 12 | 12 (38%) / 13 (19%) / 14 (13%) / 9 (12%) / 3 (10%) / 10 (4%) / 20 (2%) / 2 (1%) |

### `aion.booking`

แถว ~13,168 · PK `id_booking` · ตัวอย่าง 13,630 แถว (latest by id_booking)
FK: `id_car_color` → `cars_colors.id_color` · `id_customer_2` → `customers.id_customer` · `id_discount_2` → `discounts.id` · `id_location_2` → `locations.location_id` · `id_user_2` → `user.id_user`
ถูกอ้างโดย: `booking_bcls_log.id_booking_2` · `booking_contract.id_booking_2` · `booking_delivery.id_booking_2` · `booking_document.id_booking_2` · `booking_gift.id_booking_2` · `booking_gift_other.id_booking_2` · `booking_identity_card.id_booking_2` · `booking_match_car.id_booking_2` · `booking_mis_document.id_booking_2` · `booking_receipt_gac.id_booking_2` · `booking_summary_customer.id_booking_2` · `buyback_iphone.id_booking_2` · `check_delivery.id_booking_2` · `check_summary_approve.id_booking_2` · `check_summary_extends.id_booking_2` · `crm.id_booking_2` · `gift_summary_prime.id_booking_2` · `qr_payment_transaction.id_booking_2` · `red_label_match_car.id_booking`

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_booking` 🔑 | int | 0 | 13,630 | 423 → 14249 |
| `id_user_2` | int | 0 | 429 | 3 → 4455 |
| `id_location_2` | int | 0 | 32 | 5 → 211 |
| `id_customer_2` | int | 0 | 12,430 | 41 → 88134 |
| `id_car_color` | int | 0 | 218 | 1 → 667 |
| `is_cancel` | varchar(255) | 100 | 9 | ไม่ผ่านไฟแนนซ์ (37%) / เปลื่ยนใจ (22%) / ไม่พร้อมรับรถ (15%) / ไม่มีฤกษ์ออกรถ (7%) / อื่น ๆ ไม่เข้าเงื่อนไขทา… |
| `is_finance` | varchar(255) | 82 | 2 | ผ่าน (100%) / ไม่ผ่าน (0%) |
| `IdentityCard_Image` 🔒 | varchar(255) | 1 | 10,847 | thai 5% · len ~36 |
| `Summary_Last_Docs` | varchar(255) | 92 | 1,023 | thai 10% · len ~40 |
| `Summary_Last_Docs_2` | varchar(255) | 92 | 968 | thai 9% · len ~42 |
| `payment_gateway` | enum('cash','transfer','card'… | 1 | 4 | transfer (61%) / edc (21%) / app_gac (9%) / card (9%) |
| `createdAt` | datetime(3) | 0 | 13,630 | 2024-05-15 04:10:40 → 2026-11-18 02:55:56 |
| `updatedAt` | datetime(3) | 0 | 13,627 | 2024-05-17 07:43:07 → 2026-11-18 04:27:04 |
| `Summary_Last_Docs_At` | datetime(3) | 92 | 1,136 | 2024-05-18 07:12:54 → 2026-11-18 04:20:46 |
| `is_finance_At` | datetime(3) | 99 | 151 | 2024-05-19 23:53:22 → 2026-08-05 07:51:37 |
| `deposit` | decimal(65,2) | 0 | 28 | 0.0 → 2699700.0 |
| `id_mock` | varchar(255) | 62 | 4,927 | digits_only 49% · len ~6 |
| `contractAt` | datetime(3) | 0 | 13,502 | 1928-04-05 10:51:45 → 2026-11-17 13:53:23 |
| `fullname_sale_custom` 🔒 | varchar(255) | 96 | 226 | thai 93% · len ~14 |
| `Summary_Last_Docs_Check` | varchar(255) | 96 | 4 | ผ่าน (99%) / ไม่ผ่าน ไม่มีลายเซ็นผู้จัดการค่ะ (1%) / ไม่ผ่าน ไม่มีลายเซ็นค่ะ (0%) / ไม่ผ่าน ใบจองต้องมีลายเซ็… |
| `finance_docs` | varchar(255) | 83 | 148 | thai 94% · len ~17 |
| `finance_docs_check` | varchar(255) | 84 | 2 | ผ่าน (100%) / ไม่ผ่าน undefined (0%) |
| `id_showroom` | int | 2 | 128 | 5.0 → 261.0 |
| `Summary_Last_Docs_3` | varchar(255) | 94 | 674 | thai 6% · len ~41 |
| `Summary_Last_Docs_4` | varchar(255) | 96 | 499 | thai 6% · len ~40 |
| `id_discount_2` | int | 96 | 24 | 1.0 → 26.0 |
| `pickup_date` | datetime(3) | 96 | 197 | 2026-02-14 00:00:00 → 2569-02-03 00:00:00 |
| `style_match` | enum('Auto','Manaul') | 96 | 2 | Manaul (84%) / Auto (16%) |
| `status_match` | enum('a_wait_match','b_wait_a… | 96 | 14 | a_wait_match (24%) / c_wait_create_c (19%) / h5_sa_pass (13%) / e_reject (9%) / h_approve_c (7%) / d_create_c… |
| `receive_voucher` | varchar(255) | 100 | 0 |  |
| `ft_no` | varchar(255) | 100 | 0 |  |
| `so_no` | varchar(255) | 100 | 0 |  |
| `si_no` | varchar(255) | 100 | 0 |  |
| `order_type` | enum('normal','fleet') | 0 | 2 | normal (99%) / fleet (1%) |
| `si_at` | datetime(3) | 100 | 0 |  |

### `aion.booking_contract`

แถว ~4,759 · PK `id_contract` · ตัวอย่าง 5,667 แถว (latest by id_contract)
FK: `id_booking_2` → `booking.id_booking`
ถูกอ้างโดย: `car_delivery.id_contract_2` · `docs_summary_sales.id_contract_2`

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_contract` 🔑 | int | 0 | 5,667 | 3 → 5737 |
| `id_booking_2` | int | 0 | 5,667 | 423 → 14249 |
| `mode` | enum('cash','leasing') | 0 | 2 | leasing (64%) / cash (36%) |
| `finance_company` | varchar(255) | 36 | 17 | กรุงศรี ออโต้ (45%) / ธนาคารทิสโก้ (13%) / กสิกรลิสซิ่ง (9%) / ธนาคารกรุงศรีอยุธยา จํากัด (มหาชน) (7%) / ทีที… |
| `finance_document` | varchar(255) | 100 | 0 |  |
| `down_payment` | decimal(65,2) | 0 | 507 | 0.0 → 1409000.0 |
| `first_payment` | decimal(65,2) | 0 | 662 | 0.0 → 1449000.0 |
| `edd_car` | datetime(3) | 0 | 793 | 1924-12-01 17:00:00 → 2569-02-02 17:00:00 |
| `borrow_month` | int | 0 | 7 | 0.0 (36%) / 48.0 (35%) / 84.0 (15%) / 60.0 (8%) / 72.0 (6%) / 36.0 (0%) / 24.0 (0%) |
| `interest` | decimal(65,2) | 0 | 112 | 0.0 → 594.0 |
| `price_car` | decimal(65,2) | 0 | 42 | 0.0 → 8999000.0 |
| `discount_car` | decimal(65,2) | 0 | 58 | 0.0 → 749000.0 |
| `add_purchase` | decimal(65,2) | 0 | 20 | 0.0 → 44926.0 |
| `insurance_premium` | decimal(65,2) | 0 | 69 | 0.0 → 140000.0 |
| `red_deposit` | decimal(65,2) | 0 | 8 | 3000.0 (80%) / 0.0 (18%) / 5000.0 (1%) / 2000.0 (0%) / 10000.0 (0%) / 300.0 (0%) / 3009.0 (0%) / 30000.0 (0%) |
| `registration` | decimal(65,2) | 0 | 4 | 0.0 (100%) / 3000.0 (0%) / 1200.0 (0%) / 1600.0 (0%) |
| `dod` | decimal(65,2) | 0 | 20 | 0.0 → 1089610.0 |
| `compulsory_insurance` | decimal(65,2) | 0 | 3 | 0.0 (100%) / 645.21 (0%) / 9.0 (0%) |
| `discount_no_gift` | decimal(65,2) | 0 | 20 | 0.0 → 199900.0 |
| `other` | decimal(65,2) | 0 | 32 | 0.0 → 26007.0 |
| `insurance_company` | varchar(255) | 0 | 6 | ธนชาตประกันภัย (72%) / กรุงไทยแอกซ่า (19%) / วิริยะประกันภัย (8%) / ไทยวิวัฒน์ประกันภัย (2%) / ทิสโก้ประกันภั… |
| `createdAt` | datetime(3) | 0 | 5,667 | 2024-05-16 04:36:34 → 2026-11-18 04:10:29 |
| `updatedAt` | datetime(3) | 0 | 5,667 | 2024-05-16 04:37:59 → 2026-11-18 04:21:24 |
| `remark` 🔒 | longtext | 0 | 186 | digits_only 19% · len ~2 |
| `status` | tinyint(1) | 100 | 0 |  |
| `shop_mode` | enum('walkin','online') | 0 | 2 | walkin (85%) / online (15%) |
| `dpd` | decimal(65,2) | 0 | 76 | 0.0 → 1799980.0 |
| `trade_car_some` | tinyint(1) | 0 | 2 | 0 (95%) / 1 (5%) |

### `aion.booking_slip`

แถว ~13,541 · PK `id_slip` · ตัวอย่าง 13,824 แถว (latest by id_slip)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_slip` 🔑 | int | 0 | 13,824 | 1 → 14160 |
| `name_file` 🔒 | varchar(255) | 1 | 11,148 | thai 5% · len ~26 |
| `deposit_other` | varchar(255) | 55 | 5,663 | digits_only 34% · thai 60% · len ~13 |
| `status` | tinyint(1) | 0 | 2 | 1.0 (94%) / 0.0 (6%) |
| `is_cancel` | varchar(255) | 94 | 335 | thai 98% · len ~44 |
| `id_booking_2` | int | 0 | 13,594 | 423 → 14249 |
| `createdAt` | datetime(3) | 0 | 13,619 | 0256-04-24 02:52:56 → 2026-11-18 02:55:56 |
| `updatedAt` | datetime(3) | 0 | 13,824 | 2024-05-16 04:19:42 → 2026-11-18 02:55:56 |
| `slip_bank` | varchar(255) | 1 | 18 | ธนาคารไทยพาณิชย์ (SCB) (35%) / เครื่องรูดบัตรกสิกรไทย (KBank) (13%) / 2C2P (9%) / รูดบัตรเดบิต / เครดิต (8%) … |
| `slip_bank_cause` | longtext | 86 | 929 | thai 54% · len ~16 |
| `deposit` | decimal(65,2) | 1 | 39 | 0.0 → 2699700.0 |
| `payment_gateway` | enum('cash','transfer','card'… | 1 | 4 | transfer (61%) / edc (21%) / app_gac (9%) / card (9%) |
| `payment_id` | varchar(255) | 91 | 1,197 | len ~20 |
| `po_number` | varchar(255) | 100 | 21 | PO691002 (37%) / ็H2601076232 (12%) / POH691117-001 (7%) / POH691109-001 (7%) / POH691021-001 (7%) / - (6%) /… |

### `aion.booking_gift`

แถว ~125,485 · PK `id_b_g` · ตัวอย่าง 20,000 แถว (latest by id_b_g)
FK: `id_booking_2` → `booking.id_booking` · `id_gift_2` → `gift.id_gift`
ถูกอ้างโดย: `check_gift_delivery.id_booking_gift_2`

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_b_g` 🔑 | int | 0 | 20,000 | 111596 → 146584 |
| `id_gift_2` | int | 0 | 32 | 1 → 33 |
| `id_booking_2` | int | 0 | 2,293 | 3647 → 14249 |
| `createdAt` | datetime(3) | 0 | 11,529 | 2026-04-03 05:51:00 → 2026-11-18 04:21:24 |

### `aion.booking_match_car`

แถว ~562 · PK `id_match` · ตัวอย่าง 568 แถว (latest by id_match)
FK: `id_account_2` → `account.id_account` · `id_booking_2` → `booking.id_booking` · `id_promotion_2` → `discounts.id` · `id_booking_2` → `booking.id_booking`
ถูกอ้างโดย: `booking_match_car_history.id_match_2` · `booking_match_log.id_match_2` · `booking_summary_approve.id_match_2` · `booking_summary_car_image.id_match_2` · `booking_summary_document.id_match_2` · `booking_summary_extends.id_match_2` · `booking_summary_gift.id_match_2` · `booking_summary_payment.id_match_2` · `booking_summary_payment_deduct.id_match_2`

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_match` 🔑 | int | 0 | 568 | 1 → 575 |
| `approve_user` | varchar(255) | 67 | 8 | GI10355 (24%) / GI10643 (18%) / GI10208 (15%) / Com14497 (15%) / GI10982 (11%) / GI10381 (10%) / GI11092 (5%)… |
| `approve` | tinyint(1) | 4 | 2 | 1.0 (70%) / 0.0 (30%) |
| `id_booking_2` | int | 0 | 451 | 9291 → 14221 |
| `cause` | longtext | 72 | 100 | thai 100% · len ~55 |
| `item_master` | longtext | 100 | 0 |  |
| `createdAt` | datetime(3) | 0 | 561 | 2026-05-20 17:00:00 → 2026-11-18 04:24:56 |
| `updatedAt` | datetime(3) | 0 | 562 | 2026-05-20 17:00:00 → 2026-11-18 04:24:56 |
| `cus_mode` | enum('cash','leasing') | 45 | 2 | leasing (78%) / cash (22%) |
| `approvedAt` | datetime(3) | 72 | 161 | 2026-08-05 09:52:22 → 2026-11-18 04:08:12 |
| `gift_detail` 🔒 | longtext | 45 | 42 | thai 30% · len ~11 |
| `discount` | decimal(65,2) | 45 | 13 | 0.0 (73%) / 10000.0 (7%) / 40000.0 (5%) / 15000.0 (4%) / 45000.0 (3%) / 5000.0 (3%) / 50000.0 (2%) / 20000.0 … |
| `deposit` | decimal(65,2) | 45 | 5 | 5000.0 (64%) / 10000.0 (17%) / 3000.0 (17%) / 0.0 (2%) / 20000.0 (0%) |
| `trade_car_some` | tinyint(1) | 0 | 2 | 0 (64%) / 1 (36%) |
| `id_promotion_2` | int | 54 | 16 | 10.0 → 26.0 |
| `change_gift` | tinyint(1) | 0 | 2 | 0 (53%) / 1 (47%) |
| `id_account_2` | int | 57 | 42 | 22.0 → 252.0 |
| `car_price` | decimal(65,2) | 45 | 13 | 819900.0 (47%) / 1199000.0 (16%) / 519900.0 (12%) / 759900.0 (8%) / 619900.0 (4%) / 509900.0 (2%) / 859900.0 … |
| `cause_cancel_gm` | longtext | 82 | 79 | thai 100% · len ~52 |
| `insurance_mode` | varchar(191) | 0 | 2 | down (97%) / yodjud (3%) |
| `discount_reason` | text | 92 | 2 | ส่วนลดแคมเปญ GAC (94%) / ส่วนลด Fleet (6%) |
| `discount_car` | decimal(65,2) | 49 | 13 | 0.0 (84%) / 20000.0 (8%) / 10000.0 (4%) / 12000.0 (1%) / 60000.0 (1%) / 90000.0 (0%) / 24900.0 (0%) / 35000.0… |
| `dpd` | decimal(65,2) | 49 | 7 | 0.0 (93%) / 10000.0 (3%) / 15000.0 (1%) / 40000.0 (1%) / 45000.0 (1%) / 20000.0 (0%) / 35000.0 (0%) |
| `payment_status` | enum('unpaid','partial','paid… | 0 | 3 | unpaid (82%) / paid (18%) / partial (0%) |
| `cancel_from_status` | varchar(30) | 87 | 6 | c_wait_create_c (39%) / f_wait_check_c (23%) / i_reject_c (15%) / g_wait_approve_c (13%) / h_approve_c (9%) /… |
| `is_manual` | tinyint(1) | 0 | 2 | 0 (100%) / 1 (0%) |
| `manual_pay_month` | decimal(65,2) | 100 | 1 | 15959.0 (100%) |
| `manual_pay_remaining` | decimal(65,2) | 100 | 1 | 122985.0 (100%) |
| `manual_total_payment` | decimal(65,2) | 100 | 1 | 117985.0 (100%) |

### `aion.taxi`

แถว ~19,689 · PK `id_taxi` · ตัวอย่าง 8,000 แถว (latest by id_taxi)
FK: `id_rent_grab_2` → `car_rent_grab.id_rent_grab` · `id_campaign_2` → `taxi_campaign.id_campaign` · `id_location_2` → `locations.location_id` · `id_promotion_2` → `taxi_promotion.id_promotion` · `id_promotion_real` → `taxi_promotion.id_promotion` · `id_series_real` → `cars_series.id_serie` · `id_user_2` → `user.id_user` · `id_user_assign_2` → `user.id_user`
ถูกอ้างโดย: `taxi_checklist.id_taxi_2` · `taxi_checklist_match_car.id_taxi_2` · `taxi_document.id_taxi_2` · `taxi_follow.id_taxi_2` · `taxi_follow_fleet.id_taxi_2` · `taxi_follow_ufund.id_taxi_2` · `taxi_guarantor.id_taxi_2` · `taxi_link_data.id_taxi_2` · `taxi_log.id_taxi_2` · `taxi_service.id_taxi_2` · `taxi_signature.id_taxi_2` · `taxi_signature_campaign.id_taxi_2`

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_taxi` 🔑 | int | 0 | 8,000 | 12788 → 20830 |
| `id_user_2` | int | 0 | 66 | 38.0 → 4460.0 |
| `id_cus_2` | int | 85 | 1,176 | 73556.0 → 88132.0 |
| `status` | enum('Wait','Reject','Approve… | 0 | 9 | Wait (86%) / delivery (6%) / Approve (4%) / pre_approve (2%) / Rework (1%) / wait_match_car (0%) / Reject (0%… |
| `PDPA` | tinyint(1) | 0 | 1 | 1 (100%) |
| `check_in_shop` | tinyint(1) | 0 | 1 | 0 (100%) |
| `createdAt` | datetime(3) | 0 | 8,000 | 2026-06-11 07:26:11 → 2026-11-18 04:23:35 |
| `updatedAt` | datetime(3) | 0 | 7,258 | 2026-06-19 05:04:54 → 2026-11-18 04:23:35 |
| `is_taxi` | tinyint(1) | 0 | 2 | 1 (53%) / 0 (47%) |
| `ex_taxi` | int | 92 | 37 | 0.0 → 2565.0 |
| `cur_taxi` | varchar(255) | 92 | 3 | รถเช่า (95%) / รถส่วนบุคคล (4%) / นิติบุคคล (สหกรณ์แท็กซี่) (1%) |
| `exp_taxi` | datetime(3) | 100 | 32 | 2025-04-05 17:00:00 → 2030-01-31 17:00:00 |
| `wts_taxi` | tinyint(1) | 92 | 2 | 0.0 (99%) / 1.0 (1%) |
| `send_document` | tinyint(1) | 0 | 2 | 1 (100%) / 0 (0%) |
| `contact_back_date` 🔒 | datetime(3) | 100 | 0 |  |
| `detail` 🔒 | longtext | 86 | 189 | thai 100% · len ~68 |
| `get_car_date` | datetime(3) | 93 | 239 | 2026-06-13 02:00:00 → 2026-11-30 02:30:00 |
| `id_location_2` | int | 94 | 1 | 183.0 (100%) |
| `remark` 🔒 | longtext | 92 | 58 | thai 100% · len ~22 |
| `vin_no` 🔒 | varchar(255) | 94 | 494 | len ~17 |
| `cancel_slip` | longtext | 100 | 0 |  |
| `status_follow` | varchar(255) | 90 | 5 |  (62%) / ติดต่อลูกค้าได้ (26%) / พร้อมรับรถ (8%) / ติดต่อลูกค้าไม่ได้ (3%) / ลูกค้าไม่สนใจแล้ว (1%) |
| `comment` 🔒 | longtext | 0 | 71 | thai 100% · len ~19 |
| `old_taxi` | varchar(255) | 92 | 8 | Toyota Altis 1.6G (57%) / Toyota Altis 1.6E (18%) / GAC Aion ES (11%) / MG EP (10%) / Toyota Fortuner (2%) / … |
| `old_taxi_type` | varchar(255) | 92 | 4 | LPG (48%) / ไฟฟ้า (21%) / น้ำมัน (16%) / NPG (14%) |
| `old_status` | varchar(191) | 87 | 6 | delivery (49%) / Approve (32%) / Wait (13%) / wait_match_car (4%) / Reject (2%) / Not_interest (0%) |
| `contact_docs` 🔒 | varchar(255) | 89 | 884 | digits_only 100% · len ~7 |
| `mortor_no` | varchar(255) | 94 | 494 | len ~26 |
| `contact_date` 🔒 | datetime(3) | 89 | 884 | 2026-06-13 04:38:17 → 2026-11-18 04:11:11 |
| `register_no` 🔒 | varchar(255) | 94 | 494 | thai 100% · len ~7 |
| `is_cancel` | datetime(3) | 100 | 9 | 2026-07-14 03:56:51 → 2026-11-11 06:44:41 |
| `fee` | decimal(65,2) | 89 | 3 | 15000.0 (86%) / 10000.0 (14%) / 20000.0 (0%) |
| `fee_addon` | decimal(65,2) | 89 | 6 | 0.0 (57%) / 3000.0 (11%) / 20000.0 (9%) / 6000.0 (9%) / 10000.0 (8%) / 2000.0 (7%) |
| `pass_buro` | varchar(255) | 100 | 3 | undefined (67%) / 11091972 (17%) / 02021972 (17%) |
| `pass_statement` | varchar(255) | 89 | 862 | id13 6% · digits_only 92% · len ~10 |
| `id_promotion_2` | int | 0 | 6 | 2.0 (80%) / 3.0 (13%) / 4.0 (7%) / 6.0 (1%) / 5.0 (0%) / 7.0 (0%) |
| `channel` | varchar(255) | 0 | 18 | Facebook - EV7 (73%) / เบอร์ท้ายรถ EV7 (8%) / Line OA - EV7 (5%) / Facebook - Sales (3%) / Tiktok - Sales (3%… |
| `source` | varchar(255) | 0 | 8 | Social - EV7 (78%) / Call in (โทรเข้ามาสอบถาม) (11%) / Social - Sales (8%) / Referal (ลูกค้าแนะนำ) (3%) / Wal… |
| `assessment` | varchar(255) | 0 | 4 | COOL (46%) / WARM (36%) / HOT (18%) / LOST (0%) |
| `id_event_2` | int | 0 | 20 | 5.0 → 246.0 |
| `new_tel` 🔒 | varchar(255) | 0 | 7,954 | mobile 100% · digits_only 100% · len ~10 |
| `customer_name` 🔒 | longtext | 0 | 7,641 | thai 97% · len ~14 |
| `date_user_assign` | datetime(3) | 13 | 6,957 | 2026-06-11 07:29:01 → 2026-11-18 04:23:35 |
| `id_user_assign_2` | int | 11 | 36 | 300.0 → 4413.0 |
| `is_job` | tinyint(1) | 0 | 2 | 0 (100%) / 1 (0%) |
| `job_detail` 🔒 | varchar(255) | 100 | 15 | thai 100% · len ~15 |
| `current_residence` | varchar(255) | 85 | 52 | thai 100% · len ~6 |
| `month_taxi` | int | 92 | 12 | 0.0 (68%) / 1.0 (10%) / 3.0 (4%) / 5.0 (4%) / 6.0 (3%) / 2.0 (3%) / 7.0 (2%) / 8.0 (2%) |
| `remark_get_car` 🔒 | varchar(255) | 100 | 3 | thai 67% · len ~17 |
| `id_serie_2` | int | 0 | 3 | 8.0 (80%) / 18.0 (13%) / 17.0 (7%) |
| `id_promotion_real` | int | 86 | 6 | 3.0 (33%) / 2.0 (28%) / 4.0 (28%) / 6.0 (6%) / 5.0 (3%) / 7.0 (2%) |
| `id_series_real` | int | 86 | 3 | 18.0 (35%) / 17.0 (35%) / 8.0 (30%) |
| `remark_cancel_ufund` 🔒 | varchar(255) | 100 | 0 |  |
| `new_follow` | tinyint(1) | 0 | 1 | 0 (100%) |
| `license_driver` 🔒 | varchar(255) | 99 | 108 | digits_only 96% · len ~8 |
| `license_start_date` 🔒 | datetime | 99 | 76 | 2025-07-29 17:00:00 → 2026-11-17 17:00:00 |
| `license_end_date` 🔒 | datetime | 99 | 98 | 2028-07-29 17:00:00 → 2030-11-22 17:00:00 |
| `normal_person` | tinyint(1) | 0 | 2 | 0 (56%) / 1 (44%) |
| `current_job` | varchar(255) | 96 | 110 | thai 100% · len ~12 |
| `fee_type` | enum('normal','special') | 0 | 1 | normal (100%) |
| `rent_item_id` | int | 94 | 516 | 16063.0 → 18127.0 |
| `style_fleet` | enum('Auto','Manaul') | 0 | 2 | Auto (86%) / Manaul (14%) |
| `customer_accept_agreement` | tinyint(1) | 0 | 2 | 0 (94%) / 1 (6%) |
| `date_start_insurance` | datetime(3) | 100 | 0 |  |
| `date_end_insurance` | datetime(3) | 100 | 0 |  |
| `id_rent_grab_2` | int | 100 | 0 |  |
| `is_grab` | tinyint(1) | 0 | 1 | 0 (100%) |
| `cancel_delivery` | datetime(3) | 100 | 0 |  |
| `deposit` | decimal(65,2) | 95 | 4 | 3000.0 (97%) / 0.0 (2%) / 10000.0 (0%) / 5000.0 (0%) |
| `status_ici` | varchar(255) | 94 | 4 | DELIVERY (96%) / CANCEL (3%) / NEW (1%) / CHANGE_CAR (0%) |
| `status_car_ici` | varchar(255) | 100 | 0 |  |
| `fee_status` | tinyint(1) | 0 | 2 | 0 (95%) / 1 (5%) |
| `fee_addon_status` | tinyint(1) | 0 | 2 | 0 (92%) / 1 (8%) |
| `deposit_status` | tinyint(1) | 0 | 2 | 0 (95%) / 1 (5%) |
| `remark_car` 🔒 | varchar(255) | 92 | 220 | thai 83% · len ~23 |
| `id_campaign_2` | int | 99 | 4 | 5.0 (48%) / 2.0 (38%) / 3.0 (10%) / 1.0 (5%) |
| `sign_campaign_date` | datetime(3) | 99 | 101 | 2026-08-06 02:06:07 → 2026-10-10 04:16:29 |
| `customer_accept_agreement_campaign` | tinyint(1) | 0 | 2 | 0 (99%) / 1 (1%) |
| `type_contract` | varchar(255) | 0 | 2 | long_contract (98%) / short_contract (2%) |
| `campaign_type_fee` | enum('deduct_fee','refund') | 99 | 1 | deduct_fee (100%) |
| `campaign_discount_amount` | decimal(65,2) | 96 | 2 | 0.0 (81%) / 5001.0 (19%) |
| `campaign_quota_conflict` | tinyint(1) | 0 | 1 | 0 (100%) |
| `credit_compromise` | tinyint(1) | 0 | 2 | 0 (98%) / 1 (2%) |
| `get_car_date_tracking` | datetime(3) | 100 | 3 | 2026-10-08 02:00:00 → 2026-10-09 02:00:00 |

### `aion.taxi_follow`

แถว ~5,182 · PK `id_follow` · ตัวอย่าง 5,755 แถว (latest by id_follow)
FK: `id_taxi_2` → `taxi.id_taxi` · `id_user_2` → `user.id_user`

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_follow` 🔑 | int | 0 | 5,755 | 4 → 5809 |
| `status` | varchar(255) | 0 | 5 | พร้อมรับรถ (51%) / ติดต่อลูกค้าได้ (37%) / ลูกค้าไม่สนใจแล้ว (6%) / ติดต่อลูกค้าไม่ได้ (6%) / ไม่พร้อมรับรถ (… |
| `detail` 🔒 | longtext | 0 | 3,561 | thai 96% · len ~28 |
| `createdAt` | datetime(3) | 0 | 5,755 | 2025-04-22 02:37:02 → 2026-11-18 04:21:58 |
| `id_taxi_2` | int | 0 | 3,171 | 39 → 20762 |
| `id_user_2` | int | 2 | 85 | 38.0 → 4413.0 |
| `remark` 🔒 | longtext | 60 | 10 | thai 100% · len ~12 |

### `aion.taxi_guarantor`

แถว ~171 · PK `id_guarantor` · ตัวอย่าง 231 แถว (latest by id_guarantor)
FK: `id_district_2` → `districts.id_district` · `id_taxi_2` → `taxi.id_taxi`
ถูกอ้างโดย: `taxi_guarantor_identify.id_guarantor_2`

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_guarantor` 🔑 🔒 | int | 0 | 231 | 47 → 283 |
| `id_taxi_2` | int | 0 | 210 | 39 → 20539 |
| `firstname` 🔒 | varchar(255) | 0 | 198 | thai 100% · len ~7 |
| `surname` 🔒 | varchar(255) | 0 | 205 | thai 100% · len ~9 |
| `tel` 🔒 | varchar(255) | 0 | 207 | mobile 100% · digits_only 98% · len ~10 |
| `email` 🔒 | varchar(255) | 1 | 153 | mobile 7% · email 77% · len ~14 |
| `line_id` 🔒 | varchar(255) | 0 | 205 | mobile 80% · digits_only 81% · len ~10 |
| `birthday` 🔒 | datetime(3) | 0 | 205 |  |
| `current_job` | varchar(255) | 0 | 81 | thai 99% · len ~12 |
| `id_district_2` | int | 0 | 167 | 100204 → 961331 |
| `address` 🔒 | longtext | 0 | 207 | thai 100% · len ~100 |
| `createdAt` | datetime(3) | 0 | 231 | 2025-03-10 04:18:33 → 2026-11-15 05:06:36 |
| `updatedAt` | datetime(3) | 0 | 231 | 2025-03-11 03:04:07 → 2026-11-16 03:41:22 |
| `IdentityCard` 🔒 | varchar(13) | 0 | 206 | id13 100% · digits_only 100% · len ~13 |
| `prefix` 🔒 | varchar(255) | 0 | 3 | thai 100% · len ~4 |
| `relationship` | varchar(255) | 0 | 8 | สามี ภรรยา (28%) / พี่ น้อง (19%) / เพื่อน (19%) / บุตร, หลาน (15%) / แฟน (10%) / บิดา มารดา (8%) / ลุง ป้า (… |
| `comment` 🔒 | longtext | 100 | 0 |  |
| `pass_buro` | varchar(255) | 100 | 0 |  |
| `pass_statement` | varchar(255) | 73 | 61 | id13 14% · digits_only 89% · thai 10% · len ~11 |

### `aion.taxi_document`

แถว ~64,621 · PK `id_taxi_doc` · ตัวอย่าง 20,000 แถว (latest by id_taxi_doc)
FK: `id_taxi_2` → `taxi.id_taxi`

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_taxi_doc` 🔑 | int | 0 | 20,000 | 47303 → 67607 |
| `type` | varchar(255) | 0 | 33 | thai 100% · len ~20 |
| `name` 🔒 | varchar(255) | 0 | 18,568 | thai 34% · len ~22 |
| `createdAt` | datetime(3) | 0 | 7,859 | 2026-06-26 02:28:25 → 2026-11-18 04:09:10 |
| `updatedAt` | datetime(3) | 0 | 8,167 | 2026-06-26 02:28:25 → 2026-11-18 04:09:10 |
| `id_taxi_2` | int | 0 | 4,155 | 41 → 20787 |
| `status` | tinyint(1) | 0 | 2 | 1 (95%) / 0 (5%) |

### `aion.cars_series`

แถว ~19 · PK `id_serie` · ตัวอย่าง 20 แถว (latest by id_serie)
FK: `id_model_2` → `cars_models.id_model`
ถูกอ้างโดย: `car_rent_grab.id_series_2` · `cars_colors.id_serie_2` · `cars_series_match.id_serie_booking_2` · `cars_series_match.id_serie_stock_2` · `cars_series_question.id_series_2` · `cars_series_rent.id_serie_2` · `gift_list_car.id_serie_2` · `matchDiscountAndSeries.serieId` · `matchGiftAndSeries.serieId` · `product.id_serie_2` · `stock_lot.id_serie_2` · `taxi.id_series_real` · `taxi_campaign_series.id_series_2` · `taxi_promotion_series.id_series_2` · `testdrive.id_serie_2`

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_serie` 🔑 | int | 0 | 20 | 1 → 22 |
| `name` 🔒 | varchar(191) | 0 | 20 | len ~9 |
| `price` | int | 0 | 18 | 777 → 8999000 |
| `id_model_2` | int | 0 | 8 | 3 (30%) / 1 (25%) / 4 (10%) / 5 (10%) / 2 (10%) / 8 (5%) / 7 (5%) / 6 (5%) |
| `image` 🔒 | varchar(191) | 30 | 12 | len ~14 |
| `createdAt` | datetime(3) | 0 | 12 | 2024-03-14 11:48:29 → 2026-08-06 09:33:00 |
| `updatedAt` | datetime(3) | 0 | 18 | 2024-03-26 06:33:16 → 2026-11-13 05:24:33 |
| `status` | tinyint(1) | 0 | 2 | 1 (80%) / 0 (20%) |
| `motor_detail` 🔒 | varchar(255) | 10 | 5 | thai 100% · len ~35 |
| `battery_detail` 🔒 | varchar(255) | 10 | 9 | thai 100% · len ~59 |
| `engine_detail` 🔒 | varchar(255) | 95 | 1 | thai 100% · len ~38 |
| `type_detail` 🔒 | varchar(255) | 10 | 1 | thai 100% · len ~37 |
| `is_fifo` | tinyint(1) | 0 | 1 | 1 (100%) |
| `deposit` | decimal(65,2) | 0 | 3 | 3000.0 (70%) / 10000.0 (20%) / 5000.0 (10%) |

### `aion.cars_colors`

แถว ~657 · PK `id_color` · ตัวอย่าง 660 แถว (latest by id_color)
FK: `id_serie_2` → `cars_series.id_serie`
ถูกอ้างโดย: `booking.id_car_color` · `booking_delivery.id_car_color_2` · `car_company.id_color_2` · `cars_colors_image.id_color_2` · `interesting.id_color_2` · `product_color.id_color_2` · `stock.id_color_2` · `stock_lot.id_color_2`

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_color` 🔑 | int | 0 | 660 | 1 → 667 |
| `in_side` | varchar(191) | 0 | 24 | Midnight Black (10%) / Rosy Coastline (9%) / Subtle Lavender (9%) / Fairy Wonderland (9%) / Azure Ocean (9%) … |
| `in_hex_1` | varchar(191) | 100 | 0 |  |
| `in_hex_2` | varchar(191) | 100 | 0 |  |
| `out_side` | varchar(191) | 0 | 77 | thai 22% · len ~19 |
| `out_hex` | varchar(191) | 100 | 0 |  |
| `image` 🔒 | varchar(255) | 44 | 237 | id13 17% · len ~28 |
| `image_in` 🔒 | varchar(255) | 51 | 225 | len ~47 |
| `id_serie_2` | int | 0 | 20 | 1 → 22 |
| `product_code` | varchar(255) | 32 | 390 | len ~10 |
| `createdAt` | datetime(3) | 0 | 81 | 2024-03-14 11:51:46 → 2026-08-07 09:22:00 |
| `updatedAt` | datetime(3) | 0 | 75 | 2024-03-26 06:33:16 → 2026-08-07 09:22:00 |
| `status` | tinyint(1) | 0 | 2 | 0 (61%) / 1 (39%) |
| `in_side_thai` | varchar(191) | 31 | 20 | ดำ (30%) / น้ำตาล (17%) / ครีม (11%) / ดำ-เงิน (6%) / น้ำตาลแดง (5%) / ฟ้า-ส้ม (4%) / ชมพู (4%) / ม่วง (4%) |
| `out_side_thai` | varchar(191) | 29 | 23 | ขาว (19%) / ดำ (17%) / เงิน (13%) / เทา (7%) / เขียว (7%) / ส้ม (5%) / เหลือง (4%) / น้ำตาล (3%) |
| `bcls_item_no` | varchar(255) | 32 | 389 | len ~10 |

### `aion.cars_colors_stock`

แถว ~3,823 · PK `id_stock` · ตัวอย่าง 3,368 แถว (latest by id_stock)
ถูกอ้างโดย: `booking_gift_reserve.id_stock_2` · `booking_match_car_history.id_stock_2` · `booking_summary_car_image.id_stock_2` · `stock_car_status_request.id_stock_2`

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_stock` 🔑 | int | 0 | 3,368 | 1 → 3373 |
| `vin_no` 🔒 | varchar(255) | 0 | 3,368 | len ~17 |
| `motor_no` 🔒 | varchar(255) | 0 | 3,272 | len ~24 |
| `id_match_2` | int | 89 | 381 | 2.0 → 575.0 |
| `approve_location` | varchar(191) | 0 | 13 | ID01 (20%) / ID62004 (13%) / ID62008 (12%) / ID62015 (10%) / ID62013 (7%) / ID62016 (6%) / ID62010 (6%) / ID6… |
| `gg_sheet_cause` | longtext | 41 | 147 | thai 9% · len ~10 |
| `status_car` | varchar(255) | 0 | 5 | Available (33%) / Unavailable (30%) / Fleet (27%) / Matched (10%) / Delivered (0%) |
| `warehouse_location` | varchar(191) | 0 | 18 | ID62900 (25%) / ID62008 (11%) / ID62004 (11%) / ID62010 (9%) / ID62015 (9%) / ID62019 (8%) / ID62016 (6%) / I… |
| `id_color_2` | int | 0 | 69 | 1 → 667 |
| `floor_plan` | enum('cash','leasing','KLeasi… | 0 | 2 | leasing (56%) / cash (44%) |
| `ws_date` | datetime | 10 | 153 | 2025-11-01 17:00:00 → 2026-11-03 17:00:00 |
| `createdAt` | datetime | 0 | 387 | 2026-05-19 21:46:38 → 2026-11-18 04:00:40 |
| `updatedAt` | datetime(3) | 0 | 1,156 | 2026-05-19 21:46:40 → 2026-11-18 04:24:56 |
| `old_status_car` | varchar(255) | 89 | 4 | Available (91%) / Matched (6%) / Unavailable (2%) / Fleet (1%) |
| `floor_plan_detail` 🔒 | enum('cash','leasing','KLeasi… | 0 | 4 | len ~5 |
| `decorative_set` | tinyint(1) | 0 | 2 | 0 (100%) / 1 (0%) |

### `aion.locations`

แถว ~200 · PK `location_id` · ตัวอย่าง 230 แถว (latest by location_id)
FK: `id_company_2` → `company.company_id` · `id_district_2` → `districts.id_district`
ถูกอ้างโดย: `booking.id_location_2` · `chat_page_location.id_location_2` · `company.main_location_id_2` · `crm.location_id_2` · `gift_stock.id_location_2` · `gr_car_order_branch.id_location_2` · `gr_car_order_branch.id_pickup_location_2` · `location_address.id_location_2` · `location_content_permission.id_location_2` · `red_label.location_id` · `stock.id_location_2` · `stock_lot.id_location_stock_2` · `stock_mis.id_location_now_2` · `taxi.id_location_2` · `taxi_grab.id_location_2` · `taxi_lineman.id_location_2` · `taxi_link.id_location_2` · `testdrive.id_location_2` · `user.id_location_2`

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `location_id` 🔑 | int | 0 | 230 | 5 → 262 |
| `id_location` | varchar(191) | 0 | 230 | digits_only 13% · len ~5 |
| `name_location` 🔒 | varchar(255) | 0 | 230 | thai 29% · len ~28 |
| `name_event` 🔒 | varchar(255) | 29 | 164 | thai 32% · len ~32 |
| `id_district_2` | int | 0 | 122 | 100301 → 961329 |
| `address` 🔒 | longtext | 15 | 159 | thai 73% · len ~32 |
| `email` 🔒 | varchar(255) | 16 | 2 | len ~0 |
| `tel` 🔒 | varchar(255) | 16 | 79 | mobile 26% · digits_only 35% · len ~4 |
| `status` | tinyint(1) | 0 | 2 | 1 (94%) / 0 (6%) |
| `mode` | enum('Normal','Event','Shop',… | 0 | 5 | Event (70%) / HQ (14%) / Shop (13%) / Normal (3%) / Storage (0%) |
| `type_location` | varchar(255) | 76 | 3 | HQ (57%) / DN (25%) / DS (18%) |
| `event_start` | datetime(3) | 94 | 14 | 2024-05-27 17:00:00 → 2026-07-27 17:00:00 |
| `event_end` | datetime(3) | 94 | 13 | 2024-06-02 17:00:00 → 2026-08-02 17:00:00 |
| `createdAt` | datetime(3) | 0 | 195 | 2024-03-21 03:51:06 → 2026-11-11 07:35:49 |
| `updatedAt` | datetime(3) | 0 | 198 | 2024-11-18 08:59:09 → 2026-11-11 07:38:13 |
| `is_ev` | tinyint(1) | 0 | 2 | 0 (81%) / 1 (19%) |
| `id_company_2` | int | 91 | 12 | 14.0 (25%) / 11.0 (15%) / 12.0 (15%) / 22.0 (5%) / 21.0 (5%) / 17.0 (5%) / 18.0 (5%) / 20.0 (5%) |

### `aion.company`

แถว ~12 · PK `company_id` · ตัวอย่าง 12 แถว (latest by company_id)
FK: `main_location_id_2` → `locations.location_id`
ถูกอ้างโดย: `account.id_company_2` · `car_company.id_company_2` · `gift_list_company.id_company_2` · `gift_stock.id_company_2` · `gr_car_order_branch.id_company_2` · `locations.id_company_2` · `qr_payment_transaction.company_id`

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `company_id` 🔑 | int | 0 | 12 | 22 (8%) / 21 (8%) / 20 (8%) / 19 (8%) / 18 (8%) / 17 (8%) / 16 (8%) / 15 (8%) |
| `id_company` | varchar(255) | 0 | 12 | GI12 (8%) / GI11 (8%) / GI10 (8%) / GI09 (8%) / GI08 (8%) / GI07 (8%) / GI05 (8%) / GI04 (8%) |
| `name_company` 🔒 | varchar(255) | 0 | 12 | thai 100% · len ~38 |
| `createdAt` | datetime(3) | 0 | 2 | 2025-02-24 11:01:00 → 2025-05-18 18:15:00 |
| `updatedAt` | datetime(3) | 0 | 2 | 2025-02-24 11:01:00 → 2025-05-18 18:15:00 |
| `main_location_id_2` | int | 0 | 12 | 208 (8%) / 88 (8%) / 18 (8%) / 9 (8%) / 19 (8%) / 20 (8%) / 16 (8%) / 11 (8%) |
| `qr_payment` | longtext | 100 | 0 |  |
| `ttb_biller_no` | varchar(15) | – | – | (ไม่ได้ profile) |
| `ttb_merchant_id` | varchar(3) | – | – | (ไม่ได้ profile) |
| `ttb_jwt_iss` | varchar(50) | – | – | (ไม่ได้ profile) |

### `aion.user`

แถว ~1,176 · PK `id_user` · ตัวอย่าง 1,204 แถว (latest by id_user)
FK: `id_location_2` → `locations.location_id` · `id_preset_2` → `taxi_preset.id_preset`
ถูกอ้างโดย: `admin_lead.id_user_2` · `booking.id_user_2` · `booking_delivery_image.id_user_2` · `booking_identity_card.id_user_2` · `booking_match_log.id_user_2` · `booking_summary_approve.id_user_2` · `booking_summary_customer.id_user_2` · `booking_summary_document.archived_by` · `booking_summary_document.id_user_2` · `booking_summary_payment.id_user_2` · `booking_summary_payment_deduct.id_user_2` · `buyback_iphone.id_user_update_2` · `car_check_delivery.id_user_2` · `chat_folder.create_by` · `chat_folder.id_user_2` · `chat_folder_answer.create_by` · `chat_room.id_user_2` · `chat_room_message.id_user_2` · `chat_room_tag.id_user_2` · `check_summary_approve.id_user_2` · `crm.id_user_2` · `crm_case_log.id_user_2` · `crm_comment.id_user_2` · `crm_file.id_user_2` · `echo_user.id_user_2` · `gr_car_order.created_by` · `gr_car_order_log.id_user_2` · `gr_car_receive_doc.id_user_2` · `gr_car_receive_inspect.

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_user` 🔑 | int | 0 | 1,204 | 1 → 4464 |
| `username` | varchar(255) | 0 | 1,204 | len ~7 |
| `password` | varchar(255) | – | – | (ไม่ได้ profile) |
| `fullname` 🔒 | varchar(255) | 0 | 1,119 | thai 90% · len ~17 |
| `email` 🔒 | varchar(255) | 19 | 443 | email 49% · len ~11 |
| `tel` 🔒 | varchar(255) | 19 | 460 | mobile 50% · digits_only 10% · len ~6 |
| `role` | enum('Sales','Finance','Marke… | 0 | 21 | Sales (56%) / AdminAion (9%) / HQ (9%) / Manager (7%) / Fleet (4%) / CS (3%) / Technician (3%) / CAUfund (2%) |
| `id_location_2` | int | 0 | 44 | 5.0 → 256.0 |
| `status` | tinyint(1) | 0 | 2 | 0 (56%) / 1 (44%) |
| `createdAt` | datetime(3) | 0 | 887 | 2022-07-21 12:00:00 → 2026-11-17 03:48:14 |
| `updatedAt` | datetime(3) | 0 | 525 | 2022-07-21 12:00:00 → 2026-11-18 11:04:09 |
| `reportTo` | varchar(191) | 69 | 53 | len ~7 |
| `OrgCode` | enum('Com7','Aion','DPI1','CF… | 0 | 3 | Aion (98%) / Com7 (2%) / DPI1 (1%) |
| `id_preset_2` | int | 97 | 2 | 35.0 (94%) / 36.0 (6%) |
| `totp_secret` | varchar(255) | – | – | (ไม่ได้ profile) |

### `aion.gr_car_order`

แถว ~75 · PK `id_order` · ตัวอย่าง 75 แถว (latest by id_order)
FK: `created_by` → `user.id_user`
ถูกอ้างโดย: `gr_car_order_item.id_order_2` · `gr_car_order_log.id_order_2` · `gr_car_order_po.id_order_2`

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id_order` 🔑 | int | 0 | 75 | 1 → 82 |
| `order_number` | varchar(191) | 0 | 75 | len ~11 |
| `car_type` | enum('general','ev7','fleet',… | 0 | 3 | general (72%) / fleet (27%) / ev7 (1%) |
| `payment_plan` | enum('floor_plan','cash') | 0 | 2 | floor_plan (99%) / cash (1%) |
| `order_type` | enum('normal','special') | 0 | 2 | normal (72%) / special (28%) |
| `status` | enum('wait_approve','not_appr… | 0 | 5 | success (65%) / check_po (29%) / cancelled (3%) / wait_approve (1%) / not_approved (1%) |
| `shipping_method` | varchar(191) | 0 | 1 | การขนส่งทางบก (100%) |
| `is_backorder` | tinyint(1) | 0 | 1 | 0 (100%) |
| `to_rental_warehouse` | tinyint(1) | 0 | 1 | 1 (100%) |
| `express_delivery` | tinyint(1) | 0 | 1 | 1 (100%) |
| `use_refund` | tinyint(1) | 0 | 1 | 0 (100%) |
| `change_address` 🔒 | tinyint(1) | 0 | 1 |  |
| `special_type` | varchar(191) | 72 | 2 | จัดซื้อราชการ หน่วยงานภาครัฐ (95%) / จัดซื้อองค์กร (5%) |
| `fleet_vip` | tinyint(1) | 0 | 2 | 0 (72%) / 1 (28%) |
| `approver_role` | enum('Sales','Finance','Marke… | 96 | 2 | AdminBuyer (67%) / Finance (33%) |
| `approve_qty` | int | 0 | 20 | 1 → 50 |
| `approve_amount` | decimal(65,2) | 0 | 46 | 491400.0 → 42644999.5 |
| `client_request_id` | varchar(191) | 0 | 75 | len ~36 |
| `created_by` | int | 0 | 1 | 4040 (100%) |
| `createdAt` | datetime(3) | 0 | 75 | 2026-08-25 08:41:48 → 2026-11-17 07:20:06 |
| `updatedAt` | datetime(3) | 0 | 75 | 2026-08-25 10:17:00 → 2026-11-17 09:44:39 |

### `aion.mis_api_log`

แถว ~18,582 · PK `id` · ตัวอย่าง 20,000 แถว (latest by id)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id` 🔑 | int | 0 | 20,000 | 2227 → 22226 |
| `endpoint` | varchar(500) | 0 | 10 | getFloorplanByCompany (87%) / postDeposit (6%) / UpdatePaymentGAC (5%) / createPurchaseOrder (2%) / gr-car/rp… |
| `method` | varchar(10) | 0 | 1 | POST (100%) |
| `company` | varchar(50) | 5 | 12 |  (91%) / GI01 (2%) / GI03 (1%) / GI09 (1%) / GI10 (1%) / GI12 (1%) / GI08 (1%) / GI07 (1%) |
| `request_body` | longtext | 0 | 2,304 | len ~26 |
| `response_body` | longtext | 4 | 319 | thai 6% · len ~98 |
| `status_code` | int | 94 | 2 | 200.0 (100%) / 400.0 (0%) |
| `success` | tinyint(1) | 0 | 2 | 1 (95%) / 0 (5%) |
| `error_message` 🔒 | longtext | 95 | 6 | len ~29 |
| `duration_ms` | int | 0 | 1,517 | 0 → 58454 |
| `createdAt` | datetime(3) | 0 | 19,939 | 2026-08-15 09:30:00 → 2026-11-18 04:00:01 |

## ตารางทั้งหมด (เรียงตามจำนวนแถว)

ตารางที่ไม่ได้ profile ดูคอลัมน์ได้ที่ `_data/columns.csv` · index ที่ `_data/indexes.csv` · ชื่อขึ้นต้น backup / tmp / test / log มักเป็นของชั่วคราว

| ตาราง | ชนิด | แถว | คอลัมน์ | PK |
|---|---|--:|--:|---|
| `aion.follow_lead` | TABLE | 218,292 | 8 | id_folow |
| `aion.booking_gift` | TABLE | 125,485 | 4 | id_b_g |
| `aion.gift_list_company` | TABLE | 92,044 | 5 | id_list_company |
| `aion.customers` | TABLE | 77,279 | 16 | id_customer |
| `aion.interesting` | TABLE | 77,149 | 13 | id_in |
| `aion.lead` | TABLE | 72,674 | 5 | id_lead |
| `aion.taxi_log` | TABLE | 67,916 | 9 | id_taxi_log |
| `aion.taxi_document` | TABLE | 64,621 | 7 | id_taxi_doc |
| `aion.testdrive_before_image` | TABLE | 51,592 | 5 | id_image |
| `aion.taxi_follow_fleet` | TABLE | 47,914 | 7 | id_follow_fleet |
| `aion.testdrive` | TABLE | 21,823 | 10 | id_test |
| `aion.taxi` | TABLE | 19,689 | 84 | id_taxi |
| `aion.mis_api_log` | TABLE | 18,582 | 11 | id |
| `aion.testdrive_before` | TABLE | 14,367 | 7 | id_before |
| `aion.booking_slip` | TABLE | 13,541 | 14 | id_slip |
| `aion.booking` | TABLE | 13,168 | 35 | id_booking |
| `aion.gift_list` | TABLE | 9,398 | 7 | id_list |
| `aion.taxi_checklist` | TABLE | 8,048 | 4 | id_taxi_checklist |
| `aion.districts` | TABLE | 7,421 | 7 | id_district |
| `aion.customer_identify` | TABLE | 5,956 | 5 | id_customer_identify |
| `aion.taxi_document_lineman` | TABLE | 5,754 | 7 | id_doc |
| `aion.taxi_signature` | TABLE | 5,429 | 8 | id_signature |
| `aion.taxi_follow` | TABLE | 5,182 | 7 | id_follow |
| `aion.taxi_checklist_lineman` | TABLE | 4,780 | 4 | id_taxi_checklist |
| `aion.otp` | TABLE | 4,776 | 5 | id_otp |
| `aion.booking_contract` | TABLE | 4,759 | 28 | id_contract |
| `aion.user_permission` | TABLE | 4,620 | 6 | id_permission |
| `aion.testdrive_after_image` | TABLE | 4,112 | 5 | id_image |
| `aion.cars_colors_stock` | TABLE | 3,823 | 16 | id_stock |
| `aion.taxi_follow_ufund` | TABLE | 3,600 | 6 | id_follow_ufund |
| `aion.taxi_checklist_match_car_lineman` | TABLE | 3,319 | 4 | id_taxi_checklist |
| `aion.booking_summary_extends` | TABLE | 2,555 | 9 | id_extend |
| `aion.admin_follow_lead` | TABLE | 2,552 | 8 | id_admin_folow |
| `aion.car_company` | TABLE | 2,440 | 5 | id_car |
| `aion.taxi_lineman` | TABLE | 2,359 | 33 | id_line_man |
| `aion.taxi_document_grab` | TABLE | 2,320 | 7 | id_doc |
| `aion.booking_summary_document` | TABLE | 2,310 | 11 | id_doc |
| `aion.location_content_permission` | TABLE | 2,257 | 5 | id_location_permis |
| `aion.taxi_lineman_log_api_icare` | TABLE | 2,236 | 5 | id_log |
| `aion.taxi_checklist_grab` | TABLE | 2,231 | 4 | id_taxi_checklist |
| `aion.taxi_checklist_match_car` | TABLE | 2,121 | 4 | id_taxi_checklist |
| `aion.taxi_recommend` | TABLE | 1,762 | 6 | id_recommend |
| `aion.booking_summary_gift_list` | TABLE | 1,603 | 4 | id_gift_list |
| `aion.admin_lead` | TABLE | 1,532 | 7 | id_admin_lead |
| `aion.booking_gift_reserve` | TABLE | 1,525 | 13 | id_reserve |
| `aion.taxi_log_api_grab` | TABLE | 1,470 | 6 | id_log |
| `aion.booking_summary_gift` | TABLE | 1,391 | 7 | id_prime |
| `aion.taxi_checklist_match_car_grab` | TABLE | 1,284 | 4 | id_taxi_checklist |
| `aion.user` | TABLE | 1,176 | 15 | id_user |
| `aion.payment_gac` | TABLE | 1,102 | 4 | id_payment_gac |
| `aion.taxi_log_api_payment` | TABLE | 961 | 6 | id_log |
| `aion.taxi_grab` | TABLE | 943 | 31 | id_grab |
| `aion.amphures` | TABLE | 929 | 6 | id_amphure |
| `aion.booking_summary_approve` | TABLE | 922 | 10 | id_approve |
| `aion.image_slip_event` | TABLE | 820 | 5 | id_image |
| `aion.slip_event` | TABLE | 807 | 4 | id_slip |
| `aion.booking_match_log` | TABLE | 780 | 6 | id_log |
| `aion.gift_stock` | TABLE | 671 | 7 | id_gift_stock |
| `aion.cars_colors` | TABLE | 657 | 16 | id_color |
| `aion.testdrive_after` | TABLE | 635 | 5 | id_after |
| `aion.gr_car_order_car` | TABLE | 569 | 18 | id_car |
| `aion.booking_match_car` | TABLE | 562 | 29 | id_match |
| `aion.gr_car_order_po` | TABLE | 560 | 26 | id_po |
| `aion.gr_car_order_log` | TABLE | 552 | 8 | id_log |
| `aion.booking_match_car_history` | TABLE | 537 | 5 | id_history |
| `aion.gr_car_floorplan_hold` | TABLE | 480 | 8 | id_hold |
| `aion.crm_case_log` | TABLE | 466 | 5 | id_log |
| `aion.booking_identity_card` | TABLE | 454 | 5 | id_card |
| `aion.taxi_signature_grab` | TABLE | 426 | 8 | id_signature |
| `aion.taxi_signature_campaign` | TABLE | 426 | 8 | id_signature |
| `aion.booking_document` | TABLE | 412 | 8 | id_doc |
| `aion.role_content_permission` | TABLE | 412 | 5 | id_role_permis |
| `aion.taxi_log_api_icare` | TABLE | 374 | 5 | id_log |
| `aion.gr_car_order_item` | TABLE | 284 | 11 | id_item |
| `aion.gr_car_order_branch` | TABLE | 284 | 12 | id_branch |
| `aion.taxi_signature_lineman` | TABLE | 272 | 8 | id_signature |
| `aion._prisma_migrations` | TABLE | 250 | 8 | id |
| `aion.taxi_service` | TABLE | 247 | 11 | id_service |
| `aion.account` | TABLE | 231 | 5 | id_account |
| `aion.taxi_guarantor_identify` | TABLE | 231 | 6 | id_guarantor_identify |
| `aion.matchGiftAndSeries` | TABLE | 224 | 4 | id |
| `aion.taxi_service_document` | TABLE | 213 | 7 | id_service_doc |
| `aion.locations` | TABLE | 200 | 17 | location_id |
| `aion.taxi_guarantor` | TABLE | 171 | 19 | id_guarantor |
| `aion.booking_summary_payment` | TABLE | 147 | 17 | id_payment |
| `aion.chat_room_message` | TABLE | 143 | 8 | id_message |
| `aion.qr_payment_transaction` | TABLE | 135 | 19 | id |
| `aion.gift_list_car` | TABLE | 126 | 5 | id_list_car |
| `aion.image_content` | TABLE | 126 | 5 | id_image_content |
| `aion.booking_summary_car_image` | TABLE | 106 | 8 | id_image |
| `aion.ttb_notification_log` | TABLE | 86 | 15 | id |
| `aion.gr_car_rpa_callback` | TABLE | 79 | 5 | id_callback |
| `aion.provinces` | TABLE | 77 | 8 | id_province |
| `aion.gr_car_order` | TABLE | 75 | 21 | id_order |
| `aion.stock` | TABLE | 74 | 6 | id_stock |
| `aion.booking_gift_reserve_document` | TABLE | 74 | 7 | id_doc |
| `aion.product_color_history` | TABLE | 69 | 7 | id_history |
| `aion.file_content` | TABLE | 58 | 5 | id_file |
| `aion.link_content` | TABLE | 56 | 6 | id_link |
| `aion.product_color` | TABLE | 55 | 10 | id_pc |
| `aion.crm` | TABLE | 54 | 18 | id_crm |
| `aion.gr_car_floorplan` | TABLE | 44 | 7 | id_floorplan |
| `aion.matchDiscountAndSeries` | TABLE | 42 | 4 | id |
| `aion.news_content` | TABLE | 40 | 11 | id_content |
| `aion.stock_serial` | TABLE | 36 | 8 | id_stock_serial |
| `aion.crm_comment` | TABLE | 35 | 6 | id_comment |
| `aion.gift` | TABLE | 34 | 8 | id_gift |
| `aion.booking_cancel` | TABLE | 32 | 12 | id_cancel |
| `aion.taxi_preset` | TABLE | 31 | 7 | id_preset |
| `aion.colors_manage` | TABLE | 29 | 6 | id |
| `aion.discounts` | TABLE | 26 | 9 | id |
| `aion.booking_delivery_image` | TABLE | 22 | 7 | id_image |
| `aion.user_zone` | TABLE | 20 | 6 | id_zone |
| `aion.cars_series` | TABLE | 19 | 14 | id_serie |
| `aion.taxi_auto_assign` | TABLE | 19 | 5 | id_auto |
| `aion.question` | TABLE | 18 | 9 | id_quest |
| `aion.import_car` | TABLE | 14 | 7 | id_import |
| `aion.location_address` | TABLE | 13 | 6 | id_location_address |
| `aion.taxi_campaign_series` | TABLE | 12 | 4 | id_c_s |
| `aion.gr_car_vendor` | TABLE | 12 | 6 | id_vendor |
| `aion.gr_car_receive_photo` | TABLE | 12 | 4 | id_photo |
| `aion.company` | TABLE | 12 | 10 | company_id |
| `aion.crm_sub_category` | TABLE | 11 | 8 | id_sub |
| `aion.booking_delivery` | TABLE | 11 | 17 | id_delivery |
| `aion.crm_file` | TABLE | 10 | 7 | id_file |
| `aion.taxi_remark` | TABLE | 9 | 4 | id_taxi_remark |
| `aion.booking_cancel_document` | TABLE | 9 | 8 | id_doc |
| `aion.taxi_blacklist` | TABLE | 8 | 6 | id_blacklist |
| `aion.cars_series_rent` | TABLE | 8 | 6 | id_rent |
| `aion.category_question` | TABLE | 7 | 5 | id_category |
| `aion.mail_event` | TABLE | 7 | 15 | id_mail |
| `aion.product` | TABLE | 7 | 7 | id_product |
| `aion.taxi_promotion` | TABLE | 7 | 7 | id_promotion |
| `aion.taxi_promotion_series` | TABLE | 7 | 4 | id_p_s |
| `aion.cars_models` | TABLE | 6 | 5 | id_model |
| `aion.geographies` | TABLE | 6 | 4 | id_geography |
| `aion.gr_car_receive_doc` | TABLE | 6 | 7 | id_receive_doc |
| `aion.booking_summary_customer` | TABLE | 6 | 14 | id_summary_customer |
| `aion.car_rent_grab` | TABLE | 6 | 8 | id_rent_grab |
| `aion.product_lot` | TABLE | 5 | 6 | id_lot |
| `aion.chat_room` | TABLE | 4 | 8 | id_room |
| `aion.booking_cancel_approve` | TABLE | 4 | 8 | id_approve |
| `aion.taxi_campaign` | TABLE | 4 | 14 | id_campaign |
| `aion.chat_customer` | TABLE | 4 | 7 | id_customer |
| `aion.category_news` | TABLE | 4 | 5 | id_cate_news |
| `aion.gr_car_receive_inspect` | TABLE | 3 | 10 | id_inspect |
| `aion.taxi_insurance` | TABLE | 2 | 9 | id_insurance |
| `aion.taxi_sign` | TABLE | 2 | 6 | id_taxi_sign |
| `aion.gr_car_receive_defect_photo` | TABLE | 2 | 3 | id_defect_photo |
| `aion.gr_car_sequence` | TABLE | 2 | 4 | id_seq |
| `aion.chat_page_location` | TABLE | 2 | 4 | id_page_user |
| `aion.crm_category` | TABLE | 2 | 5 | id_category |
| `aion.taxi_link` | TABLE | 1 | 7 | id_taxi_link |
| `aion.answer_check_delivery` | TABLE | 0 | 6 | id_answer_delivery |
| `aion.booking_gift_other` | TABLE | 0 | 6 | id_gift_other |
| `aion.booking_fix_log` | TABLE | 0 | 7 | id_log |
| `aion.booking_receipt_gac` | TABLE | 0 | 5 | id_receipt |
| `aion.booking_mis_document` | TABLE | 0 | 6 | id_mis_doc |
| `aion.document_environment_check` | TABLE | 0 | 5 | id_doc |
| `aion.document_delivery` | TABLE | 0 | 7 | id_doc |
| `aion.document_checkstock` | TABLE | 0 | 5 | id_doc |
| `aion.document_check_pdi` | TABLE | 0 | 7 | id_doc |
| `aion.document_check_delivery_aion` | TABLE | 0 | 5 | id_check_delivery_doc_aion |
| `aion.document_check_delivery` | TABLE | 0 | 5 | id_check_delivery_doc |
| `aion.document_check_accessory` | TABLE | 0 | 5 | id_accessory_doc |
| `aion.document_answer_bytask` | TABLE | 0 | 5 | id_doc |
| `aion.docs_summary_sales` | TABLE | 0 | 6 | id_docs |
| `aion.detail_gift_delivery` | TABLE | 0 | 6 | id_detail_gift_delivery |
| `aion.detail_answer_delivery_aion` | TABLE | 0 | 10 | id_detail_delivery_aion |
| `aion.detail_car_image` | TABLE | 0 | 6 | id_car_img |
| `aion.detail_answer_delivery` | TABLE | 0 | 10 | id_detail_delivery |
| `aion.detail_answer_bytask` | TABLE | 0 | 9 | id_detail |
| `aion.check_summary_approve` | TABLE | 0 | 7 | id_approve |
| `aion.detail_accessory_delivery` | TABLE | 0 | 6 | id_detail_accessory |
| `aion.check_summary_extends` | TABLE | 0 | 8 | id_extend |
| `aion.content_condition` | TABLE | 0 | 5 | id_condition |
| `aion.check_gift_delivery` | TABLE | 0 | 6 | id_gift_delivery |
| `aion.check_delivery` | TABLE | 0 | 5 | id_check_delivery |
| `aion.booking_summary_payment_deduct_file` | TABLE | 0 | 5 | id_file |
| `aion.booking_summary_payment_deduct` | TABLE | 0 | 6 | id_deduct |
| `aion.buyback_iphone` | TABLE | 0 | 5 | id_privilege |
| `aion.car_check_delivery` | TABLE | 0 | 18 | id_car_delivery |
| `aion.cars_colors_image` | TABLE | 0 | 5 | id_image |
| `aion.car_delivery` | TABLE | 0 | 20 | id_delivery |
| `aion.cars_series_question` | TABLE | 0 | 6 | id_series_quest |
| `aion.cars_series_match` | TABLE | 0 | 4 | id_series_match |
| `aion.chat_page` | TABLE | 0 | 7 | id_page |
| `aion.chat_folder_answer` | TABLE | 0 | 7 | id_answer |
| `aion.chat_folder` | TABLE | 0 | 8 | id_folder |
| `aion.chat_room_tag` | TABLE | 0 | 5 | id_tag |
| `aion.banner_content` | TABLE | 0 | 7 | id_banner |
| `aion.answer_master_bytask` | TABLE | 0 | 8 | id_answer |
| `aion.booking_bcls_log` | TABLE | 0 | 11 | id_log |
| `aion.org_checkstock` | TABLE | 0 | 6 | id_org_checkstock |
| `aion.red_label` | TABLE | 0 | 11 | id_lable |
| `aion.echo_position` | TABLE | 0 | 5 | id_position |
| `aion.echo_user` | TABLE | 0 | 8 | id_doing |
| `aion.echo_image` | TABLE | 0 | 8 | id_image |
| `aion.echo` | TABLE | 0 | 11 | id_echo |
| `aion.document_log_appove` | TABLE | 0 | 5 | id_doc_log |
| `aion.document_gift_other` | TABLE | 0 | 6 | id_doc |
| `aion.document_gift_delivery` | TABLE | 0 | 5 | id_doc_gift |
| `aion.echo_choice` | TABLE | 0 | 6 | id_choice |
| `aion.echo_company` | TABLE | 0 | 5 | id_company |
| `aion.echo_exam` | TABLE | 0 | 7 | id_exam |
| `aion.gift_summary_prime` | TABLE | 0 | 4 | id_prime |
| `aion.file_docs_summary_sales` | TABLE | 0 | 5 | id_file |
| `aion.echo_user_choice` | TABLE | 0 | 3 | id_exam |
| `aion.log_approve_sale` | TABLE | 0 | 7 | id_log |
| `aion.log_red_label_match_car` | TABLE | 0 | 6 | id |
| `aion.location_match_car` | TABLE | 0 | 3 | id_match |
| `aion.task_user` | TABLE | 0 | 8 | id_task_user |
| `aion.stock_mis` | TABLE | 0 | 8 | id_stock |
| `aion.task_checkstock` | TABLE | 0 | 10 | id_task |
| `aion.stock_lot` | TABLE | 0 | 14 | id_stock |
| `aion.stock_car_status_request` | TABLE | 0 | 12 | id_request |
| `aion.red_tag` | TABLE | 0 | 5 | id_tag |
| `aion.sale_remark` | TABLE | 0 | 6 | id_sale_remark |
| `aion.red_label_match_car` | TABLE | 0 | 18 | id |
| `aion.taxi_link_data` | TABLE | 0 | 5 | id_taxi_link_data |
| `aion.type_category_question` | TABLE | 0 | 6 | id_type_category |
| `aion.type_question` | TABLE | 0 | 6 | id_type_category |

[[DB Catalog]] · [[GI Core - Query Guide]] · [[GI Core - Lookups]]
