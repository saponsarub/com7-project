# orchestration · Prefect คุม pipeline (เริ่ม 2 ธ.ค. 2026)

Prefect **ไม่ได้แทนโค้ดเดิม** — มันเป็น "ตัวคุม" ที่สั่งสคริปต์เดิมให้รันตามลำดับ ตามเวลา แล้วเก็บผล + log ทุกบรรทัดไว้ดูในเว็บ
สคริปต์เดิมทุกตัวยังรันมือได้เหมือนเดิม (`python pipeline.py`, `python pipeline_ufund.py` …)

## 1. ศัพท์ 5 คำ

| คำ | คืออะไร | ของเรา |
|---|---|---|
| **server** | ฐานเก็บประวัติการรัน + หน้าเว็บ | `prefect server start` → http://127.0.0.1:4200 |
| **flow** | ฟังก์ชัน Python ที่ติด `@flow` = งาน 1 ชุด | `crm-nightly`, `ufund-nightly`, `crm-check` |
| **task** | ฟังก์ชันที่ติด `@task` = 1 ขั้นในงาน | `run(...)` / `try_run(...)` (รันสคริปต์เดิม 1 ตัว · อยู่ใน `steps.py`) |
| **deployment** | flow + ตารางเวลา (+ ค่าตั้งต้น) | `crm-0100`, `ufund-0200` |
| **serve** | โปรเซสที่นั่งรอแล้วรัน deployment ตามเวลา | `python flows.py serve` |

ต้องมี **2 โปรเซสเปิดค้าง** ถึงจะรันอัตโนมัติ: server + serve (ข้อ 4 ตั้งให้เปิดเองตอน login)

## 2. ไฟล์ในโฟลเดอร์

| ไฟล์ | ทำอะไร |
|---|---|
| `flows.py` | flow ทั้งหมด + ตารางเวลา (แก้ที่นี่ที่เดียว · แบ่ง 3 หมวด: สคริปต์ / งาน / ตารางเวลา) |
| `steps.py` | เครื่องมือ `run` `try_run` `code` `ufund` `cron` `crm_lock` (ปกติไม่ต้องแก้) |
| `start_server.bat` | เปิด Prefect server |
| `start_serve.bat` | รอ server พร้อม แล้วเปิดตัวรันตามเวลา |
| `setup_autostart.ps1` | ตั้ง Task Scheduler ให้เปิด 2 ไฟล์บนเองตอน login (รันครั้งเดียว) |
| `automations.py` | กติกาเตือน (เมนู **Automations** ในเว็บ) → อีเมลเตือนผ่านงาน `pipeline-alert/alert-mail` |

## 3. งานที่มีใน `flows.py` ตอนนี้

| flow | ทำอะไร | เวลา (ไทย) | รันมือ |
|---|---|---|---|
| `crm-check` | เช็กสถานะ CRM ทุกตาราง (อ่านอย่างเดียว) | ไม่ตั้ง · กด Run ในเว็บ | `python flows.py check` |
| `crm-nightly` | CRM 5 ขั้น: bronze → clean → silver → gold → mapping | 01:00 | `python flows.py crm [--from clean]` |
| `ufund-nightly` | collection.closed (เฉพาะที่เปลี่ยน) → ใบสมัคร → ใบเสนอราคา → Ufund_App → Ufund_Portfolio | 02:00 | `python flows.py ufund [--quick]` |

ยังไม่อยู่ใน Prefect (รันมือ / ยังไม่ตั้งเวลา): pipeline BU อื่น (`02_code\pipeline.py` · ITEC / K2 / ITOS / D365 / GI Core) · EV7 taxi · อัปเดต DB catalog

กติกาที่ใส่ไว้:
- **กันรันซ้อน** CRM ใช้ล็อก `pipeline:ssot` บนเครื่อง 250 ตัวเดียวกับ `pipeline.py` (Task Scheduler กับ Prefect ชนกันไม่ได้ ตัวที่สองออกเอง)
- **retry** CRM ขั้น clean / silver / gold / mapping ล้ม → รอ 2 นาทีแล้วรันขั้นนั้นใหม่ สูงสุด 2 ครั้ง (เน็ตไป 250 หลุดบ่อยเพราะ Wi-Fi)
- **ล้มแล้วยังไง** CRM: bronze ล้มบางตาราง ทำต่อ · ขั้นอื่นล้ม หยุด · UFUND: ฝั่งไหนล้ม ฝั่งอื่นทำต่อ · ตารางเดิมใน Public-Zone ไม่หาย

