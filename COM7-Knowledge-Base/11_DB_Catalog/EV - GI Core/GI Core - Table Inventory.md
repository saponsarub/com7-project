# GI Core - Table Inventory

ตารางทั้งหมดของฐาน `aion` (GI Core) **222 ตาราง · 1,190,183 แถว** — นับจริงด้วย `COUNT(*)` วันที่ **2026-11-18** (`scripts/evgi/verify_gicore.py` → `_out/exact_counts.csv`)
ภาพรวม · เส้นทางลูกค้า · คุณภาพข้อมูล → [[GI Core Overview]]

- 🆕 = มีในฐานแต่**ไม่มี**ใน `schema.prisma` (ไฟล์ ส.ค. 2026) — 57 ตาราง (รวม `_prisma_migrations`) · ตารางเดียวที่ไฟล์มีแต่ฐานไม่มี: `location_account`
- จัดกลุ่มจากชื่อตาราง `[อนุมาน]` · คอลัมน์ทั้งหมดอยู่ที่ `scripts/evgi/_out/columns.csv` · FK ที่ `fks.csv`

| กลุ่ม | ตาราง | แถว | ว่าง | 🆕 |
|---|--:|--:|--:|--:|
| ลูกค้า · lead · ติดตาม | 9 | 499,691 | 1 | 0 |
| ทดลองขับ | 5 | 94,468 | 0 | 0 |
| จอง · สัญญา · ชำระเงิน | 47 | 179,321 | 14 | 14 |
| ของแถม | 6 | 101,808 | 0 | 1 |
| แท็กซี่ EV7 · Grab · LINE MAN | 43 | 263,804 | 1 | 11 |
| สั่งรถ · รับรถเข้า (GR) | 15 | 3,066 | 0 | 15 |
| รถ · สินค้า · สต็อก · ป้ายแดง | 24 | 6,870 | 11 | 6 |
| ตรวจรถ · PDI · ส่งมอบ | 29 | 25 | 27 | 0 |
| CRM case | 6 | 715 | 0 | 0 |
| แชท | 8 | 170 | 3 | 0 |
| ข่าว · คอนเทนต์ · แบบทดสอบ | 17 | 3,106 | 10 | 8 |
| ผู้ใช้ · บริษัท · สาขา | 6 | 6,058 | 0 | 1 |
| ภูมิศาสตร์ | 4 | 8,497 | 0 | 0 |
| ระบบ · อื่นๆ | 3 | 22,584 | 1 | 1 |
| **รวม** | **222** | **1,190,183** | **68** | **57** |

## ลูกค้า · lead · ติดตาม

9 ตาราง · 499,691 แถว

| ตาราง | แถว | คอลัมน์ |
|---|--:|--:|
| `follow_lead` | 239,207 | 8 |
| `customers` | 88,078 | 16 |
| `interesting` | 80,500 | 13 |
| `lead` | 75,967 | 5 |
| `customer_identify` | 5,845 | 5 |
| `otp` | 5,480 | 5 |
| `admin_follow_lead` | 2,984 | 8 |
| `admin_lead` | 1,630 | 7 |
| `sale_remark` | 0 | 6 |

## ทดลองขับ

5 ตาราง · 94,468 แถว

| ตาราง | แถว | คอลัมน์ |
|---|--:|--:|
| `testdrive_before_image` | 52,061 | 5 |
| `testdrive` | 22,536 | 10 |
| `testdrive_before` | 15,109 | 7 |
| `testdrive_after_image` | 4,127 | 5 |
| `testdrive_after` | 635 | 5 |

## จอง · สัญญา · ชำระเงิน

47 ตาราง · 179,321 แถว

