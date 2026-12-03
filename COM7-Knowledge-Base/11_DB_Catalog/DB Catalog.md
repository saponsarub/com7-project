# DB Catalog

**แผนที่ฐานข้อมูลทุกระบบแบบ offline** — เขียน query / วางแผน join / ระวังกับดักได้ **โดยไม่ต้องต่อฐานจริง**
เตรียมไว้เผื่ออนาคตไม่ได้รับอนุญาตให้ต่อฐานตรง · snapshot **2026-11-18** · ต่อฐานด้วยสิทธิ์อ่านอย่างเดียว · ไม่มีข้อมูลส่วนบุคคลในชุดนี้

---

## โครงโฟลเดอร์ `11_DB_Catalog/`

```
11_DB_Catalog/
├── DB Catalog.md              ← หน้านี้ (สารบัญ · แผนที่คีย์ · กติกา)
├── Metric Dictionary.md       ← ตัวเลขไหนเอาจากตารางไหน กรองอะไร (จากงานเก่า + ที่มา)
├── Join Rules.md              ← กฎ join ทั้งหมด: ภายในแต่ละฐาน · ข้ามระบบ · ทำความสะอาดคีย์ · อัตรา join ติด
├── Retail - ITEC-Rep/   Retail - ITEC-MIS/   Retail - CRM/
├── UFUND - K2/          UFUND - ITOS/
├── ERP - D365 syndpdev001/   ERP - D365 PROJECT_1/
├── EV - GI Core/        EV - EV7 Taxi DB/
│     ├── <ระบบ> - Query Guide.md        (เขียนเอง)   ตารางหลัก · join · กับดัก · ตัวอย่าง SQL
│     ├── <ระบบ> - Schema Reference.md   (generate)   ทุกคอลัมน์ของตารางสำคัญ + profile
│     ├── <ระบบ> - Lookups.md            (generate)   ตารางรหัส
│     ├── dictionary / cookbook เชิงลึกเดิมของระบบนั้น (เช่น K2 - Payment & Invoice · D365 - Transaction_FO Dictionary)
│     └── _data/   tables.csv · columns.csv · fks.csv · indexes.csv · views.sql · profile.csv · lookups/ · meta.json
└── _archive/                  ← ไฟล์ดิบรุ่นเก่า (ส.ค.–พ.ย.) ก่อนมีชุดนี้
```
โน้ตภาพรวมระบบ (Overview · ธุรกิจ · โครงการ) ยังอยู่ที่ `02_System` / `01_Business` / `06_Project` ตามเดิม

## ใช้ยังไง

| อยากรู้ | เปิด |
|---|---|
| **ตัวเลขนี้เอาจากไหน** — ยอดขายต้องกรองอะไร · ยอดคงค้างตารางไหน · จ่ายล่าสุดคอลัมน์ไหน (สกัดจากงานเก่า + ที่มา) | **[[Metric Dictionary]]** |
| **join อะไรกับอะไร** · คีย์ผสม · อัตรา join ติด · เชื่อมข้ามระบบ · ทำความสะอาดคีย์ | **[[Join Rules]]** |
| ต้องใช้ตารางไหน · ต้องกรองอะไร · กับดัก · ตัวอย่าง query | **`<ระบบ> - Query Guide`** (เขียนด้วยมือ) |
| คอลัมน์ทั้งหมดของตารางสำคัญ · ชนิด · % ว่าง · ค่าที่พบ / ช่วงค่า / รูปแบบ | `<ระบบ> - Schema Reference` (สร้างอัตโนมัติ) |
| รหัสสถานะ / ประเภท / ยี่ห้อ / ธนาคาร แปลว่าอะไร | `<ระบบ> - Lookups` (สร้างอัตโนมัติ) |
| ตาราง/คอลัมน์/index ที่ไม่อยู่ในโน้ต (ทุกตารางของทุกฐาน) | `<BU - ฐาน>/_data/tables.csv` · `columns.csv` · `fks.csv` · `indexes.csv` · `views.sql` (grep ได้) |
| ตัวเลข profile ดิบ | `<BU - ฐาน>/_data/profile.csv` · `lookups/*.csv` |