## 4. ตั้งให้รันอัตโนมัติ

```powershell
# รันครั้งเดียว (ไม่ต้องสิทธิ์ admin) — ตั้ง Task Scheduler 2 ตัว เปิด server + serve ทุกครั้งที่ login
powershell -ExecutionPolicy Bypass -File D:\SSOT_TEST\02_code\orchestration\setup_autostart.ps1
# ถ้าจะปิด task เดิม "SSOT pipeline crm" ไปด้วย (ให้ Prefect คุมแทน) เพิ่ม -DisableOldCrmTask
```

เงื่อนไข: เครื่องต้องเปิดและ login อยู่ตอนตี 1 (เหมือน Task Scheduler เดิม · ต้องใช้ env `SSOT_TEST_*` `CRM_*` ของ user นี้)
ดูว่ารันไหม: เว็บ → **Deployments** (ตารางเวลา) · **Runs** (ผลแต่ละรอบ · กดเข้าไปดู log ทุกขั้น)

## 4.1 อีเมล

| อีเมล | ส่งเมื่อ | ตั้งที่ |
|---|---|---|
| ผล CRM `[Data Ingestion] CRM ✅/⚠️/❌/⏭️` | จบทุกรอบ (สำเร็จ · บางส่วน · ล้ม · ข้ามเพราะล็อก) | `crm_flow` + `CRM_MAIL` ใน `flows.py` |
| เตือน `[Data Ingestion] … ⚠️ ALERT` | ① CRM/UFUND crash · ② รันเกิน 3 ชม. · ③ เลยเวลา 30 นาทีแล้วยังไม่เริ่ม · ④ UFUND ล้ม | `automations.py` (เกณฑ์ `STUCK_MIN` `LATE_MIN`) |

```powershell
python automations.py          # สร้าง/อัปเดตกติกา (แก้ไฟล์แล้วรันซ้ำ)
python automations.py --list   # ดูกติกาที่มี
python automations.py --test   # ทดสอบทั้งสาย (CRM crash ปลอม → อีเมล [TEST]) · ต้องเปิด serve อยู่
python automations.py --off    # ปิดทุกกติกา · --on เปิดกลับ
```
ผู้รับทั้ง 2 แบบ = `CRM_MAIL["to"]` ส่งผ่าน Outlook เครื่องนี้ · ถ้าเครื่องดับ Prefect ดับด้วย → ไม่มีใครเตือน

## 5. เพิ่มงานใหม่เอง (3 ขั้น)

**ขั้น 1 — สคริปต์ต้องรันเดี่ยวได้** `python xxx.py` แล้วจบด้วย exit code 0 = สำเร็จ · ≠ 0 = ล้ม (`sys.exit(1)`)
อย่าเขียนรหัสผ่านในไฟล์ — อ่านจาก env เหมือนสคริปต์อื่น

**ขั้น 2 — เพิ่ม flow ในหมวด 2 ของ `flows.py`** (มีแม่แบบคอมเมนต์ไว้แล้ว) ตัวอย่าง: อัปเดต DB catalog ทุกวันจันทร์

```python
DBDOC = r"C:\Projects\my-first-project\scripts\dbdoc\catalog.py"     # สคริปต์ของคุณ (ตัวอย่าง · เช็ก argument ที่สคริปต์ต้องการก่อน)

@flow(name="dbdoc-weekly")
def dbdoc_flow():
    run("build catalog", DBDOC)                         # 1 บรรทัด = 1 ขั้น · ต้องผ่าน
    # run("ขั้น 2", script, "--opt", "x", retries=2)     ล้มแล้วลองใหม่ 2 ครั้ง (ห่าง 2 นาที)
    # try_run("ขั้น 3", script)                          ล้มได้ ทำต่อ (คืน True/False)
```

ลองรัน 1 รอบ: `python -c "from flows import dbdoc_flow; dbdoc_flow()"`

**ขั้น 3 — ใส่ตารางเวลาในหมวด 3 (`serve_all()`)** แล้วปิด/เปิดหน้าต่าง serve ใหม่ (หรือ log out / in)

```python
        dbdoc_flow.to_deployment(name="dbdoc-mon-0700", schedules=[cron("0 7 * * 1")]),   # จันทร์ 07:00
```

รูปแบบ cron: `นาที ชั่วโมง วันที่ เดือน วันในสัปดาห์` · `0 1 * * *` = ตี 1 ทุกวัน · `*/30 * * * *` = ทุก 30 นาที · `0 7 * * 1` = จันทร์ 07:00