| ตาราง | แถว | คอลัมน์ |
|---|--:|--:|
| `booking_gift` | 129,087 | 4 |
| `booking_slip` | 13,824 | 14 |
| `booking` | 13,630 | 35 |
| `booking_contract` | 5,658 | 28 |
| `booking_summary_extends` | 2,504 | 9 |
| `booking_summary_document` | 2,437 | 11 |
| `booking_summary_gift_list` | 1,607 | 4 |
| `booking_gift_reserve` 🆕 | 1,533 | 13 |
| `booking_summary_gift` | 1,473 | 7 |
| `payment_gac` 🆕 | 1,176 | 4 |
| `booking_summary_approve` | 956 | 10 |
| `booking_match_log` | 842 | 6 |
| `image_slip_event` | 820 | 5 |
| `slip_event` | 807 | 4 |
| `booking_match_car_history` | 566 | 5 |
| `booking_match_car` | 566 | 29 |
| `booking_identity_card` 🆕 | 455 | 5 |
| `booking_document` | 414 | 8 |
| `account` | 252 | 5 |
| `booking_summary_payment` 🆕 | 150 | 17 |
| `qr_payment_transaction` 🆕 | 135 | 19 |
| `booking_summary_car_image` 🆕 | 106 | 8 |
| `ttb_notification_log` 🆕 | 90 | 15 |
| `booking_gift_reserve_document` 🆕 | 74 | 7 |
| `matchDiscountAndSeries` | 42 | 4 |
| `booking_cancel` | 32 | 12 |
| `discounts` | 26 | 9 |
| `booking_delivery_image` | 22 | 7 |
| `booking_delivery` | 11 | 17 |
| `booking_cancel_document` | 9 | 8 |
| `mail_event` | 7 | 15 |
| `booking_summary_customer` 🆕 | 6 | 14 |
| `booking_cancel_approve` | 4 | 8 |
| `booking_bcls_log` | 0 | 11 |
| `booking_fix_log` 🆕 | 0 | 7 |
| `booking_gift_other` | 0 | 6 |
| `booking_summary_payment_deduct` 🆕 | 0 | 6 |
| `booking_receipt_gac` 🆕 | 0 | 5 |
| `booking_mis_document` 🆕 | 0 | 6 |
| `gift_summary_prime` | 0 | 4 |
| `file_docs_summary_sales` | 0 | 5 |
| `document_log_appove` | 0 | 5 |
| `docs_summary_sales` | 0 | 6 |
| `check_summary_extends` | 0 | 8 |
| `check_summary_approve` | 0 | 7 |
| `booking_summary_payment_deduct_file` 🆕 | 0 | 5 |
| `log_approve_sale` | 0 | 7 |

## ของแถม

6 ตาราง · 101,808 แถว

| ตาราง | แถว | คอลัมน์ |
|---|--:|--:|
| `gift_list_company` | 91,432 | 5 |
| `gift_list` | 9,321 | 7 |
| `gift_stock` 🆕 | 671 | 7 |
| `matchGiftAndSeries` | 224 | 4 |
| `gift_list_car` | 126 | 5 |
| `gift` | 34 | 8 |

## แท็กซี่ EV7 · Grab · LINE MAN

43 ตาราง · 263,804 แถว

| ตาราง | แถว | คอลัมน์ |
|---|--:|--:|
| `taxi_document` | 65,084 | 7 |
| `taxi_log` | 64,802 | 9 |
| `taxi_follow_fleet` | 47,514 | 7 |
| `taxi` | 20,257 | 84 |
| `taxi_checklist` | 8,481 | 4 |
| `taxi_document_lineman` | 7,479 | 7 |
| `taxi_checklist_lineman` | 6,305 | 4 |
| `taxi_follow` | 5,752 | 7 |
| `taxi_signature` | 5,463 | 8 |
| `taxi_lineman_log_api_icare` | 4,327 | 5 |
| `taxi_document_grab` | 3,758 | 7 |
| `taxi_follow_ufund` | 3,714 | 6 |
| `taxi_checklist_match_car_lineman` 🆕 | 3,339 | 4 |
| `taxi_checklist_grab` | 2,543 | 4 |
| `taxi_lineman` | 2,388 | 33 |
| `taxi_checklist_match_car` 🆕 | 2,127 | 4 |
| `taxi_log_api_grab` 🆕 | 2,028 | 6 |
| `taxi_recommend` | 1,762 | 6 |
| `taxi_checklist_match_car_grab` 🆕 | 1,284 | 4 |
| `taxi_log_api_payment` 🆕 | 1,243 | 6 |
| `taxi_grab` | 946 | 31 |
| `taxi_signature_grab` | 742 | 8 |
| `taxi_log_api_icare` | 508 | 5 |
| `taxi_signature_campaign` 🆕 | 450 | 8 |
| `taxi_signature_lineman` | 442 | 8 |
| `taxi_service` 🆕 | 261 | 11 |
| `taxi_guarantor` | 231 | 19 |
| `taxi_guarantor_identify` | 231 | 6 |
| `taxi_service_document` 🆕 | 213 | 7 |
| `taxi_preset` | 34 | 7 |
| `taxi_auto_assign` | 19 | 5 |
| `taxi_remark` | 13 | 4 |
| `taxi_campaign_series` 🆕 | 12 | 4 |
| `taxi_blacklist` | 10 | 6 |
| `cars_series_rent` | 8 | 6 |
| `taxi_promotion_series` | 8 | 4 |
| `taxi_promotion` | 7 | 7 |
| `car_rent_grab` | 6 | 8 |
| `taxi_campaign` 🆕 | 4 | 14 |
| `taxi_sign` | 4 | 6 |
| `taxi_insurance` 🆕 | 3 | 9 |
| `taxi_link` | 2 | 7 |
| `taxi_link_data` | 0 | 5 |

