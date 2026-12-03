# gold — master ลูกค้า: รวมทุก BU → หาคนซ้ำข้ามตาราง/ข้าม BU → master_id

ชั้นที่ 3 ของ SSOT (bronze → silver → **gold** · ภาพรวม `02_code\README.md`)
แต่ละ BU จบใน silver ก่อน (clean + ซ้ำภายในตาราง) · gold รวมทุก BU เป็น **`gold.customer_master` ตารางเดียว**

BU ที่รวม (`run_gold.BUS` · ใช้เฉพาะ BU ที่มี view `silver.v_<bu>_record` บน 250 แล้ว)

| BU | ตาราง (รหัสใน identity) | R0 ลิงก์ข้ามตาราง |
|---|---|---|
| `crm` | customer_master (1) · members (2) · member_auth (3) | members.customer_master_id → customer_master · member_auth.member_id → members |
| `gicore` | customers (11) · taxi (12) | taxi.id_cus_2 → customers |

R0 ใช้ลิงก์ก็ต่อเมื่อมีหลักฐานอีก 1 อย่าง (ชื่อ · เลขบัตร · ชื่อไทย↔อังกฤษ (เบอร์/อีเมลอย่างเดียวไม่นับ)) · ตารางที่ไม่มีช่องชื่อ (member_auth) เชื่อลิงก์ · แก้ 26 พ.ย. 2026 หลังพบ CRM ผูกคนชื่อต่างกันเข้า customer_master เดียวด้วยอีเมล

ลำดับความน่าเชื่อถือตอนเลือกค่าที่ดีที่สุด (`run_gold.PRIORITY`): CRM member_auth > CRM members > GI customers > CRM customer_master > GI taxi

## ตาราง

| ตาราง | 1 แถว = | ทำไมต้องมี |
|---|---|---|
| `gold.customer_xref` | 1 record ต้นทาง: `src_bu` + `src_table` + `src_id` (เลขเดิม) → `silver_id` → `master_id` + กฎ | **ตารางอ้างอิงเดียว** ตามรายการค้างด้วยเลขเดิม (ทุก BU) |
| `gold.customer_master` | 1 คน · ค่าที่ดีที่สุดจากทุก BU · `bu_list` (เช่น `crm,gicore`) · `n_customer_master` · `n_members` · `n_member_auth` · **`crm_id` · `cuscode`** (ตัวหลัก) + `n_crm_id` · `n_cuscode` | ผลลัพธ์สุดท้าย · ตารางเดียวของทุก BU |
| `gold.id_merge_log` | silver_id / master_id เก่าที่ถูกรวม/แยกข้ามรอบ → เลขใหม่ | ตามเลขเก่าที่อาจถูกเก็บไว้ที่อื่น |
| `gold.match_rule` | 1 รหัสกฎ: R0–R7 · BASE · NONE → ชื่อกฎ + หลักฐาน (จาก `ssot\identity.py` `RULE_REF` · เขียนใหม่ทุกรอบ) | แปลรหัสใน `silver_rule` · `match_rule` · `mkt_crm_map.match_by` |
| `gold.mkt_crm_map` | 1 cuscode → `unique_customer_id` (= master_id) · is_member · is_main · cuscode_count · match_by (รหัสกฎ) · cuscode_shared · ชื่อ/นามสกุล/อีเมล/เบอร์ **ซ่อนแล้ว** (3 ตัวแรก + xxxxx) | side project ทีม MKT · ไม่แตะตารางเดิมของ MKT · ส่งต่อเครื่อง .84 ทีหลัง |

### crm_id / cuscode ใน customer_master (เพิ่ม 27 พ.ย. 2026)
- คนหนึ่งมีได้หลาย crm_id / cuscode → เก็บ**ตัวหลัก** + จำนวน · ทั้งหมดของคนดูใน `gold.mkt_crm_map` (1 แถว = 1 cuscode)
- ตัวหลัก (`survivor.gold_ids_sql`): cuscode ที่อัปเดตล่าสุด (1 cuscode ผูกหลาย crmid → crmid ที่อัปเดตล่าสุด) · `crm_id` = crmid ของ cuscode นั้น · ไม่มี cuscode → สมาชิกที่อัปเดตล่าสุด
- **`mkt_crm_map.unique_customer_id` = `customer_master.master_id` เลขเดียวกัน** · แถว `is_main = 1` = `customer_master.cuscode` / `crm_id` · `build_mkt_map.py` ตรวจทุกรอบ (เลขคนไม่มีใน master · แถวหลักไม่ตรง · คนที่แถวหลัก ≠ 1 ต้องเป็น 0)

```sql
SELECT g.master_id, g.crm_id, g.cuscode, g.n_cuscode, m.cuscode AS all_cuscode, m.match_by, r.rule_name
FROM gold.customer_master g
JOIN gold.mkt_crm_map m ON m.unique_customer_id = g.master_id
JOIN gold.match_rule r ON r.code = m.match_by
WHERE g.master_id = <master_id>;
```

