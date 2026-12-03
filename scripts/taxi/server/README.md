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

## ส่วนประกอบ (server/)
| ไฟล์ | ทำอะไร |
|---|---|
| `../gicore/sync_gicore.py` | GI Core (MySQL aion · อ่านอย่างเดียว) → SQLite ยอดรวม 11 ตาราง · ไม่มีข้อมูลส่วนบุคคล · `--normalize` = ใช้กฎชื่อไฟแนนซ์กับไฟล์เดิม |
| `app.py` | หน้าเว็บ + API เท่านั้น (`/api/health` · `/api/usage` · `/api/gi/dashboard` · `/api/agent`) |
| `settings.py` | ค่าตั้งทั้งหมดจาก env (model · effort · งบ · login · ที่อยู่ไฟล์) |
| `agent.py` | 1 คำถาม → Claude + เครื่องมือ (≤ 6 รอบ) · log คำถาม/เครื่องมือ/token ต่อคำถาม → `chatlog\YYYY-MM-DD.jsonl` |
| `tool_defs.py` | นิยามเครื่องมือ (แผนที่ = รันในเบราว์เซอร์ · gi_query / kb_search / show_chart = รันที่ server) |
| `chart_spec.py` | show_chart: รัน SELECT แล้วแปลงเป็นกราฟ — ตัวเลขบนกราฟมาจาก query ตรง ๆ AI ไม่พิมพ์ตัวเลขเอง |
| `prompts.py` | ประกอบ system prompt ต่อหน้า (cache 1 ชม.) |
| `prompts/assistant_th.md` | วิธีตอบ · วางแผนเรียกเครื่องมือ · กติกาให้ตัวเลขถูก |
| `prompts/rules_ev.md` | **rule base** นิยามตัวเลข · สถานะ · ข้อควรระวังข้อมูล (สรุปจาก vault) — แก้ที่นี่เมื่อธุรกิจเปลี่ยนนิยาม |
| `prompts/page_map.md` | หน้าแผนที่: เลือกเครื่องมือแผนที่ให้ตรงคำถาม |
| `gi_store.py` | SQL ของ AI: SELECT เดียว · SQLite read-only + authorizer · ≤ 200 แถว · ≤ 3 วิ · ตัวเลขแดชบอร์ด |
| `kb.py` | ค้น Obsidian vault (BM25 · ไทยตัดเป็นคู่อักษร) · ปิดบังรหัสผ่าน/เบอร์/เลขบัตร/อีเมลก่อน index |
| `budget.py` | คิดเงินทุกคำตอบ → `D:\Taxi\gicore\usage.json` · ครบ `EV7_DAILY_USD` (ค่าเริ่มต้น $2) หยุดถึงเที่ยงคืน |

หน้าเว็บ GI (`web/js/gi/`): `util` → `cards` → `tiles` (รายการกราฟทั้งหมด) → `board` (ลาก/ปรับขนาด/ปัก) → `chat` → `main`

## ค่าใช้จ่าย (ทดสอบ 3 ธ.ค. 2026 · Sonnet 5.5 · effort medium)
| คำถาม | ค่าใช้จ่าย |
|---|---|
| ถามตัวเลข + กราฟ 1 รูป | ~$0.008–0.03 |
| "ทำแดชบอร์ด…" (กราฟ 5 รูป) | ~$0.03 (เดิม $0.06–0.08) |
| คำถามแรกของแต่ละหน้าในรอบ 1 ชม. | + ~$0.02 (เขียน cache ของ prompt) |

งบ $2/วัน ≈ 80–150 คำถาม · ที่ช่วยประหยัด: AI ส่งเครื่องมือหลายตัวในรอบเดียว · show_chart คืนตัวเลขให้เลย (ไม่ query ซ้ำ) · บริบทหน้าเป็นข้อความสั้นภาษาอังกฤษ · แชทเก็บ 6 คำถามล่าสุด
ดูว่าคำถามไหนแพง: `chatlog\*.jsonl` มี `steps` และ `tokens` ต่อคำถาม

## เปิดให้เครื่องอื่นในออฟฟิศเข้า (LAN)
1. ตั้ง login ครั้งเดียว (PowerShell ปกติ): `[Environment]::SetEnvironmentVariable('EV7_USER','ops','User')` · `[Environment]::SetEnvironmentVariable('EV7_PASS',(Read-Host 'password'),'User')`
2. เปิด firewall เฉพาะวงแลนเดียวกัน (PowerShell **Run as administrator**):
   `New-NetFirewallRule -DisplayName 'EV7 web 8080 (LAN)' -Direction Inbound -Protocol TCP -LocalPort 8080 -Action Allow -Profile Private,Domain -RemoteAddress LocalSubnet`
3. ปิดหน้าต่างเดิม แล้วรัน `run_lan.bat` (หน้าต่างใหม่) → บอก URL `http://<IP เครื่องนี้>:8080` · ไม่ได้ตั้ง login = ไม่ยอมเปิด
- เป็น HTTP ธรรมดา (ไม่เข้ารหัส) ใช้ในวงออฟฟิศเท่านั้น · ทุกคนใช้งบ AI ก้อนเดียวกัน (`EV7_DAILY_USD`) · IP Wi-Fi เปลี่ยนได้ — ดู URL ที่หน้าต่างพิมพ์ตอนเปิด

## ตั้งค่า (env)
`EV7_MODEL` (claude-sonnet-5-5) · `EV7_EFFORT` · `EV7_DAILY_USD` · `WEB_DIR` · `GI_AGG_DB` · `KB_DIR` · `HOST`/`PORT`
เปิดให้เครื่องอื่นเข้า: `HOST=0.0.0.0` **พร้อม** `EV7_USER`/`EV7_PASS` (ข้อมูลแผนที่มีทะเบียน/ตำแหน่งรถ)