**สร้าง / อัปเดตใหม่** (ต้องต่อฐานได้ · อ่านอย่างเดียว · เบา): `python scripts/dbdoc/catalog.py` → `python scripts/dbdoc/profile.py` → `python scripts/dbdoc/render_md.py` · ใส่ `--db <ชื่อ>` เพื่อทำฐานเดียว · Query Guide ไม่ถูกเขียนทับ

---

## ฐานทั้งหมด

| ระบบ | ฐาน · engine | ขนาด | Query Guide | Schema | Lookups |
|---|---|---|---|---|---|
| ITEC-Rep (ค้าปลีก BaNANA · Studio7) | SQL Server 2017 · `SSSynced50` | 472 ตาราง · ~8.3B แถว | [[ITEC-Rep - Query Guide]] | [[ITEC-Rep - Schema Reference\|schema]] | [[ITEC-Rep - Lookups\|lookups]] |
| ITEC-MIS (view สรุปบนเครื่อง 250) | SQL Server 2025 · view `rpt.*` `ci.*` | 25 view | [[ITEC-MIS - Query Guide]] | [[ITEC-MIS - Schema Reference\|schema]] | – |
| CRM · 7Club | Aurora MySQL 8 · `crm_pool_prod` (ต้อง VPN) | 14 ตาราง · ~100M แถว | [[CRM - Query Guide]] | [[CRM - Schema Reference\|schema]] | – |
| K2 · UFUND เดิม | SQL Server · `HPCOM7` | 545 ตาราง · 166 view | [[K2 - Query Guide]] | [[K2 - Schema Reference\|schema]] | [[K2 - Lookups\|lookups]] |
| ITOS · UFUND ใหม่ | ผ่าน linked server ของ K2 · `ILOAN_DATASOURCE` | 301 ตาราง · 15 view | [[ITOS - Query Guide]] | [[ITOS - Schema Reference\|schema]] | – |
| D365 F&O ต้นทาง | SQL Server · `syndpdev001` | 75 ตาราง · ~2.5B แถว | [[D365 syndpdev001 - Query Guide]] | [[D365 syndpdev001 - Schema Reference\|schema]] | – |
| D365 เรียบเรียงแล้ว | SQL Server · `PROJECT_1` | 87 ตาราง (`Transaction_FO` 285M) | [[D365 PROJECT_1 - Query Guide]] | [[D365 PROJECT_1 - Schema Reference\|schema]] | [[D365 PROJECT_1 - Lookups\|lookups]] |
| GI Core (Aion · แท็กซี่ EV7 ต้นน้ำ) | MySQL 8 · `aion` (DigitalOcean) | 222 ตาราง · 1.2M แถว | [[GI Core - Query Guide]] | [[GI Core - Schema Reference\|schema]] | [[GI Core - Lookups\|lookups]] |
| EV7 Taxi DB (สัญญา · งวด · GPS) | SQL Server 2019 · `EV7` | 50 ตาราง · 48M แถว | [[EV7 Taxi DB - Query Guide]] | [[EV7 Taxi DB - Schema Reference\|schema]] | [[EV7 Taxi DB - Lookups\|lookups]] |

การต่อ (เมื่อได้รับอนุญาต): `scripts/db.py` profile `itec` · `itec_mis` · `crm` · `k2` · `fo` · `fo_raw` · `evgi` · `ev7` — รหัสผ่านจาก env เท่านั้น

---

## เชื่อมข้ามระบบ — คีย์ที่ใช้ได้

