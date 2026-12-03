# EV7 server · GI Sales Pulse · ผู้ช่วย AI (Claude Sonnet)

| หน้า | URL (เครื่องนี้) |
|---|---|
| แผนที่แท็กซี่ EV7 | http://127.0.0.1:8080/ |
| แดชบอร์ดยอดขาย GI + แชท AI | http://127.0.0.1:8080/gi.html |
| สถานะเซิร์ฟเวอร์ / งบวันนี้ | `/api/health` · `/api/usage` |

## เปิดใช้
```bat
python scripts\taxi\gicore\sync_gicore.py      :: ดึงยอดสรุปจาก GI Core → D:\Taxi\gicore\gicore_agg.db (~10 วิ · รันวันละครั้ง)
scripts\taxi\server\run_local.bat              :: เปิดเซิร์ฟเวอร์ (ปิดหน้าต่าง = หยุด)
```
API key อ่านจากไฟล์ `ANTHROPIC_API_KEY_FILE` (ค่าเริ่มต้น `D:\token_claude_tan.txt`) ตอนเปิดเซิร์ฟเวอร์ — ไม่เขียนลงไฟล์เว็บหรือ repo

## ส่วนประกอบ
| ไฟล์ | ทำอะไร |
|---|---|
| `../gicore/sync_gicore.py` | GI Core (MySQL aion · อ่านอย่างเดียว) → SQLite ยอดรวม 11 ตาราง · ไม่มีข้อมูลส่วนบุคคล |
| `app.py` | เว็บ + `/api/gi/dashboard` + `/api/agent` (วน tool ฝั่งเซิร์ฟเวอร์ ≤ 6 รอบ/คำถาม) |
| `gi_store.py` | SQL ของ AI: SELECT เดียว · SQLite read-only + authorizer · ≤ 200 แถว · ≤ 3 วิ |
| `kb.py` | ค้น Obsidian vault (BM25 · ไทยตัดเป็นคู่อักษร) · ปิดบังรหัสผ่าน/เบอร์/เลขบัตร/อีเมลก่อน index |
| `budget.py` | คิดเงินทุกคำตอบ → `D:\Taxi\gicore\usage.json` · ครบ `EV7_DAILY_USD` (ค่าเริ่มต้น $2) หยุดถึงเที่ยงคืน |
| `prompts/assistant_th.md` | วิธีตอบ + กติกาใช้เครื่องมือ |
| `prompts/rules_ev.md` | **rule base** นิยามตัวเลข · สถานะ · ข้อควรระวังข้อมูล (สรุปจาก vault) — แก้ที่นี่เมื่อธุรกิจเปลี่ยนนิยาม |

เครื่องมือของ AI: `gi_query` · `kb_search` · `show_chart` (กราฟ/KPI/ตารางในแชท กดปักบนแดชบอร์ดได้) · หน้าแผนที่มีเครื่องมือแผนที่เพิ่ม (รันในเบราว์เซอร์ ทะเบียนไม่ออกนอกเครื่อง)

## ค่าใช้จ่าย (ทดสอบ 2 ธ.ค. 2026)
คำถาม + กราฟ 1 ตัว ≈ **$0.04** (10 วิ · system prompt ถูก cache) → งบ $2/วัน ≈ 50 คำถาม
ลดค่าใช้จ่าย: `EV7_EFFORT=low` (ค่าเริ่มต้น) · `EV7_MAX_TOKENS` · แชทเก็บแค่ 6 คำถามล่าสุด

## เปิดให้เครื่องอื่นในออฟฟิศเข้า (LAN)
1. ตั้ง login ครั้งเดียว (PowerShell ปกติ): `[Environment]::SetEnvironmentVariable('EV7_USER','ops','User')` · `[Environment]::SetEnvironmentVariable('EV7_PASS',(Read-Host 'password'),'User')`
2. เปิด firewall เฉพาะวงแลนเดียวกัน (PowerShell **Run as administrator**):
   `New-NetFirewallRule -DisplayName 'EV7 web 8080 (LAN)' -Direction Inbound -Protocol TCP -LocalPort 8080 -Action Allow -Profile Private,Domain -RemoteAddress LocalSubnet`
3. ปิดหน้าต่างเดิม แล้วรัน `run_lan.bat` (หน้าต่างใหม่) → บอก URL `http://<IP เครื่องนี้>:8080` · ไม่ได้ตั้ง login = ไม่ยอมเปิด
- เป็น HTTP ธรรมดา (ไม่เข้ารหัส) ใช้ในวงออฟฟิศเท่านั้น · ทุกคนใช้งบ AI ก้อนเดียวกัน (`EV7_DAILY_USD`) · IP Wi-Fi เปลี่ยนได้ — ดู URL ที่หน้าต่างพิมพ์ตอนเปิด

## ตั้งค่า (env)
`EV7_MODEL` (claude-sonnet-5-5) · `EV7_EFFORT` · `EV7_DAILY_USD` · `WEB_DIR` · `GI_AGG_DB` · `KB_DIR` · `HOST`/`PORT`
เปิดให้เครื่องอื่นเข้า: `HOST=0.0.0.0` **พร้อม** `EV7_USER`/`EV7_PASS` (ข้อมูลแผนที่มีทะเบียน/ตำแหน่งรถ)
