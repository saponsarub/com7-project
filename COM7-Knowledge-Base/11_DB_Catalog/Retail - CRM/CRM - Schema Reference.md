# CRM - Schema Reference

> **สร้างอัตโนมัติ** จาก `_data/` ในโฟลเดอร์นี้ · snapshot 2026-11-18 · profile 2026-11-18
> สร้างใหม่: `python scripts/dbdoc/catalog.py --db crm` → `profile.py --db crm` → `render_md.py` · **วิธี query / join / ข้อควรระวัง → [[CRM - Query Guide]]**

| | |
|---|---|
| ฐาน | CRM · 7Club (Aurora MySQL) |
| Engine | mysql · 8.0.42 |
| เข้าถึง | `scripts/db.py` profile `crm` · database `crm_pool_prod` |
| ขนาด | 14 ตาราง · 1 view · 264 คอลัมน์ · 0 FK · แถวรวม ~103,577,228 |
| Profile | 10 ตารางสำคัญ (ตัวอย่างแถวล่าสุด ≤ 20,000) · lookup 0 ตาราง → [[CRM - Lookups]] |

**อ่านตารางคอลัมน์**: `null%` = % แถวในตัวอย่างที่ว่าง (NULL / '') · `distinct` = ค่าไม่ซ้ำในตัวอย่าง · ค่า = ค่าที่พบบ่อย (รหัส/สถานะ) หรือช่วง min → max หรือรูปแบบ (mobile / id13 / email / thai / masked = % ของค่าที่ไม่ว่าง) · 🔒 = ข้อมูลส่วนบุคคล (ไม่เก็บค่า)

## ตารางสำคัญ

### `crm_pool_prod.customer_master`