## 5.1 ฟังก์ชันทั้งหมด

**ของ Prefect** (`from prefect import ...`)

| ฟังก์ชัน | ทำอะไร |
|---|---|
| `@flow(name=...)` | ฟังก์ชันนี้ = งาน 1 ชุด · name = ชื่อในเว็บ · เรียกตรง ๆ = รัน 1 รอบ |
| `@task(...)` | ฟังก์ชันนี้ = 1 ขั้น (กล่องแยกในเว็บ มีสถานะ + log) · ใช้ตัวเดียวใน `steps.py` |
| `.with_options(retries=, retry_delay_seconds=)` | ก๊อป task แล้วเปลี่ยนค่า เช่น ลองใหม่ |
| `get_run_logger()` | เขียน log ขึ้นเว็บ (`.info` / `.warning` / `.error`) |
| `flow.to_deployment(name=, schedules=, parameters=)` | งาน + เวลา + ค่าตั้งต้น เช่น `ufund_flow.to_deployment(name="ufund-quick", parameters={"quick": True})` |
| `serve(d1, d2, ...)` | ลงทะเบียน deployment แล้วรอรันตามเวลา (ปิด = หยุด) |
| `Cron(expr, timezone=)` | ตารางเวลา (`prefect.schedules`) · เราห่อเป็น `cron()` |

**ของ `steps.py`** (เครื่องมือเรา · ปกติไม่ต้องแก้)

| ฟังก์ชัน | ทำอะไร |
|---|---|
| `run(ชื่อ, สคริปต์, *arg, retries=0)` | 1 ขั้น ต้องผ่าน · ล้ม → ลองใหม่ตาม retries (ห่าง 2 นาที) → ยังล้ม flow หยุด |
| `try_run(ชื่อ, สคริปต์, *arg)` | 1 ขั้น ล้มได้ ทำต่อ · คืน True/False |
| `code(path)` / `ufund(path)` | path เต็มใต้ `02_code` / `migrate_oper_ufund` |
| `cron(expr)` | cron เวลาไทย |
| `with crm_lock() as got:` | ล็อก `pipeline:ssot` บน 250 · got=False = มีรอบอื่นรันอยู่ · ออกจาก with ปล่อยล็อกเอง |
| `_run_script(...)` | ตัวจริงที่ run/try_run เรียก (@task) · ไม่ต้องเรียกเอง |

**ของ `flows.py`** (งานเรา)

| ฟังก์ชัน | ชื่อในเว็บ | เรียกเอง |
|---|---|---|
| `check_flow()` | crm-check | `python flows.py check` |
| `crm_flow(start="bronze")` | crm-nightly | `python flows.py crm --from gold` |
| `ufund_flow(quick=False)` | ufund-nightly | `python flows.py ufund --quick` |
| `serve_all()` | – | `python flows.py serve` |

## 6. ย้ายไปเครื่องอื่น

1. ติดตั้ง Python + `pip install prefect pyodbc pymysql pandas numpy` + ODBC Driver 18
2. ก๊อป `D:\SSOT_TEST\02_code` และ `D:\SSOT_TEST\migrate_oper_ufund` (path ต่างได้ แก้ `CODE` / `UF` ต้น `flows.py`)
3. ตั้ง env ของ user นั้น: `SSOT_TEST_USER/PWD` · `CRM_USER/PWD` · `K2_USER/PWD` (UFUND)
4. `prefect config set PREFECT_API_URL=http://127.0.0.1:4200/api`
5. รัน `setup_autostart.ps1`

## 7. แก้ปัญหา

| อาการ | ทำไง |
|---|---|
| `Port 4200 is already in use` | มี server เปิดอยู่แล้ว ใช้ตัวนั้นได้เลย · หรือปิดหน้าต่าง server เก่าก่อน |
| รันแล้วขึ้น `Starting temporary server` และไม่โผล่ในเว็บ | ยังไม่ได้ตั้ง `PREFECT_API_URL` (ข้อ 6.4) |
| Deployments ว่าง | หน้าต่าง serve ไม่ได้เปิด (`start_serve.bat`) |
| run ค้างสถานะ Late | serve ไม่ได้เปิดตอนถึงเวลา · เปิดแล้วจะรันต่อเอง |
| ขั้นล้ม | เว็บ → Runs → กดรอบนั้น → กดขั้นสีแดง → อ่าน log ท้าย ๆ |
