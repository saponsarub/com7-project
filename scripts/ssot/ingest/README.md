# SSOT · RAW Ingest · Phase 1A

ดึงตารางของ Phase 1A จาก 5 ระบบ (ITEC-Rep · CRM · K2 · ITOS · D365) ไปเก็บแบบ **ข้อมูลดิบ 1:1** ในฐานทดสอบ `_db1_3f9c2a7e-…` บนเครื่อง 250 (schema `raw_<bu>` · `stg` · `meta` ของเราเอง — ไม่แตะ schema เดิม ci · dbo · dim · fact · raw · rpt)
ชั้นถัดไป (CLEAN → IDENTITY → SSOT) อ่านจากฐานนี้ ไม่ต้องย้อนกลับไปถามระบบต้นทางอีก

Phase 1A มีเฉพาะตารางที่ต้องใช้สร้าง customer master, ตาราง master/dim, และบอกได้ว่าลูกค้าใช้บริการอะไรบ้าง รวมมูลค่าเท่าไหร่
พฤติกรรมเชิงลึกอยู่ Phase 1B ส่วนงานปฏิบัติการอยู่ Phase 1C (ดูสไลด์ `SSOT_RAW_Ingestion_Plan_v4.pptx`)

## Flow

```mermaid
flowchart LR
    subgraph SRC["ต้นทาง · read-only"]
        ITEC[(ITEC-Rep<br/>SSSynced50)]
        CRM[(CRM<br/>Aurora MySQL · VPN)]
        K2[(K2<br/>HPCOM7)]
        ITOS[(ITOS<br/>linked server)]
        D365[(D365<br/>syndpdev001)]
    end
    M[[manifest.py<br/>42 ตาราง]] --> S01
    SRC --> S01[01_discover<br/>อ่านโครงสร้าง]
    S01 --> SCH[/_out/schema/*.json/]
    S00[00_create_db<br/>ฐาน · schema · meta] --> TGT
    SCH --> S02[02_create_raw_tables<br/>DDL]
    S02 --> TGT
    SRC --> S03[03_load_raw<br/>≤ 50k แถว / batch]
    SCH --> S03
    S03 <--> META[(meta.load_state<br/>คีย์ล่าสุด · watermark)]
    S03 --> TGT[(_db1_ (ทดสอบ)<br/>raw_itec · raw_crm · raw_k2<br/>raw_itos · raw_d365 · stg)]
    TGT --> S04[04_validate<br/>นับแถว · คีย์ซ้ำ]
    S04 --> NEXT[CLEAN → IDENTITY → SSOT<br/>scripts/ssot/cleanse.py]
```

| ขั้น | ไฟล์ | ทำอะไร | แตะเครื่อง 250? |
|---|---|---|---|
| 00 | `00_create_db.py` | สร้างschema `raw_<bu>` · `stg` · `meta` และตารางควบคุม | เฉพาะตอนใส่ `--apply` |
| 01 | `01_discover.py` | อ่านคอลัมน์ · ชนิด · PK · จำนวนแถวของต้นทาง → `_out/schema/` | ไม่ |
| 02 | `02_create_raw_tables.py` | สร้าง DDL จากผล 01 → `_out/ddl_phase1a.sql` | เฉพาะตอนใส่ `--apply` |
| 03 | `03_load_raw.py` | ดึงต้นทางทีละ batch เขียนเข้า raw/stg พร้อมบันทึกสถานะ | ใช่ (`--probe` / `--dry-run` ไม่แตะ) |
| 04 | `04_validate.py` | นับแถวเทียบต้นทาง · ตรวจคีย์ซ้ำ/ว่าง → `meta.validate_result` | อ่าน + บันทึกผล |
| – | `run_phase1a.py` | รัน 03 → 04 ทุก BU ตามลำดับ · ใช้ตอนตั้งรอบ 00:00 · `--plan` ดูประมาณเวลา | ใช่ |
| – | `manifest.py` | รายการตาราง · คีย์ · เงื่อนไขกรอง · โหมด (แก้ไฟล์นี้ที่เดียว) | – |
| – | `lib.py` | ต่อฐาน · SQL keyset · แปลงชนิดคอลัมน์ · guard ห้ามเขียนผิดฐาน | – |

## ลำดับการรันครั้งแรก

```powershell
# 0) ตั้ง credential ของเครื่อง 250 ครั้งเดียว (ห้ามเขียนรหัสลงไฟล์ใดๆ)
[Environment]::SetEnvironmentVariable('SSOT_TEST_USER','...','User')
[Environment]::SetEnvironmentVariable('SSOT_TEST_PWD','...','User')

python scripts/ssot/ingest/01_discover.py                 # อ่านโครงสร้างต้นทาง
python scripts/ssot/ingest/03_load_raw.py --probe         # ลองอ่าน batch แรกทุกตาราง (ไม่เขียน)
python scripts/ssot/ingest/00_create_db.py                # ดู SQL ก่อน
python scripts/ssot/ingest/02_create_raw_tables.py        # ดู DDL ใน _out/ddl_phase1a.sql
# --- หลังอนุมัติแผน ---
python scripts/ssot/ingest/00_create_db.py --apply
python scripts/ssot/ingest/02_create_raw_tables.py --apply
python scripts/ssot/ingest/03_load_raw.py --bu k2         # เริ่มจากระบบเล็ก
python scripts/ssot/ingest/04_validate.py --bu k2
python scripts/ssot/ingest/run_phase1a.py                 # ที่เหลือทั้งหมด
```

## โหลดอย่างไร (03_load_raw)