```
CRM members.member_id ═══ ITEC Customer2.CRMID           (98.7% เจอ · 13 พ.ย.)
CRM members.itec_cuscode ═ ITEC Customer2.CusCode ── Cus2Sell ── Sell (ID, Branch)
CRM member_auth.identity_no ┐
ITEC Customer2.CitizenNo/TaxNo ├─ เลขบัตร 13 หลัก (checksum) ── K2 PERSON.TAX_ID ── ITOS M_CUST_CUSTOMER.IDENTITY_NO
GI Core customers.IdentityCard ┘                                                  EV7 EV7_CUSTOMER_OPERATION.identitycard
GI Core taxi.id_taxi ═══ EV7 EV7_CUSTOMER_OPERATION.id_taxi   (2,843 / 2,844)
D365 tm_Item.ReferenceId ═ ITEC Product.Product           (com7 97% · bnn 76% · dou7 56%)
ITOS S_ASSET.ASSET_SERIALNO / ASSET_IMEI ═ ITEC SellItem.Serial   [ยังไม่วัด]
CRM order_payment_info.sell_id + sell_branch_id ═ ITEC Sell.ID + Branch   [อนุมาน · ยังไม่วัด]
```

| คีย์ | ใช้ยังไง | ระวัง |
|---|---|---|
| **เลขบัตร** | ทำให้เป็นตัวเลข 13 หลัก + ตรวจ checksum ก่อน join | ITEC ถูก mask (16 พ.ย.) · CRM ซ่อน `citizen_no` (เห็นแค่ `member_auth`) · GI Core มี 27% · นิติบุคคลใช้เลขผู้เสียภาษีขึ้นต้น `0` — แยกก่อน |
| **มือถือ** | ตัดอักขระที่ไม่ใช่ตัวเลข · `+66` → `0` · ต้องตรง `0[689]` + 8 หลัก · **ใช้คู่กับชื่อเสมอ** | เบอร์ที่ ≥ 5 ชื่อใช้ร่วม (ร้าน/พนักงานกรอกแทน) ห้ามใช้ |
| **อีเมล** | ตัวเล็ก + trim · ใช้คู่กับชื่อ | GI Core ใช้ไม่ได้ (อีเมลบริษัทแทนช่องว่าง) · CRM `@comseven.com` = พนักงาน |
| **ชื่อ** | แยกคำนำหน้า (คุณ · นาย · Mr.) ออกจากชื่อ แต่เก็บไว้ใน `title` (เพศ/สถานะสมรส) · แยกไทย/อังกฤษ | **ชื่ออย่างเดียวห้ามรวม** |
| **วันเกิด** | เก็บตามที่กรอก ไม่ clean (แปลงแค่ พ.ศ. → ค.ศ.) | 1 ม.ค. ไม่ใช้เป็นคีย์จับคู่ (อาจเป็นค่า default) |

กติกาจับคู่คนเต็ม → [[Master Customer - Profile & Matching]] · [[Customer Identity]]

---

## กติกาทุกฐาน

1. **อ่านอย่างเดียว** · ไม่ `SELECT *` บนตารางใหญ่หรือตารางที่มีไฟล์ (K2 `PERSON` / `IMAGE_FILE` หลาย TB · EV7 `EV7_DOCUMENT_OPERATION`)
2. **SQL Server**: `WITH (NOLOCK)` · นับแถวด้วย `sys.partitions` ไม่ใช่ `COUNT(*)` บนตารางใหญ่ · ใส่ช่วงวันที่ / `TOP` เสมอ
3. **MySQL**: ไม่มี `NOLOCK` · ใช้ `LIMIT` · คำสงวน (`lead`, `groups`, `rank` …) ครอบ backtick
4. **ข้อมูลส่วนบุคคล** (🔒 ในโน้ต schema): ดึงเท่าที่จำเป็น · คีย์ต้อง hash (HMAC) ก่อนเก็บ · ห้ามเลี่ยงการ mask → [[Consent & PDPA]]
5. **เลขบัตรเครดิต** (ITEC-MIS `raw_bank_trans` / ตารางรับบัตร) อยู่ใต้ PCI-DSS — ห้ามดึงเข้าที่อื่น
6. ตัวเลข profile มาจาก**ตัวอย่าง ≤ 20,000 แถว** — ใช้บอกลักษณะข้อมูล ไม่ใช่ยอดจริง · ยอดจริงต้อง query

[[System Inventory]] · [[Source Inventory]] · [[SQL & Source Schemas]] · [[Data Standardization & Quality]]