แต่ละ record ต้นทางยังอยู่ครบใน xref พร้อม `src_bu` / `src_table` บอกว่ามาจากไหน
คนหนึ่งคนใน `customer_master` = รวมทุก record ของคนนั้นจากทุกตาราง ทุก BU · ดูได้จาก `bu_list` · `n_*` หรือ `SELECT * FROM gold.customer_xref WHERE master_id = …`

## ไฟล์

| ไฟล์ | ทำอะไร |
|---|---|
| `step1_create_tables.py` | สร้าง schema `gold` + 4 ตาราง + เติมคอลัมน์ crm_id / cuscode ให้ตารางเดิม (ค่าเริ่มต้นแสดง SQL · `--apply` สร้างจริง) |
| `run_gold.py` | ③ คีย์ทุก record ทุก BU → กฎ R0–R7 บนข้อมูลรวม → `master_id` คงที่ข้ามรอบ → เขียนใน xref + สร้าง `customer_master` ใหม่ · `--bu crm` ทดสอบ BU เดียว |
| `build_mkt_map.py` | ④ `gold.mkt_crm_map` ให้ทีม MKT (ต้องรันหลัง run_gold) · ค่าเริ่มต้นแสดง SQL · `--apply` สร้างจริง |
| `gold_explore.ipynb` | funnel record → silver → master · กฎที่รวม · คนอยู่ตารางไหน · ขนาดกลุ่ม · ตามเลขเดิม → master_id · merge log |

ปกติรันผ่าน **`02_code\pipeline.py`** (ทุก BU: bronze → clean → silver → gold → mapping)
⚠ ณ 27 พ.ย. 2026 task กลางคืน `SSOT pipeline crm` (01:00) ยังเรียก `silver\crm\pipeline.py` (CRM อย่างเดียว) · เพิ่มขั้น mapping ในไฟล์นั้นแล้ว (เดิม mkt_crm_map ไม่ถูกสร้างใหม่ทุกคืน)

```sql
SELECT master_id FROM gold.customer_xref WHERE src_bu = 'crm' AND src_table = 'members' AND src_id = 123456;   -- เลขเดิม → master
SELECT * FROM gold.customer_xref WHERE master_id = <master_id>;              -- record เดิมทั้งหมดของคนนี้ (ทุกตาราง ทุก BU)
SELECT new_id FROM gold.id_merge_log WHERE level = 'gold' AND old_id = <master เก่า>;   -- master เก่าถูกรวมไปไหน
SELECT COUNT(*) FROM gold.customer_master WHERE bu_list LIKE '%crm%' AND bu_list LIKE '%gicore%';   -- คนที่อยู่ทั้ง CRM และ GI Core
```

## ผลจริง
- 26 พ.ย. 2026 รอบแรก CRM: 32,162,391 record → **18,451,546 คน** · กฎ R0 20.0M · ชื่อ+เบอร์ 2.32M · ชื่อ+อีเมล 96k · TH↔EN 81k · ชื่อ+วันเกิด 28k
  - คนอยู่ใน customer_master อย่างเดียว 9.63M · customer_master + members 6.78M · ครบ 3 ตาราง 2.03M
  - เวลา: รอบแรก 116 นาที (เขียน xref 32M แถว) · รอบซ้ำ ~21 นาที (อ่าน 7.5 · จับคู่ 3 · customer_master 10) · เขียน xref 0 แถว = เลขคงที่
- `gold.mkt_crm_map`: 9,021,574 cuscode (สมาชิก) → 8,815,800 คน · 5 นาที
- 27 พ.ย. 2026 (หลังแก้ R0 ต้องมีหลักฐาน): 32,172,626 record → **18,985,129 คน** · มี crm_id 8,871,147 · มี cuscode 8,870,826 · คนที่มี cuscode มากสุด 20
  - เติม crm_id / cuscode บน 250 ใช้ ~9 นาที (เพิ่มในรอบ gold)
  - ทดสอบรอบเต็ม 12:33 (โค้ดใหม่): จับคู่ 9 นาที · customer_master + crm_id/cuscode 16.5 นาที · เลขคงที่ (เขียน xref 0 แถว)
  - วันเกิด 1980-01-01 (default CRM) 21,478 คน → age_band ว่าง (`cleanse.DEFAULT_BIRTHS`)
- `gold.mkt_crm_map` 27 พ.ย. 2026: 9,024,753 cuscode → 8,870,826 คน (= คนที่มี cuscode ใน master) · เชื่อมกับ master ตรง 100% · 5 นาที
  - match_by: NONE 8,721,810 · R0 296,901 · R7 2,607 · R2 1,490 · R3 1,350 · R6 472 · R5 63 · R4 60