## สั่งรถ · รับรถเข้า (GR)

15 ตาราง · 3,066 แถว

| ตาราง | แถว | คอลัมน์ |
|---|--:|--:|
| `gr_car_order_log` 🆕 | 572 | 8 |
| `gr_car_order_car` 🆕 | 569 | 18 |
| `gr_car_order_po` 🆕 | 560 | 26 |
| `gr_car_floorplan_hold` 🆕 | 531 | 8 |
| `gr_car_order_branch` 🆕 | 284 | 12 |
| `gr_car_order_item` 🆕 | 284 | 11 |
| `gr_car_rpa_callback` 🆕 | 102 | 5 |
| `gr_car_order` 🆕 | 75 | 21 |
| `gr_car_floorplan` 🆕 | 44 | 7 |
| `gr_car_receive_photo` 🆕 | 16 | 4 |
| `gr_car_vendor` 🆕 | 12 | 6 |
| `gr_car_receive_doc` 🆕 | 6 | 7 |
| `gr_car_sequence` 🆕 | 5 | 4 |
| `gr_car_receive_inspect` 🆕 | 4 | 10 |
| `gr_car_receive_defect_photo` 🆕 | 2 | 3 |

## รถ · สินค้า · สต็อก · ป้ายแดง

24 ตาราง · 6,870 แถว

| ตาราง | แถว | คอลัมน์ |
|---|--:|--:|
| `cars_colors_stock` | 3,343 | 16 |
| `car_company` | 2,544 | 5 |
| `cars_colors` | 660 | 16 |
| `stock` | 74 | 6 |
| `product_color_history` 🆕 | 71 | 7 |
| `product_color` 🆕 | 56 | 10 |
| `stock_serial` | 36 | 8 |
| `colors_manage` | 29 | 6 |
| `cars_series` | 20 | 14 |
| `import_car` | 14 | 7 |
| `product_lot` 🆕 | 8 | 6 |
| `cars_models` | 8 | 5 |
| `product` 🆕 | 7 | 7 |
| `cars_series_question` | 0 | 6 |
| `cars_colors_image` | 0 | 5 |
| `cars_series_match` 🆕 | 0 | 4 |
| `location_match_car` | 0 | 3 |
| `log_red_label_match_car` | 0 | 6 |
| `red_label_match_car` | 0 | 18 |
| `red_label` | 0 | 11 |
| `red_tag` | 0 | 5 |
| `stock_car_status_request` 🆕 | 0 | 12 |
| `stock_lot` | 0 | 14 |
| `stock_mis` | 0 | 8 |

## ตรวจรถ · PDI · ส่งมอบ

29 ตาราง · 25 แถว

