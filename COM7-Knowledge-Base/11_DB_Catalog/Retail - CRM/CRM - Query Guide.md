# CRM - Query Guide

สมาชิก 7Club / ลูกค้าค้าปลีกรวมศูนย์ (ทีม Innovation) — Aurora MySQL `crm_pool_prod` · read replica
คอลัมน์เต็ม → [[CRM - Schema Reference]] · พจนานุกรม → **[[CRM - Data Dictionary]]** · ภาพรวม → [[CRM Overview]] · ปัญหา → [[CRM Issues]]

| | |
|---|---|
| Dialect | MySQL 8 (Aurora) · `LIMIT` · ไม่มี NOLOCK · ต้อง SSL |
| ต่อ | profile `crm` · database `crm_pool_prod` · env `CRM_USER` / `CRM_PWD` · **ต้องต่อ VPN ก่อน** |
| กติกาทีม | ดึงทีละไม่เกิน 50,000 แถว · **ห้าม `SELECT *`** · ไม่มี FK ประกาศ |

---

## ตารางหลัก

| ตาราง | 1 แถว = | คีย์ | แถว |
|---|---|---|--:|
| `customer_master` | ลูกค้า (ทุกช่องทาง) | `id` | 20.1M |
| `members` | สมาชิก 7Club | `id` · `member_id` (รูปแบบ `M`+12 หลัก) | 8.6M |
| `member_auth` | บัญชีล็อกอิน 7Club+ · **ที่เดียวที่เห็นเลขบัตร** (`identity_no`) | `id` | 1.8M |
| `customers_order_ingestion` | หัวคำสั่งซื้อ | `id` · `order_ref` | 12.0M |
| `customers_order_items_ingestion` | รายการสินค้าในคำสั่งซื้อ | `id` · `order_ref` | 36.1M |
| `order_payment_info` | การชำระต่อบิล ITEC | `id` · `sell_id` `sell_branch_id` | 10.7M |
| `customers_voucher` · `member_line_accounts` | voucher · บัญชี LINE | – | 7.4M · 448k |
| `data_migration_*` · `member_backup_register` | ข้อมูลย้ายระบบ / สำรอง | – | ไม่ใช่ข้อมูลปัจจุบัน |

## เส้น join

```
customer_master (id) ◄── members.customer_master_id
                    ◄── customers_order_ingestion.crm_customer_master_id ── items (order_ref)
members (id) ◄── member_auth.member_id          ⚠️ ชี้ members.id ไม่ใช่ members.member_id
members.member_id ═ ITEC Customer2.CRMID · members.itec_cuscode ═ ITEC Customer2.CusCode
order_payment_info (sell_id, sell_branch_id) ═ ITEC Sell (ID, Branch)   [อนุมาน · ยังไม่วัด]
```

| จาก | ไป | เงื่อนไข |
|---|---|---|
| `members` | `customer_master` | `m.customer_master_id = cm.id` |
| `member_auth` | `members` | `ma.member_id = m.id` |
| `customers_order_ingestion` | `customer_master` | `o.crm_customer_master_id = cm.id` |
| `customers_order_items_ingestion` | `customers_order_ingestion` | `i.order_ref = o.order_ref` |
| `members` | ITEC `Customer2` | `m.member_id = c.CRMID` (เจอ 98.7%) |

## กับดัก

1. **`customer_master.citizen_no` ถูกซ่อนระดับคอลัมน์** (ไม่อยู่ใน catalog ของเราด้วย) — เลขบัตรใช้ `member_auth.identity_no` (~150k) หรือดึงผ่าน ITEC (`CRMID`)
2. **ชื่อมีคำนำหน้าปน** (คุณ / นาย / Mr.) 3.29M แถว — ตัดก่อนจับคู่
3. **อีเมล `@comseven.com`** = พนักงานซื้อเอง (1,290 คน) — ไม่ใช่ลูกค้าทั่วไป · `customer_master.is_staff`
4. `customer_master` มีธง BU (`bnn` `studio7` `education` `caseclub` `tire`) และยอดสะสม (`amount_yearly` `amount_6months` …) คำนวณไว้แล้ว — ช่วงเวลาดู `period_*_at`
5. `members.pdpa_consents` = JSON array `{"id","consent"}` · consent ระดับลูกค้า `consent_personal/product/promotion` ใน `customer_master`
6. `customers_order_ingestion.channel` = OFFLINE 96% · ONLINE 3% · MKP 1% · `is_com7_staff` แยกพนักงาน
7. `doc_ref` / `inv_ref` / `payment_itec_id` ดูเหมือนอ้างเลขเอกสาร ITEC แต่**ยังไม่ได้วัดว่าตรงกับคอลัมน์ไหน**
8. เวลา (`created_at` …) — โซนเวลาของ Aurora ยังไม่ได้ยืนยัน `[ไม่รู้]`

```sql
-- สมาชิก + ลูกค้า + เลขบัตร (ถ้ามี) · ทีละ batch ตาม id
SELECT m.id, m.member_id, m.itec_cuscode, m.province, cm.is_member, cm.bnn, cm.studio7, ma.identity_no
FROM members m
JOIN customer_master cm ON cm.id = m.customer_master_id
LEFT JOIN member_auth ma ON ma.member_id = m.id
WHERE m.id > 0 ORDER BY m.id LIMIT 50000;

-- ยอดคำสั่งซื้อรายเดือนต่อช่องทาง
SELECT DATE_FORMAT(order_date, '%Y-%m') ym, channel, COUNT(*) orders, SUM(total_with_discount) amt
FROM customers_order_ingestion WHERE order_date >= '2026-01-01' GROUP BY 1, 2;
```

[[DB Catalog]] · [[CRM - Data Dictionary]] · [[ITEC-Rep - Query Guide]]
