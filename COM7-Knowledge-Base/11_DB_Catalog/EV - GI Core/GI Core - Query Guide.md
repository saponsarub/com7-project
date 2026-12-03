# GI Core - Query Guide

ระบบขายรถ EV ของกลุ่ม GI (Aion · แท็กซี่ EV7 ต้นน้ำ) — MySQL `aion` บน DigitalOcean
คอลัมน์เต็ม → [[GI Core - Schema Reference]] · รหัส → [[GI Core - Lookups]] · ภาพรวม + คุณภาพข้อมูล → **[[GI Core Overview]]** · ตารางทั้งหมด → [[GI Core - Table Inventory]]

| | |
|---|---|
| Dialect | MySQL 8.0 · `LIMIT` · คำสงวน **`lead`** `groups` ต้องครอบ backtick · ต้อง SSL |
| ต่อ | profile `evgi` · env `EVGI_USER` / `EVGI_PWD` · สิทธิ์ SELECT `aion.*` |
| เวลา | เก็บเป็น **UTC** → `CONVERT_TZ(col, '+00:00', '+07:00')` หรือ `+ INTERVAL 7 HOUR` |
| FK | 304 FK ประกาศจริง — เส้นด้านล่างเชื่อถือได้ |
| ⚠️ ห้าม select | `user.password` · `user.totp_secret` · path รูปบัตร (`booking.IdentityCard_Image`) |

---

## ตารางหลัก · เส้นทางลูกค้า

```
customers (id_customer) ─┬─ interesting (id_customer_2) ── lead (id_in_2 → interesting.id_in) ── follow_lead (id_lead_2)
                         ├─ testdrive (id_customer_2 · id_serie_2 · id_location_2 · id_user_2)
                         ├─ booking (id_customer_2 · id_car_color → cars_colors → cars_series)
                         │     ├─ booking_contract (id_booking_2)   cash / leasing
                         │     ├─ booking_slip · booking_gift · booking_match_car · booking_summary_*
                         └─ taxi (id_cus_2 ⚠️ ว่าง 72%) ── taxi_follow* · taxi_document · taxi_guarantor (id_taxi_2)
taxi.id_taxi ═══ EV7 Taxi DB EV7_CUSTOMER_OPERATION.id_taxi
customers.id_district_2 → districts → amphures → provinces → geographies
locations (location_id) ← id_location_2 ทุกตาราง · company (company_id) ← locations.id_company_2 · user (id_user) ← id_user_2
```

| ตาราง | คีย์ | ใช้ทำอะไร |
|---|---|---|
| `customers` | `id_customer` | ลูกค้า · `tel` (ใช้ได้ 98%) · `IdentityCard` (27%) · `channel` |
| `interesting` | `id_in` | ความสนใจรุ่น/สี/สาขา · sales ที่ดูแล |
| `testdrive` | `id_test` | ทดลองขับ · `is_cancel` = ข้อความเหตุผล (NULL = ไม่ยกเลิก) |
| `booking` | `id_booking` | การจอง · `status_match` · `order_type` normal/fleet · `deposit` · `is_cancel` |
| `booking_contract` | `id_contract` | สัญญา · `mode` cash/leasing · ราคา · ดาวน์ · งวด · ไฟแนนซ์ |
| `taxi` | `id_taxi` | ใบสมัครแท็กซี่ 84 คอลัมน์ · `status` · ชื่อ/เบอร์ในตัวเอง (`customer_name` `new_tel`) |
| `cars_series` · `cars_colors` · `cars_colors_stock` | – | รุ่น (20) · สี + `product_code` · สต็อก |
| `gr_car_*` | – | สั่งรถเข้า / รับรถ (ใหม่ 2026) |

## กับดัก

1. **ห้ามใช้อีเมลจับคู่** — ช่องบังคับกรอก พนักงานใส่อีเมลบริษัทแทน (ค่าเดียว 2,660 แถว)
2. **ลูกค้าแท็กซี่อยู่ 2 ที่**: `customers` (ที่ผูกแล้ว) + `taxi.customer_name` / `new_tel` (lead 72% ที่ยังไม่ผูก)
3. `customers.fisrt_name` สะกดผิดใน production
4. `is_cancel` (booking / testdrive) เป็นข้อความ ไม่ใช่ 0/1
5. `booking.status_match` ว่าง ~95% (ใช้กับ booking ใหม่) · ลำดับ: `a_wait_match` → … → `h6_wait_delivery` · ตก: `e_reject` `i_reject_c` `j_cancel_c` `gg_gm_cancel`
6. `taxi.status`: `Wait` (ส่วนใหญ่) · `Approve` · `delivery` (ส่งมอบแล้ว) · `Reject` · `Not_interest` …
7. โมดูลตรวจรถ/PDI (`task_*` `check_*` `car_delivery`) แทบไม่มีข้อมูล · เลขเอกสาร MIS ใน `booking` ว่าง
8. schema เปลี่ยนบ่อย (367 migrations) — ตารางใหม่อาจยังไม่อยู่ใน catalog → รัน `catalog.py --db gicore` ใหม่

```sql
-- funnel รายเดือน (เวลาไทย)
SELECT DATE_FORMAT(createdAt + INTERVAL 7 HOUR, '%Y-%m') ym, COUNT(*) bookings,
       SUM(order_type = 'fleet') fleet, SUM(is_cancel IS NOT NULL) cancelled
FROM booking WHERE createdAt >= '2026-01-01' GROUP BY 1;

-- จองต่อรุ่น
SELECT s.name, COUNT(*) n FROM booking b
JOIN cars_colors cc ON cc.id_color = b.id_car_color JOIN cars_series s ON s.id_serie = cc.id_serie_2
GROUP BY s.name ORDER BY n DESC;
```

[[DB Catalog]] · [[GI Core Overview]] · [[EV7 Taxi DB - Query Guide]] · [[EV System Landscape]]