แถว ~20,103,172 · PK `id` · ตัวอย่าง 20,000 แถว (latest by id)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id` 🔑 | bigint unsigned | 0 | 20,000 | 21445496 → 21465545 |
| `uuid` | char(36) | 0 | 20,000 | len ~36 |
| `first_name` 🔒 | varchar(100) | 0 | 11,832 | thai 88% · len ~7 |
| `last_name` 🔒 | varchar(100) | 0 | 17,165 | thai 87% · len ~8 |
| `email` 🔒 | varchar(100) | 6 | 18,532 | email 100% · len ~22 |
| `phone` 🔒 | varchar(50) | 1 | 19,692 | mobile 98% · digits_only 100% · len ~10 |
| `birth_date` 🔒 | datetime | 13 | 9,929 |  |
| `age` | int | 86 | 6 | 0.0 (100%) / 43.0 (0%) / 52.0 (0%) / 46.0 (0%) / 19.0 (0%) / 22.0 (0%) |
| `consent_personal` | int | 0 | 2 | 1 (87%) / 0 (13%) |
| `consent_product` | int | 0 | 2 | 1 (87%) / 0 (13%) |
| `consent_promotion` | int | 0 | 2 | 1 (77%) / 0 (23%) |
| `created_at` | timestamp | – | – | (ไม่ได้ profile) |
| `updated_at` | timestamp | – | – | (ไม่ได้ profile) |
| `amount_yearly` | decimal(12,2) | 0 | 1 | 0.0 (100%) |
| `period_yearly_at` | timestamp | – | – | (ไม่ได้ profile) |
| `amount_6months` | decimal(12,2) | 0 | 1 | 0.0 (100%) |
| `period_6months_at` | timestamp | – | – | (ไม่ได้ profile) |
| `amount_3months` | decimal(12,2) | 0 | 1 | 0.0 (100%) |
| `period_3months_at` | timestamp | – | – | (ไม่ได้ profile) |
| `amount_monthly` | decimal(12,2) | 0 | 1 | 0.0 (100%) |
| `period_monthly_at` | timestamp | – | – | (ไม่ได้ profile) |
| `gender` | varchar(10) | 100 | 0 |  |
| `is_member` | tinyint(1) | 13 | 1 | 1.0 (100%) |
| `bnn` | tinyint(1) | 50 | 1 | 1.0 (100%) |
| `studio7` | tinyint(1) | 75 | 1 | 1.0 (100%) |
| `education` | tinyint(1) | 100 | 0 |  |
| `caseclub` | tinyint(1) | 99 | 1 | 1.0 (100%) |
| `tire` | varchar(255) | 100 | 0 |  |
| `type_online` | tinyint(1) | 95 | 1 | 1.0 (100%) |
| `type_offline` | tinyint(1) | 18 | 1 | 1.0 (100%) |
| `is_active` | tinyint(1) | 0 | 1 | 1 (100%) |
| `is_email_verify` 🔒 | tinyint(1) | 100 | 0 |  |
| `first_register_at` | timestamp | – | – | (ไม่ได้ profile) |
| `is_staff` | tinyint(1) | 0 | 2 | 0 (100%) / 1 (0%) |

### `crm_pool_prod.members`

แถว ~8,591,908 · PK `id` · ตัวอย่าง 20,000 แถว (latest by id)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id` 🔑 | bigint unsigned | 0 | 20,000 | 13507471 → 13527526 |
| `customer_master_id` | bigint unsigned | 0 | 20,000 | 716 → 21465545 |
| `type` | varchar(20) | 0 | 1 | person (100%) |
| `title` | varchar(50) | 92 | 3 | นางสาว (52%) / นาย (41%) / นาง (7%) |
| `first_name` 🔒 | varchar(100) | 0 | 11,034 | thai 89% · len ~7 |
| `last_name` 🔒 | varchar(100) | 0 | 17,390 | thai 89% · len ~8 |
| `gender` | varchar(20) | 64 | 2 | female (58%) / male (42%) |
| `birth_date` 🔒 | date | 0 | 10,701 | len ~10 |
| `district` | varchar(100) | 51 | 890 | thai 100% · len ~9 |
| `subdistrict` | varchar(100) | 51 | 3,389 | thai 100% · len ~7 |
| `province` | varchar(100) | 51 | 77 | thai 100% · len ~8 |
| `phone` 🔒 | varchar(50) | 0 | 20,000 | mobile 100% · digits_only 100% · len ~10 |
| `email` 🔒 | varchar(50) | 0 | 19,944 | email 100% · len ~22 |
| `store_id` | varchar(50) | 0 | 143 | digits_only 100% · len ~2 |
| `itec_cuscode` 🔒 | varchar(50) | 0 | 20,000 | len ~13 |
| `itec_sended_at` | timestamp | – | – | (ไม่ได้ profile) |
| `update_itec` | datetime | 0 | 18,844 | 2026-11-13 08:13:17 → 2026-11-18 04:27:45 |
| `verified_type` | varchar(10) | 0 | 2 | sms (90%) / both (10%) |
| `verified_at` | timestamp | – | – | (ไม่ได้ profile) |
| `pdpa_consents` | json | 0 | 4 | len ~186 |
| `created_at` | timestamp | – | – | (ไม่ได้ profile) |
| `updated_at` | timestamp | – | – | (ไม่ได้ profile) |
| `career_group` | varchar(40) | 66 | 6 | EN-2 (34%) / 2L (33%) / EN-1 (11%) / E4 (9%) / EN-3 (7%) / EN (7%) |
| `career_name` 🔒 | varchar(99) | 100 | 0 |  |
| `client` | varchar(50) | 0 | 3 | liff (70%) / portal (30%) / stu (0%) |
| `member_id` 🔒 | varchar(255) | 0 | 20,000 | len ~13 |
| `is_student` | tinyint(1) | 0 | 2 | 0 (95%) / 1 (5%) |
| `utm_source` | varchar(255) | 94 | 19 | bnn_store (75%) / brand_store (6%) / line (4%) / sms_segment (3%) / offline_bnn-qr (3%) / facebook (2%) / bnn… |
| `utm_medium` | varchar(255) | 94 | 8 | qr_code_A4 (83%) / referral (6%) / line_richmsg (4%) / sms (3%) / website (2%) / paid (2%) / social-media_con… |
| `utm_campaign` | varchar(255) | 94 | 177 | len ~32 |

### `crm_pool_prod.member_auth`