| ตาราง | แถว | คอลัมน์ |
|---|--:|--:|
| `question` | 18 | 9 |
| `category_question` | 7 | 5 |
| `answer_check_delivery` | 0 | 6 |
| `car_check_delivery` | 0 | 18 |
| `answer_master_bytask` | 0 | 8 |
| `check_delivery` | 0 | 5 |
| `check_gift_delivery` | 0 | 6 |
| `detail_accessory_delivery` | 0 | 6 |
| `detail_answer_bytask` | 0 | 9 |
| `detail_answer_delivery` | 0 | 10 |
| `detail_answer_delivery_aion` | 0 | 10 |
| `detail_car_image` | 0 | 6 |
| `car_delivery` | 0 | 20 |
| `detail_gift_delivery` | 0 | 6 |
| `document_answer_bytask` | 0 | 5 |
| `document_check_delivery` | 0 | 5 |
| `document_check_accessory` | 0 | 5 |
| `document_check_pdi` | 0 | 7 |
| `document_checkstock` | 0 | 5 |
| `document_delivery` | 0 | 7 |
| `document_check_delivery_aion` | 0 | 5 |
| `document_environment_check` | 0 | 5 |
| `document_gift_delivery` | 0 | 5 |
| `document_gift_other` | 0 | 6 |
| `org_checkstock` | 0 | 6 |
| `task_checkstock` | 0 | 10 |
| `task_user` | 0 | 8 |
| `type_category_question` | 0 | 6 |
| `type_question` | 0 | 6 |

## CRM case

6 ตาราง · 715 แถว

| ตาราง | แถว | คอลัมน์ |
|---|--:|--:|
| `crm_case_log` | 557 | 5 |
| `crm` | 85 | 18 |
| `crm_comment` | 39 | 6 |
| `crm_file` | 21 | 7 |
| `crm_sub_category` | 11 | 8 |
| `crm_category` | 2 | 5 |

## แชท

8 ตาราง · 170 แถว

| ตาราง | แถว | คอลัมน์ |
|---|--:|--:|
| `chat_room_message` | 159 | 8 |
| `chat_customer` | 4 | 7 |
| `chat_room` | 4 | 8 |
| `chat_page_location` | 2 | 4 |
| `chat_page` | 1 | 7 |
| `chat_folder` | 0 | 8 |
| `chat_folder_answer` | 0 | 7 |
| `chat_room_tag` | 0 | 5 |

## ข่าว · คอนเทนต์ · แบบทดสอบ

17 ตาราง · 3,106 แถว

| ตาราง | แถว | คอลัมน์ |
|---|--:|--:|
| `location_content_permission` | 2,358 | 5 |
| `role_content_permission` | 418 | 5 |
| `image_content` | 141 | 5 |
| `file_content` | 74 | 5 |
| `link_content` | 58 | 6 |
| `news_content` | 51 | 11 |
| `category_news` | 6 | 5 |
| `banner_content` | 0 | 7 |
| `content_condition` | 0 | 5 |
| `echo_position` 🆕 | 0 | 5 |
| `echo_image` 🆕 | 0 | 8 |
| `echo_exam` 🆕 | 0 | 7 |
| `echo_company` 🆕 | 0 | 5 |
| `echo_choice` 🆕 | 0 | 6 |
| `echo` 🆕 | 0 | 11 |
| `echo_user` 🆕 | 0 | 8 |
| `echo_user_choice` 🆕 | 0 | 3 |

## ผู้ใช้ · บริษัท · สาขา

6 ตาราง · 6,058 แถว

| ตาราง | แถว | คอลัมน์ |
|---|--:|--:|
| `user_permission` | 4,577 | 6 |
| `user` | 1,204 | 15 |
| `locations` | 230 | 17 |
| `user_zone` | 20 | 6 |
| `location_address` 🆕 | 15 | 6 |
| `company` | 12 | 10 |

## ภูมิศาสตร์

4 ตาราง · 8,497 แถว

| ตาราง | แถว | คอลัมน์ |
|---|--:|--:|
| `districts` | 7,484 | 7 |
| `amphures` | 930 | 6 |
| `provinces` | 77 | 8 |
| `geographies` | 6 | 4 |

## ระบบ · อื่นๆ

3 ตาราง · 22,584 แถว

| ตาราง | แถว | คอลัมน์ |
|---|--:|--:|
| `mis_api_log` | 22,217 | 11 |
| `_prisma_migrations` 🆕 | 367 | 8 |
| `buyback_iphone` | 0 | 5 |

---

[[GI Core Overview]] · [[EV System Landscape]] · [[EV7 Taxi DB Overview]]
