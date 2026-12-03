# รูปแบบไฟล์ CRM D-1 ที่ส่งเข้าระบบ SSOT (ร่าง 3 ธ.ค. 2026)

> สำหรับทีมที่ดูแลฐาน CRM (MySQL `crm_pool_prod`) · ใช้เมื่อฐานถูก encrypt และต่อตรงไม่ได้แล้ว
> ฝั่ง SSOT รับไฟล์ตามนี้ได้ทันที (`bronze/crm/file_load.py`) · ถ้าทีมสะดวกแบบอื่น คุยปรับได้

## 1. วางที่ไหน
โฟลเดอร์ 1 วัน = ข้อมูลของ 1 วัน (D-1)
```
<ที่วางไฟล์>/2026-12-02/
    _manifest.json                 สรุปไฟล์ทั้งหมดของวันนั้น
    members__001.csv               ไฟล์ข้อมูล (ใหญ่มากแบ่งเป็น __002, __003 …)
    members__deletes.csv           (ถ้ามี) id ที่ถูกลบเมื่อวาน
    …
    _SUCCESS                       ไฟล์ว่าง วาง "เป็นไฟล์สุดท้าย" = วางครบแล้ว
```
ชื่อโฟลเดอร์ = วันที่ของข้อมูล (ไม่ใช่วันที่วาง) · **วางเสร็จก่อน 00:30 น.** (ระบบเราเริ่ม 01:00)

## 2. ไฟล์ข้อมูล
- CSV · **UTF-8** · มีหัวคอลัมน์บรรทัดแรก (ชื่อตรงกับคอลัมน์ในฐาน) · คั่นด้วย `,` · ครอบ `"` เมื่อมี `,` หรือขึ้นบรรทัดใหม่
- ค่าว่าง = NULL · วันที่ `YYYY-MM-DD` · วันเวลา `YYYY-MM-DD HH:MM:SS` · true/false = `1`/`0`
- ไฟล์ละไม่เกิน ~1 ล้านแถว

## 3. ตารางที่ต้องการ

| ตาราง | ส่งแบบ | ส่งแถวไหน | แถวในระบบเราตอนนี้ |
|---|---|---|---|
| customer_master | delta | `updated_at` = เมื่อวาน + ไฟล์ deletes | 21.1 ล้าน |
| members | delta | `updated_at` = เมื่อวาน + ไฟล์ deletes | 9.1 ล้าน |
| member_auth | delta | `created_at` = เมื่อวาน (ถ้ามีแก้ไข ส่งด้วย) | 2.1 ล้าน |
| customers_order_ingestion | delta | `updated_at` = เมื่อวาน | 12.5 ล้าน |
| customers_order_mkp | delta | `updated_at` = เมื่อวาน | 1.9 พัน |
| member_line_accounts | delta | `updated_at` = เมื่อวาน | 5 แสน |
| member_backup_register | **full** | ทั้งตาราง (ไม่มี id/เวลา) | 2 แสน |

- **delta** = เฉพาะแถวที่เพิ่มหรือแก้ไขเมื่อวาน · แถว id เดิมจะถูกแทนที่ · แถวที่ถูกลบ ส่ง id ใน `<ตาราง>__deletes.csv` (คอลัมน์เดียว `id`)
- **full** = ทั้งตาราง ทุกวัน · ระบบเราแทนที่ทั้งตาราง
- **ครั้งแรก** ส่งทุกตารางแบบ full 1 ครั้ง (หรือแจ้งวันเริ่ม แล้วเราใช้ข้อมูลที่มีอยู่ต่อ)
- คอลัมน์: ตามที่ account `team-crm-35526` เห็นอยู่ตอนนี้ (รายชื่อเต็มอยู่ท้ายไฟล์) · คอลัมน์เกินไม่เป็นไร ขาดไม่ได้