แถว ~1,782,556 · PK `id` · ตัวอย่าง 20,000 แถว (latest by id)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id` 🔑 | bigint unsigned | 0 | 20,000 | 2045517 → 2065645 |
| `identity_no` 🔒 | varchar(255) | 91 | 1,658 | id13 91% · digits_only 92% · len ~12 |
| `email` 🔒 | varchar(255) | 0 | 19,946 | email 100% · len ~22 |
| `phone` 🔒 | varchar(255) | 0 | 20,000 | mobile 100% · digits_only 100% · len ~10 |
| `member_id` 🔒 | int | 0 | 20,000 | 1251 → 13527526 |
| `created_at` | timestamp | – | – | (ไม่ได้ profile) |

### `crm_pool_prod.customers_order_ingestion`

แถว ~11,996,313 · PK `id` · ตัวอย่าง 20,000 แถว (latest by id)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id` 🔑 | bigint unsigned | 0 | 20,000 | 95503139 → 95737268 |
| `order_ref` | varchar(255) | 0 | 20,000 | id13 27% · len ~16 |
| `doc_ref` | varchar(255) | 0 | 20,000 | id13 30% · len ~16 |
| `inv_ref` | varchar(255) | 0 | 14,246 | id13 22% · len ~12 |
| `crm_customer_master_id` | varchar(255) | 0 | 15,643 | digits_only 100% · len ~8 |
| `channel` | varchar(255) | 0 | 3 | OFFLINE (96%) / ONLINE (3%) / MKP (1%) |
| `storefront` | varchar(255) | 0 | 20 | BNN (53%) / STU (31%) / iCare (6%) / Brand Shop (3%) / Franchise (3%) / Online (1%) / EDU (1%) / SHP-BNN (1%) |
| `order_date` | timestamp | – | – | (ไม่ได้ profile) |
| `purchase_date` | timestamp | – | – | (ไม่ได้ profile) |
| `is_com7_staff` | varchar(255) | 100 | 0 |  |
| `shipment_type` | varchar(255) | 0 | 1 |  (100%) |
| `online_shipment_type` | varchar(255) | 0 | 1 |  (100%) |
| `payment_method` | varchar(255) | 0 | 1 |  (100%) |
| `payment_agent` | varchar(255) | 0 | 1 |  (100%) |
| `installment_bank` | varchar(255) | 100 | 0 |  |
| `installment_period` | varchar(255) | 100 | 0 |  |
| `installment_rate` | varchar(255) | 100 | 0 |  |
| `branch_id` | varchar(255) | 0 | 1,157 | digits_only 100% · len ~3 |
| `branch_name` 🔒 | varchar(255) | 0 | 1,157 | len ~34 |
| `branch_province` | varchar(255) | 0 | 78 | len ~10 |
| `shipping_cost` | decimal(10,2) | 100 | 0 |  |
| `shipping_discount` | decimal(10,2) | 100 | 0 |  |
| `shipping_fee` | decimal(10,2) | 100 | 0 |  |
| `total_without_discount` | decimal(10,2) | 0 | 4,629 | 0.0 → 1580000.0 |
| `total_with_discount` | decimal(10,2) | 0 | 4,422 | 0.0 → 1580000.0 |
| `total_discount` | decimal(10,2) | 0 | 1,381 | 0.0 → 31769.0 |
| `promotion_type` | varchar(255) | 100 | 0 |  |
| `promotion_id` | varchar(255) | 100 | 0 |  |
| `promotion_code_name` 🔒 | varchar(255) | 100 | 0 |  |
| `shipping_address` 🔒 | text | 100 | 0 |  |
| `billing_address` 🔒 | text | 100 | 0 |  |
| `is_franchise` | varchar(255) | 0 | 1 | No (100%) |
| `is_etax` | varchar(255) | 0 | 2 | No (85%) / Yes (15%) |
| `utm_source` | varchar(255) | 100 | 0 |  |
| `utm_medium` | varchar(255) | 100 | 0 |  |
| `utm_campaign` | varchar(255) | 100 | 0 |  |
| `is_preorder` | varchar(255) | 0 | 2 | No (99%) / Yes (1%) |
| `is_partial` | varchar(255) | 0 | 1 | No (100%) |
| `partial_payment_method` | varchar(255) | 100 | 0 |  |
| `partial_payment_agent` | varchar(255) | 100 | 0 |  |
| `created_at` | timestamp | – | – | (ไม่ได้ profile) |
| `updated_at` | timestamp | – | – | (ไม่ได้ profile) |
| `itec_stamp` | timestamp | – | – | (ไม่ได้ profile) |
| `is_ready_to_sync` | tinyint(1) | 0 | 1 | 1 (100%) |
| `is_synced` | tinyint(1) | 0 | 1 | 1 (100%) |
| `payment_itec_id` | varchar(255) | 0 | 1,467 | id13 93% · len ~14 |
| `comment` 🔒 | longtext | 0 | 7,486 | mobile 5% · digits_only 9% · thai 13% · len ~13 |
| `sell_id` | varchar(255) | 0 | 18,735 | digits_only 100% · len ~5 |
| `is_7club_member` | varchar(255) | 0 | 2 | Yes (75%) / No (25%) |
| `external_id` | varchar(255) | 0 | 15,664 | len ~12 |

