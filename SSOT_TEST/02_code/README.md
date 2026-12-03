# 02_code — โค้ด SSOT แบ่งตามชั้น (medallion)

```
ต้นทาง (CRM · GI Core · K2 · ITOS · ITEC · D365)
   │  bronze\<bu>\   ดึงข้อมูลดิบ → raw_<bu>.* บน 250                       (Phase 1 ครั้งแรก + CDC ทุกคืน)
   ▼
raw_<bu>.*
   │  silver\<bu>\   แต่ละ BU จบในนี้: clean ทีละ record + หาคนซ้ำภายในตาราง
   ▼
silver.<bu>_<ตาราง> (clean แยกตามตารางต้นทาง) + view v_<bu>_record   (+ silver_id ใน gold.customer_xref)
   │  gold\          รวมทุก BU → หาคนซ้ำข้ามตาราง/ข้าม BU → master_id
   ▼
gold.customer_xref (เลขเดิม → silver_id → master_id) · gold.customer_master (ตารางเดียวของทุก BU) · id_merge_log
   │  gold\build_mkt_map.py
   ▼
gold.mkt_crm_map (side project ทีม MKT: cuscode → unique_customer_id · ส่งต่อเครื่อง .84 ทีหลัง)
```
ทุกขั้นรันต่อกันด้วย **`pipeline.py`** (ไฟล์นี้อยู่ที่ราก 02_code) · ล็อก `pipeline:ssot` กันรันซ้อน

| โฟลเดอร์ / ไฟล์ | ชั้น | ทำอะไร | ตารางบน 250 |
|---|---|---|---|
| `bronze\` | **BRONZE** — raw | ดึงจากต้นทางแบบอ่านอย่างเดียว · Phase 1 (ทั้งตาราง ทีละก้อน) → Phase 2 CDC | `raw_crm` · `raw_gicore` · `meta.load_state/history` |
| `silver\` | **SILVER** — clean | ต่อ BU: clean ทีละ record (คำนำหน้าเก็บไว้ · วันเกิดไม่ clean) + คนซ้ำภายในตาราง → `silver_id` | CRM `silver.crm_customer_master` · `crm_members` · `crm_member_auth` + `v_crm_record` · GI Core `silver.gicore_customers` · `gicore_taxi` + `v_gicore_record` |
| `gold\` | **GOLD** — master | คนซ้ำข้ามตาราง/ข้าม BU → `master_id` + เลือกค่าที่ดีที่สุดของคน · ตาราง mapping ให้ MKT | `gold.customer_xref` · `customer_master` · `id_merge_log` · `mkt_crm_map` |
| `pipeline.py` | ทุกชั้น | รอบกลางคืน: ทุก BU (bronze → clean → silver) → gold → mapping | – |
| `ssot\` | โค้ดกลาง | `cleanse.py` กฎ clean · `silver_record.py` แปลง record + โครงตาราง silver (ทุก BU) · `keys.py` คีย์จับคู่ (ทุก BU) · `identity.py` จับคู่ + เลขคงที่ · `survivor.py` เลือกค่า · `layer_common.py` ต่อฐาน/log | – |
| `cleansing\` | สำรวจ | notebook สำรวจ/ทดลองกฎราย BU (อ่านจากต้นทางตรง) · ไม่ได้อยู่ในสายรันจริง | – |
| `admin\` | ดูแลเครื่อง 250 | log การ query (`meta.query_log`) | `meta.query_log` |
| `db.py` | – | ต่อฐานต้นทางทุกตัว (credential จาก env) | – |

**ตามเลขลูกค้าเดิม** (รายการค้างที่อ้างเลขเดิม): `gold.customer_xref` (src_bu + src_table + เลขเดิม → silver_id → master_id) · `gold.id_merge_log` (เลขเก่า → ใหม่)

**สถานะ BU (26 พ.ย. 2026)**

| BU | bronze | silver | อยู่ใน gold |
|---|---|---|---|
| CRM | ครบ · CDC ทุกคืน | ครบ | ✓ |
| GI Core | ครบ (20 พ.ย.) · CDC พร้อม | โค้ดพร้อม (dry-run ผ่าน) · ยังไม่สร้างตารางบน 250 | หลังสร้าง silver |
| ITEC | – | – | รอสิทธิ์ UNMASK `Customer2` |
| K2 · ITOS · D365 | สำรวจแล้ว | – | – |

รายละเอียดแต่ละชั้นอยู่ใน `README.md` ของโฟลเดอร์นั้น · ย้ายโครงนี้เมื่อ 24 พ.ย. 2026 (เดิม `migrate\` → `bronze\` · `clean\` → `silver\` + `gold\`) · เพิ่ม GI Core + pipeline กลาง 26 พ.ย. 2026