**Keyset paging**: อ่าน `TOP 50000 … WHERE คีย์ > คีย์ล่าสุด ORDER BY คีย์` ไม่ใช้ OFFSET เพราะช้าลงเรื่อยๆ ตามจำนวนหน้า
- **คีย์**: ใช้ PK จาก 01_discover หรือที่ระบุใน manifest (ITOS ผ่าน linked server ไม่ส่ง PK มา เลยต้องระบุเอง)
- **บรรทัดบิล ITEC** (`SellItem`, `CNCusItem`): PK ยาว 14–16 คอลัมน์ จึงตัดหน้าตามบิล `(ID, Branch)` ด้วย `TOP 48000 WITH TIES` ทำให้บิลหนึ่งไม่ถูกตัดกลาง batch
- **Transaction**: แถวของ batch กับ `meta.load_state.last_key` commit พร้อมกัน ถ้าหยุดหรือพังกลางทาง รันคำสั่งเดิมซ้ำก็ทำต่อจาก batch ถัดไปได้เลย
- **Log**: ทุก batch ลง `meta.load_log` (จำนวนแถว · เวลาอ่าน · เวลาเขียน)

| โหมด | ใช้กับ | วิธี |
|---|---|---|
| `full` | โหลดครั้งแรกของตารางใหญ่ | ล้าง raw → keyset เขียนตรง → จบแล้วจำ watermark สูงสุด |
| `incr` | คืนถัดไป ตารางที่มี `UTime` / `updated_at` / `created_at` / `SysCreatedDateTime` | อ่านแถวที่ watermark ≥ ค่าล่าสุด − 1 วัน → `stg` → ลบคีย์เดิมใน raw → insert |
| `append` | ตารางที่มีแต่แถวใหม่ (CRM orders) | อ่านต่อจากคีย์ล่าสุด |
| `snapshot` | ตารางเล็ก · K2/ITOS ที่ไม่มีคอลัมน์อัปเดตที่เชื่อได้ | โหลดทั้งตารางเข้า `stg` แล้วสลับเข้า raw ใน transaction เดียว (raw ไม่ว่างระหว่างโหลด) |

## กติกา

- **ต้นทาง**: อ่านอย่างเดียว · ใช้ `WITH (NOLOCK)` ยกเว้น linked server · ระบุคอลัมน์ทุกครั้ง (ไม่มี `SELECT *`) · ไม่เกิน 50,000 แถวต่อครั้ง
- **ปลายทาง**: account admin ของเครื่อง 250 สร้างฐานใหม่ไม่ได้ · เขียนได้เฉพาะฐาน `_db1_…` และใช้เฉพาะ schema ของเรา ส่วนฐานอื่นบนเครื่องอ่านได้อย่างเดียว `lib.target_connect` บังคับข้อนี้ไว้ ถ้าต่อผิดฐานจะหยุดทันที
- **Credential**: อ่านจาก env เท่านั้น (`SSOT_*` · `ITEC_*` · `CRM_*` · `K2_*` · `FO_*`) ห้ามใส่รหัสในโค้ด โน้ต หรือ git
- **ITEC `Customer2` / `Cus2Address`**: ถูก mask อีกครั้งตั้งแต่ 16 พ.ย. 2026 manifest จึงติด `wait` ไว้และโหลดจะข้ามตารางนี้ เมื่อได้สิทธิ์ UNMASK แล้วรัน `--table Customer2 --include-waiting` ห้ามหาทางเลี่ยง mask
- **ข้อมูลส่วนบุคคล**: `_out/` เก็บแค่ metadata, DDL และผลตรวจ ไม่มีข้อมูลลูกค้า และถูก gitignore แล้ว ข้อมูลลูกค้าอยู่ในฐาน 250 เท่านั้น
- **ช่วงข้อมูล**: ITEC เอาเฉพาะยอดขายตั้งแต่ 2023 (`Sell.DocDate`) · D365 เอาเฉพาะ `SysCompanyId` dou7 + bnn

## ผลทดสอบอ่านต้นทาง (16 พ.ย. 2026 · `--probe`)

| ระบบ | เวลาต่อ batch 50k | หมายเหตุ |
|---|---|---|
| ITEC | 1–11 วินาที | `SellItem` 8 วินาที (กรองบิลตั้งแต่ 2023 ผ่าน EXISTS) |
| CRM | 1–4 วินาที | ต้องเปิด VPN |
| K2 | 1–13 วินาที | |
| ITOS | **19–96 วินาที** | linked server ดึงข้อมูลมาเรียงฝั่ง K2 ถ้าช้าเกินไปให้ลองเปลี่ยนเป็น `OPENQUERY` |
| D365 | 0–3 วินาที | dou7 + bnn: ลูกค้า 15,040 · สินค้า 10,577 |

## ยังต้องทำ / ข้อควรรู้

- **incr ของ ITEC**: ตอนนี้กรองด้วย `UTime ≥` แต่ยังเดินตามคีย์ ถ้ามีแถวเปลี่ยนน้อย จะต้องสแกนทั้งตาราง ควรตรวจว่ามี index บน `UTime` ไหม ถ้าไม่มี ให้เปลี่ยนไปเดินตาม `UTime`
- **incr มองไม่เห็นแถวที่ถูกลบที่ต้นทาง**: ควรทำ snapshot หรือ full เต็มเป็นระยะ เช่น เดือนละครั้ง
- **ปลายทางสุดท้ายเป็น MySQL** (PC on-prem) แต่ตอนนี้ทดสอบบน SQL Server เครื่อง 250 ส่วนที่ผูกกับปลายทางอยู่ที่ `target_type` / `target_connect` และ SQL ใน 00/02/03
- **ITOS**: ยังหาตาราง master ของสาขาและสินค้าไม่เจอ (`M_COMPANYBRANCH`, `M_PRODUCT` ไม่มีใน ILOAN_DATASOURCE)