### `crm_pool_prod.customers_order_items_ingestion`

แถว ~36,086,829 · PK `id` · ตัวอย่าง 20,000 แถว (latest by id)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id` 🔑 | bigint unsigned | 0 | 20,000 | 320125145 → 320382323 |
| `order_ref` | varchar(255) | 0 | 5,690 | id13 28% · len ~16 |
| `sku` | varchar(255) | 0 | 2,394 | id13 41% · digits_only 61% · len ~12 |
| `product_name` 🔒 | varchar(255) | 0 | 2,390 | thai 36% · len ~46 |
| `product_type` | varchar(255) | 0 | 4 | Normal (50%) / Freebie (50%) / Preorder (0%) /  (0%) |
| `qty` | varchar(255) | 0 | 9 | 1 (99%) / 2 (1%) / 3 (0%) / 5 (0%) / 6 (0%) / 4 (0%) / 7 (0%) / 50 (0%) |
| `srp_price` | decimal(10,2) | 0 | 558 | 0.0 → 144900.0 |
| `min_price` | decimal(10,2) | 0 | 558 | 0.0 → 144900.0 |
| `flash_sale_price` | decimal(10,2) | 0 | 1 | 0.0 (100%) |
| `student_price` | decimal(10,2) | 0 | 1 | 0.0 (100%) |
| `product_selling_price` | decimal(10,2) | 0 | 2,159 | -0.02 → 144900.0 |
| `product_discount` | decimal(10,2) | 0 | 1,595 | -517.69 → 19520.41 |
| `category_id` | varchar(255) | 0 | 71 | digits_only 100% · len ~2 |
| `category` | varchar(255) | 0 | 71 | len ~15 |
| `sub_category` | varchar(255) | 0 | 274 | thai 18% · len ~14 |
| `brand` | varchar(255) | 0 | 166 | len ~6 |
| `model` | varchar(255) | 24 | 1,301 | thai 22% · len ~17 |

### `crm_pool_prod.order_payment_info`

แถว ~10,707,083 · PK `id` · ตัวอย่าง 20,000 แถว (latest by id)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id` 🔑 | bigint unsigned | 0 | 20,000 | 45423723 → 45495111 |
| `sell_branch_id` | varchar(255) | 0 | 17,160 | len ~10 |
| `sell_id` | varchar(255) | 0 | 16,309 | digits_only 100% · len ~5 |
| `branch_id` | varchar(255) | 0 | 1,225 | digits_only 100% · len ~3 |
| `sid` | varchar(255) | 0 | 13,831 | digits_only 100% · len ~4 |
| `account_id` | varchar(255) | 0 | 5 | 1 (63%) / 0 (25%) / 5 (7%) / 9 (4%) / 3 (2%) |
| `amount` | decimal(10,2) | 0 | 4,439 | 0.0 → 1580000.0 |
| `payment_title` | varchar(255) | 0 | 5 | บัตรเครดิต (63%) / เงินสด (25%) / ใบมัดจำ (7%) / คูปอง (4%) / โอนเงิน (2%) |
| `payment_info1` | varchar(255) | 0 | 16,251 | thai 100% · len ~74 |
| `payment_info2` | varchar(255) | 0 | 132 | len ~4 |
| `created_at` | timestamp | – | – | (ไม่ได้ profile) |
| `updated_at` | timestamp | – | – | (ไม่ได้ profile) |

