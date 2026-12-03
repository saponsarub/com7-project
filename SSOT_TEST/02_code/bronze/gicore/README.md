# migrate GI Core (EV GI · Aion + EV7 แท็กซี่ของกลุ่ม GI) → เครื่อง POC 250

โครงเดียวกับ `migrate\crm` (คัดลอกมา 20 พ.ย. 2026) · ต้นทาง MySQL 8 บน DigitalOcean ฐาน `aion` · SELECT อย่างเดียว
ปลายทาง `raw_gicore.*` บน 250 · สถานะใน `meta.load_state` (bu = `gicore`)

| ต่างจาก CRM | |
|---|---|
| credential | env `EVGI_USER` / `EVGI_PWD` |
| ขนาด | ทั้งฐาน ~137k แถว (customers 88.6k · taxi 20.5k · booking 13.7k · contract 5.7k · master) |
| รอบกลางคืน | **CDC** เหมือน CRM: แถวใหม่ (id) + แถวที่ `updatedAt` เปลี่ยน (ย้อน 1 วัน) · ทุกตารางมี `updatedAt` · ไม่เห็นแถวที่ถูกลบ → เดือนละครั้ง `phase1_initial.py --table <ชื่อ> --restart` |
| batch | 20,000 แถว (ฐานของทีม GI · ดึงเบา ๆ) |
| ไม่เอา | ตาราง `user` (พนักงาน · รหัสผ่าน / totp) · คอลัมน์ path รูป/เอกสาร (ตัดตั้งแต่สร้าง `raw_gicore`) · EV7 Taxi DB / GPS (ไม่ใช่ SSOT) |
| เวลา | ในฐานเป็น UTC |

```
cd /d D:\SSOT_TEST\02_code\bronze\gicore
python step1_check.py                          :: เช็กต่อได้ไหม + สถานะ (อ่านอย่างเดียว)
python phase1_initial.py --max-rows 20000      :: ทดสอบ ไม่เกิน 20k แถว/ตาราง
python phase1_initial.py                       :: โหลดที่เหลือจนครบ
python nightly.py                              :: รอบกลางคืน (CDC)
powershell -ExecutionPolicy Bypass -File register_task.ps1 -At 05:30   :: ตั้งเวลา (หลังรอบ CRM)
```

20 พ.ย. 2026: Phase 1 ครบทั้ง 11 ตาราง (137,590 แถว · ~5 นาที) · ทดสอบ CDC 1 รอบผ่าน (customers แก้ 234 · taxi แก้ 262 + ใหม่ 1 · booking 72 · contract 18)
ข้อควรรู้: `customers.fisrt_name` สะกดผิดตั้งแต่ต้นทาง · ห้ามใช้ email จับคู่ (อีเมลบริษัทแทนค่าว่าง) · เลขบัตรมีแค่ราว 23–27%

⚠️ **ค้างถามทีม GI**: `raw_gicore.taxi` มีคอลัมน์ `pass_buro` · `pass_statement` (น่าจะเป็นรหัสผ่านเปิดไฟล์เครดิตบูโร / statement) ติดมาแล้ว
ถ้ายืนยันว่าเป็นรหัสผ่าน → ล้างค่าบน 250 + ลบคอลัมน์ออกจาก `raw_gicore.taxi` (โค้ดอ่านเฉพาะคอลัมน์ที่มีใน raw → ไม่ถูกดึงอีก)
คำถามอื่น (is_taxi · fleet · ใบสมัครแท็กซี่ที่ไม่ผูก customers) อยู่ใน vault `GI Core Overview` หัวข้อ "คำถามค้าง"

**ขั้นต่อไป (26 พ.ย. 2026):** silver ของ GI Core อยู่ที่ `02_code\silver\gicore\` (customers · taxi → `silver.gicore_*`) · รอบกลางคืน `02_code\pipeline.py` รัน `nightly.py` ของ BU นี้ด้วย
silver อ่านแค่ชื่อ/เบอร์/อีเมล/เลขบัตร/วันเกิด/ลิงก์ — ไม่อ่าน `pass_buro` / `pass_statement`