## 4. ข้อมูลส่วนบุคคล (สำคัญ)
ระบบเราใช้ ชื่อ · นามสกุล · เบอร์ · อีเมล · เลขบัตร (`identity_no`) · วันเกิด เพื่อจับคู่ลูกค้าคนเดียวกันข้ามระบบ
- **ขอแบบอ่านได้** (ไฟล์อยู่ในที่จำกัดสิทธิ์ · เราลบไฟล์หลังโหลดสำเร็จ · เก็บไม่เกิน 7 วัน) **หรือ**
- ถ้าต้อง hash: ขอวิธีเดียวกันทุกวันและกับทุกระบบ (เช่น HMAC-SHA256 ด้วย key เดียวกัน) และตัดช่องว่าง/ตัวพิมพ์ก่อน hash

## 5. `_manifest.json`
```json
{
  "data_date": "2026-12-02",
  "created_at": "2026-12-03T00:12:40",
  "source": "crm_pool_prod",
  "tables": {
    "members": {
      "mode": "delta",
      "files":   [{"name": "members__001.csv", "rows": 15234, "sha256": "…"}],
      "deletes":  {"name": "members__deletes.csv", "rows": 12, "sha256": "…"}
    },
    "member_backup_register": {
      "mode": "full",
      "files": [{"name": "member_backup_register__001.csv", "rows": 201603, "sha256": "…"}]
    }
  }
}
```
`rows` = จำนวนแถวข้อมูล (ไม่นับหัว) · `sha256` ของไฟล์ทั้งไฟล์ · เราตรวจทั้งสองค่า ไม่ตรง = ไม่โหลดวันนั้นและแจ้งกลับ

## 6. ตัวอย่าง
ชุดไฟล์ตัวอย่าง (ข้อมูลแต่งขึ้น): `python make_sample.py <โฟลเดอร์>` ในโฟลเดอร์นี้

## รายชื่อคอลัมน์ที่ใช้อยู่
- **customer_master**: id, uuid, first_name, last_name, email, phone, birth_date, age, consent_personal, consent_product, consent_promotion, created_at, updated_at, amount_yearly, period_yearly_at, amount_6months, period_6months_at, amount_3months, period_3months_at, amount_monthly, period_monthly_at, gender, is_member, bnn, studio7, education, caseclub, tire, type_online, type_offline, is_active, is_email_verify, first_register_at, is_staff
- **members**: id, customer_master_id, type, title, first_name, last_name, gender, birth_date, district, subdistrict, province, phone, email, store_id, itec_cuscode, itec_sended_at, update_itec, verified_type, verified_at, pdpa_consents, created_at, updated_at, career_group, career_name, client, member_id, is_student, utm_source, utm_medium, utm_campaign
- **member_auth**: id, identity_no, email, phone, member_id, created_at
- **customers_order_ingestion**: id, order_ref, doc_ref, inv_ref, crm_customer_master_id, channel, storefront, order_date, purchase_date, is_com7_staff, shipment_type, online_shipment_type, payment_method, payment_agent, installment_bank, installment_period, installment_rate, branch_id, branch_name, branch_province, shipping_cost, shipping_discount, shipping_fee, total_without_discount, total_with_discount, total_discount, promotion_type, promotion_id, promotion_code_name, shipping_address, billing_address, is_franchise, is_etax, utm_source, utm_medium, utm_campaign, is_preorder, is_partial, partial_payment_method, partial_payment_agent, created_at, updated_at, itec_stamp, is_ready_to_sync, is_synced, payment_itec_id, comment, sell_id, is_7club_member, external_id
- **customers_order_mkp**: id, order_ref, member_id, external_id, buyer_id, channel_name, bill_id, doc_ref, inv_ref, channel, storefront, order_date, purchase_date, total_without_discount, total_with_discount, total_discount, comment, is_7club_member, active, is_ready_to_sync, is_synced, synced_at, created_at, updated_at
- **member_line_accounts**: id, member_auth_id, channel, line_uid, created_at, updated_at
- **member_backup_register**: customer_master_id, phone, itec_cuscode, member_id