### `crm_pool_prod.customers_voucher`

แถว ~7,377,268 · PK `id` · ตัวอย่าง 20,000 แถว (latest by id)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id` 🔑 | bigint unsigned | 0 | 20,000 | 126039714 → 127729677 |
| `member_id` 🔒 | varchar(255) | 0 | 10,509 | len ~13 |
| `external_id` | varchar(255) | 0 | 10,509 | len ~11 |
| `crm_member_id` 🔒 | bigint unsigned | 0 | 10,509 | 1435 → 13524037 |
| `crm_customer_master_id` | bigint unsigned | 0 | 10,509 | 16 → 21461505 |
| `campaign_id` | int | 0 | 33 | 3 → 164 |
| `campaign_name` 🔒 | varchar(255) | 0 | 33 | thai 88% · len ~70 |
| `serial` 🔒 | varchar(255) | 0 | 20,000 | digits_only 100% · len ~20 |
| `code_type` | varchar(255) | 0 | 33 | len ~29 |
| `receive_date` | datetime | 0 | 8,965 | 2025-09-01 17:26:56 → 2026-11-17 06:45:34 |
| `is_used` | int | 0 | 2 | 0 (90%) / 1 (10%) |
| `is_cancel` | int | 0 | 2 | 0 (100%) / 1 (0%) |
| `expired_at` | datetime | 0 | 48 | 2025-09-16 06:59:59 → 2026-12-31 23:59:59 |
| `created_at` | timestamp | – | – | (ไม่ได้ profile) |
| `updated_at` | timestamp | – | – | (ไม่ได้ profile) |

### `crm_pool_prod.member_line_accounts`

แถว ~448,033 · PK `id` · ตัวอย่าง 20,000 แถว (latest by id)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id` 🔑 | bigint unsigned | 0 | 20,000 | 444518 → 464681 |
| `member_auth_id` | bigint unsigned | 0 | 20,000 | 1767 → 2065645 |
| `channel` | varchar(255) | 0 | 1 | 7club (100%) |
| `line_uid` | varchar(255) | 0 | 20,000 | len ~33 |
| `created_at` | timestamp | – | – | (ไม่ได้ profile) |
| `updated_at` | timestamp | – | – | (ไม่ได้ profile) |

### `crm_pool_prod.customers_non_sales`

แถว ~10,146 · PK `–` · ตัวอย่าง 12,360 แถว (whole table)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `bu` | varchar(255) | 0 | 2 | STU (78%) / BNN (22%) |
| `custom_event` | varchar(255) | 0 | 6 | lead_preorder_ipad (36%) / lead_preorder_mac (33%) / workshop_stu (22%) / lead_smartphone (8%) / workshop_edu… |
| `customer_master_id` | int | 0 | 7,112 | 66.0 → 21243181.0 |
| `member_id` 🔒 | int | 43 | 3,935 | 14.0 → 13323338.0 |
| `attributes` | json | 0 | 6,897 | thai 100% · len ~516 |
| `dob` 🔒 | date | 99 | 78 | len ~10 |
| `consent` | varchar(255) | 0 | 2 | FULL (84%) / NO (16%) |
| `created_at` | timestamp | – | – | (ไม่ได้ profile) |
| `updated_at` | timestamp | – | – | (ไม่ได้ profile) |

### `crm_pool_prod.customers_order_mkp`

แถว ~1,251 · PK `id` · ตัวอย่าง 1,259 แถว (latest by id)

| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |
|---|---|--:|--:|---|
| `id` 🔑 | bigint unsigned | 0 | 1,259 | 1 → 42596 |
| `order_ref` | varchar(255) | 0 | 1,259 | len ~21 |
| `member_id` 🔒 | varchar(255) | 0 | 756 | len ~13 |
| `external_id` | varchar(255) | 0 | 756 | len ~11 |
| `buyer_id` | bigint unsigned | 0 | 769 | 83354 → 7494027873503446249 |
| `channel_name` 🔒 | varchar(255) | 0 | 3 | len ~6 |
| `bill_id` | varchar(255) | 0 | 1,259 | digits_only 22% · len ~14 |
| `doc_ref` | varchar(255) | 0 | 1,259 | digits_only 22% · len ~14 |
| `inv_ref` | varchar(255) | 0 | 1 |  (100%) |
| `channel` | varchar(255) | 0 | 1 | MKP (100%) |
| `storefront` | varchar(255) | 0 | 3 | SHOPEE (78%) / LAZADA (21%) / TIKTOK (0%) |
| `order_date` | timestamp | – | – | (ไม่ได้ profile) |
| `purchase_date` | timestamp | – | – | (ไม่ได้ profile) |
| `total_without_discount` | decimal(10,2) | 0 | 391 | 79.0 → 103490.0 |
| `total_with_discount` | decimal(10,2) | 0 | 986 | 41.0 → 84495.0 |
| `total_discount` | decimal(10,2) | 0 | 838 | 0.0 → 19000.0 |
| `comment` 🔒 | longtext | 100 | 0 |  |
| `is_7club_member` | varchar(255) | 0 | 1 | Yes (100%) |
| `active` | tinyint(1) | 0 | 1 | 1 (100%) |
| `is_ready_to_sync` | tinyint(1) | 0 | 1 | 1 (100%) |
| `is_synced` | tinyint(1) | 0 | 1 | 0 (100%) |
| `synced_at` | timestamp | – | – | (ไม่ได้ profile) |
| `created_at` | timestamp | – | – | (ไม่ได้ profile) |
| `updated_at` | timestamp | – | – | (ไม่ได้ profile) |

## ตารางทั้งหมด (เรียงตามจำนวนแถว)

ตารางที่ไม่ได้ profile ดูคอลัมน์ได้ที่ `_data/columns.csv` · index ที่ `_data/indexes.csv` · ชื่อขึ้นต้น backup / tmp / test / log มักเป็นของชั่วคราว

| ตาราง | ชนิด | แถว | คอลัมน์ | PK |
|---|---|--:|--:|---|
| `crm_pool_prod.customers_order_items_ingestion` | TABLE | 36,086,829 | 17 | id |
| `crm_pool_prod.customer_master` | TABLE | 20,103,172 | 34 | id |
| `crm_pool_prod.customers_order_ingestion` | TABLE | 11,996,313 | 50 | id |
| `crm_pool_prod.order_payment_info` | TABLE | 10,707,083 | 12 | id |
| `crm_pool_prod.members` | TABLE | 8,591,908 | 30 | id |
| `crm_pool_prod.customers_voucher` | TABLE | 7,377,268 | 15 | id |
| `crm_pool_prod.data_migration_crm_data` | TABLE | 3,158,088 | 16 | reference_id |
| `crm_pool_prod.data_migration_customers` | TABLE | 3,144,337 | 10 |  |
| `crm_pool_prod.member_auth` | TABLE | 1,782,556 | 6 | id |
| `crm_pool_prod.member_line_accounts` | TABLE | 448,033 | 6 | id |
| `crm_pool_prod.member_backup_register` | TABLE | 169,022 | 4 |  |
| `crm_pool_prod.customers_non_sales` | TABLE | 10,146 | 9 |  |
| `crm_pool_prod.customers_order_mkp` | TABLE | 1,251 | 24 | id |
| `crm_pool_prod.customers_order_items_mkp` | TABLE | 1,222 | 12 | id |
| `crm_pool_prod.view_customers_ingestion` | VIEW | – | 19 |  |

[[DB Catalog]] · [[CRM - Query Guide]] · [[CRM - Lookups]]
