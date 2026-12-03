# bronze — ดึงข้อมูลดิบแต่ละฐานเข้าเครื่อง POC 250 (raw_<bu>.*)

ชั้นแรกของ SSOT (bronze → silver → gold · ภาพรวมที่ `02_code\README.md`) · เดิมชื่อโฟลเดอร์ `migrate\` (ย้าย 24 พ.ย. 2026)
ขั้นต่อไป: `02_code\silver\<bu>\` (clean + ซ้ำภายในตาราง) → `02_code\gold\` (รวมทุก BU) · รอบกลางคืนรันทั้งหมดด้วย `02_code\pipeline.py`
task เก่า "SSOT migrate crm" ปิดแล้ว (รวมเข้า pipeline)

แต่ละฐานมีโฟลเดอร์ของตัวเอง โครงเหมือนกันทุกฐาน: **Phase 1 = migrate ครั้งแรก · Phase 2 = CDC อัปเดตรายวัน**

| ฐาน | โฟลเดอร์ | ปลายทาง | Phase 1 | Phase 2 (CDC) | สถานะ |
|---|---|---|---|---|---|
| CRM (Aurora MySQL) | `crm\` | `raw_crm` | ตาม id ทีละ 50k · ทำต่อได้ | แถวใหม่ (id) + แถวที่เปลี่ยน (updated_at / order_date) | ✅ พร้อมใช้ |
| EV GI = GI Core (MySQL aion) | `gicore\` | `raw_gicore` | ตาม id ทีละ 20k · ทั้งฐาน ~137k แถว | แถวใหม่ (id) + แถวที่เปลี่ยน (updatedAt) | ✅ ครบ + CDC ผ่าน (20 พ.ย.) |
| UFUND ITOS (ผ่าน linked server บน K2) | `itos\` | – | ยังไม่ migrate · `portfolio_field_map.py` แม็ปฟิลด์ portfolio → ITOS (26 พ.ย.) | – | 🔍 สำรวจแล้ว |
| K2 | `k2\` (สำรวจแล้ว `step0_survey.py`) | `raw_k2` | – | – | ⏳ |
| ITEC · D365 | (ยังไม่ทำ) | `raw_itec` … | – | – | ⏳ |

ทุกโฟลเดอร์มี: `config.py` (ตั้งค่า) · `step1_check.py` · `step2_create_tables.py` · `phase1_initial.py` · `phase2_cdc.py` · `nightly.py` · `register_task.ps1` (Windows) · `airflow\dag_*.py` (Airflow) · `README.md` + `HOW_TO_USE.html` (วิธีใช้)
สถานะ/ประวัติของทุกฐานอยู่ที่ตารางเดียวกันบน 250: `meta.load_state` · `meta.load_history` (แยกด้วยคอลัมน์ `bu`)

**กันรันซ้อน (เพิ่ม 24 พ.ย. 2026)** — `phase1_initial` / `phase2_cdc` / `nightly` ขอล็อกรายตาราง (`sp_getapplock` · `bronze:<bu>:<ตาราง>`) ก่อนโหลด
ถ้ามีรอบอื่นถือล็อกอยู่ → ข้ามตารางนั้น + log "⚠ มีรอบอื่นกำลังโหลดตารางนี้อยู่" · process ตาย/ปิดหน้าต่าง → ล็อกหลุดเอง (ทดสอบแล้ว)
เหตุ: 24 พ.ย. รัน Phase 1 customer_master ซ้อน 2 รอบ (10:45 · 10:49) → ทั้งสองเริ่มจาก id ล่าสุดเดียวกัน → ซ้ำ 2,000,000 แถว (ลบแล้ว)

ชุดเดิม `02_code\ssot\ingest\` (ทุกฐานในโค้ดชุดเดียว) ใช้ตอนทดสอบ — เก็บไว้อ้างอิง · ห้ามตั้งเวลาซ้อนกับชุดนี้
