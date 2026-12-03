# COM7 Data Knowledge Base

บันทึกงานข้อมูลของ **บริษัท คอมเซเว่น จำกัด (มหาชน)** — โครงการ Centralized Data Lake / SSOT

> **2026-11-10:** SSOT ย้ายจาก AWS มาเป็น **เครื่อง PC on-prem + MySQL** (AWS ไม่ผ่าน POC/งบ — ปิดและลบแล้ว) · concept เดิม → [[Current Status]] · โน้ตกลุ่ม AWS (04_DataLake, 05_ETL) เก็บไว้เป็นประวัติ

**โน้ตระบบต้นทางแยกโฟลเดอร์ตามธุรกิจ** · ชื่อไฟล์ขึ้นต้นด้วยชื่อระบบ เช่น `K2 - Data Dictionary`

---

## หาอะไร เปิดตรงไหน

> **เขียน query / หาว่าต้อง join อะไร โดยไม่ต้องต่อฐาน → [[DB Catalog]]** (`11_DB_Catalog/`) — [[Metric Dictionary]] · [[Join Rules]] · Query Guide · Schema Reference · Lookups ครบ 9 ฐาน แยกโฟลเดอร์ตาม BU (snapshot 2026-11-18)

### ระบบต้นทาง — `02_System`

| อยากรู้ | เปิด |
|---|---|
| ระบบไหนเก็บอะไร ใครดูแล | [[System Inventory]] |
| **ฟิลด์ใน K2 หมายถึงอะไร** | [[K2 - Data Dictionary]] |
| ตาราง K2 มีอะไรบ้าง ตัวไหนใช้จริง | [[K2 - Table Inventory]] · [[K2 Overview]] |
| **ขอที่อยู่ / ชื่อ / สัญญาของลูกค้า K2** | [[K2 - Query Cookbook]] |
| ลูกค้าและที่อยู่เก็บยังไง | [[K2 - Customer & Address]] |
| สัญญาและบัญชี | [[K2 - Contract & Account]] |
| ใบแจ้งหนี้และการรับชำระ | [[K2 - Payment & Invoice]] |
| งานติดตามหนี้ / OD | [[K2 - Collection & OD]] |
| รหัสสถานะ · จังหวัด · แบรนด์ | [[K2 - Master & Setup]] |
| **ฟิลด์ใน CRM / ระบบสมาชิก** | [[CRM - Data Dictionary]] · [[CRM Overview]] |
| **ฟิลด์ใน ITEC (ค้าปลีก)** | [[ITEC-MIS - Data Dictionary]] |
| **ดึงยอดขาย / หาสินค้า / หาสาขา ITEC** | [[ITEC-MIS - Query Cookbook]] |
| ระบบค้าปลีก ITEC | [[ITEC Overview]] |
| ระบบสินเชื่อ ITOS | [[ITOS Overview]] |
| **หาจังหวัด/อำเภอ/ตำบล ของลูกหนี้ ITOS** | [[ITOS - Address & Geography]] |
| **query ITOS — อยากได้อะไร ใช้ตารางไหน** | [[ITOS - Query Cookbook]] |
| **ขนาดข้อมูล K2 + ITOS ถ้าย้ายไป S3 (Parquet · ไฟล์ฝัง 7 TB)** | [[K2 + ITOS - Storage Sizing]] |
| ระบบฝั่ง EV | [[EV System Landscape]] |
| ระบบที่ยังรู้น้อย (D365 · SAP B1 · iCare · Tech Trade · Synapse) | [[Other Systems]] |
| **iCare Insurance ขายอะไร · เก็บข้อมูลอะไร** | [[iCare Insurance (ICI)]] |
| **iCare vs Smart Care vs iCare Insurance ต่างกันยังไง** | [[Smart Care Service]] |
| **ระบบซ่อม/เคลมของ iCare เก็บข้อมูลที่ไหน ใช้คีย์อะไร** | [[ICS (iCare Service)]] |

### ธุรกิจ — `01_Business`

| อยากรู้ | เปิด |
|---|---|
| กลุ่ม COM7 มีบริษัท / ธุรกิจ / แบรนด์อะไรบ้าง | [[Group Structure]] |
| ธุรกิจเช่าซื้อ UFUND | [[UFUND]] |
| ธุรกิจค้าปลีก | [[Retail]] |
| ธุรกิจ EV | [[EV Business]] |

### กฎและงานประจำ

| อยากรู้ | เปิด |
|---|---|
| กติกาธุรกิจของ K2 (OD · สถานะ · การนับงวด) | [[K2 - Business Rules]] |
| ค่าเบี้ยปรับ / ค่าติดตามคิดยังไง | [[K2 - Fee Policy]] |
| **คัดสัญญาเพื่อบอกเลิก** ยังไง | [[K2 - OD6 Selection Logic]] |
| ไฟล์ OD6 ที่ส่งทีมติดตามจริง | [[OD6 Collection Delivery]] |
| ทำงานออกหนังสือบอกเลิกให้อัตโนมัติ (ร่างบน AWS — ต้องออกแบบใหม่) | [[K2 Termination Automation]] |
| กรอกหนังสือบอกเลิกสัญญา เอาข้อมูลจากไหน | [[K2 - Termination Letter Mapping]] |

### ข้อมูลและ Data Lake — `03_Data` · `04_DataLake` · `05_ETL`

| อยากรู้ | เปิด |
|---|---|
| ลูกค้าซ้ำ แก้ยังไง | [[Customer Identity]] |
| PDPA / consent | [[Consent & PDPA]] |
| ข้อมูลแต่ละระบบไม่เป็นมาตรฐานเดียวกัน | [[Data Standardization & Quality]] |
| ฟิลด์ลูกค้าที่ต้องการ มีใน K2 ไหม | [[K2 Customer Field Survey]] |
| **ฟิลด์ลูกค้าที่ต้องการ มีใน CRM ไหม** | [[CRM Customer Field Survey]] |
| ฟิลด์ค้าปลีกที่ต้องการ มีใน ITEC ไหม | [[ITEC Data Requirement Survey]] |
| UFUND เข้า Customer 360 ยังไง | [[UFUND in Customer 360]] |
| **SSOT ตอนนี้ไปทางไหน (PC + MySQL) · ทำไมเลิก AWS** | [[Current Status]] · [[Decisions\|D-21]] |
| **AWS Data Lake ที่ปิดไปแล้ว: สำรองอะไรไว้ · ลบอะไร** | [[AWS Data Lake - Backup & Shutdown 2026-10]] |
| **แต่ละชั้น bronze/silver/gold ทำอะไร · หน้าตาข้อมูล · ชีต · ADLS** | [[AWS Data Lake - Pipeline & Data Layers]] |
| **ต่อฐาน CRM (MySQL ผ่าน Outline VPN)** | [[CRM Customer Field Survey]] |
| **สเปกเครื่อง PC ที่สั่งซื้อ + ความเสี่ยง** | [[SSOT PC Server Spec]] |
| **ITEC ตัวหลักใหม่ (Rep · SSSynced50) — ตาราง · ลูกค้า · เชื่อม CRM** | [[ITEC-Rep Overview]] |
| _ประวัติ (AWS ยกเลิกแล้ว)_ — สถาปัตยกรรม AWS | [[Architecture]] · [[AWS Services]] |
| _ประวัติ_ — Redshift | [[Redshift]] |
| _ประวัติ_ — Glue Crawler / โครงสร้าง S3 | [[Glue Crawler]] |
| _ประวัติ_ — เชื่อมเครือข่าย on-prem ↔ AWS | [[Network & VPN]] |
| _ประวัติ_ — เขียน Glue job | [[ETL & Spark]] |
| _ประวัติ_ — Glue ต่อ MSSQL · Client VPN vs Site-to-Site | [[Glue Connectivity]] |
| **ย้ายข้อมูลจาก ADLS Gen2 / Azure Synapse ลง S3 · ทุกวิธี** | [[ADLS Gen2 to S3]] |
| **ADLS → S3 แบบคลิกผ่าน console + ค่าใช้จ่าย** | [[ADLS Gen2 to S3 - Console Runbook]] |
| **ทดสอบ Glue อ่าน ADLS (container staging)** | [[ADLS Gen2 to S3 - Glue Pilot (staging)]] |
| **แผน EV7 Taxi tracking รายคัน (map matching · ตัดสัญญาณ · realtime)** | [[EV7 Taxi Tracking Map]] |
| **สร้าง/เทรน/ใช้งาน AI — แชตบอต · tool · RAG · fine-tune (รวมทุกเรื่อง)** | [[AI-ML Index]] |
| **ถามตอบภาษาไทยเรื่องรถแท็กซี่ (notebook Kaggle)** | [[EV7 Taxi - Q&A Notebook (Kaggle)]] |
| **ประชุม Manager 12 ต.ค. — แนวทางทีม** | [[2026-10-12 Manager แนวทางทีม]] |
| _ประวัติ_ — ทบทวนราคา AWS Data Lake (ไม่ได้ไปต่อ) | [[AWS Data Lake Proposal Review 2026-10]] |
| _ประวัติ_ — Glue job ใน ap-southeast-7 (ลบแล้ว) | [[Glue Jobs (ap-southeast-7)]] |
| รวมข้อมูล collection K2 + ITOS | [[Collection Union (K2 + ITOS)]] |
| **แพ็ก Lambda ยังไง ทำไมต้อง build บน Linux** | [[Google Sheet to S3 (Lambda)]] |
| อ่านโค้ด Lambda ทีละฟังก์ชัน | `docs/googlesheet-to-s3.md` → [[Google Sheet to S3 (Lambda)]] |
| **flow เต็ม + แผนล่วงหน้าของ pipeline ชีต** | [[Google Sheet Pipeline]] |
| **ตรวจว่า DMS full-load จบจริง · นับแถว Parquet โดยไม่อ่านข้อมูล** | [[DMS Full Load Validation (Lambda)]] |
| **DMS เป็น full load จะหา change ยังไง · ผังจากทีม Data Engineering** | [[Snapshot Change Detection (ITEC DMS)]] |
| **Reconcile pipeline (Terraform) — ทำให้ Iceberg ตรงกับ SQL Server โดยไม่มี CDC** | [[Reconcile Pipeline - Overview]] |
| **arg / ตัวแปรแต่ละตัวมาจากไหน · sys.argv ของ Glue เก็บที่ไหน** | [[Reconcile Pipeline - Arguments & Variables]] |
| deploy / ทดสอบ / ลบ reconcile pipeline · ปัญหาที่เจอ | [[Reconcile Pipeline - Runbook]] |
| **ย้าย logic จำแนกสินค้า ITEC จาก SQL ไป pandas / Spark** | [[ITEC Item Category Mapping (SQL to Python)]] |
| **งานจัดหมวดสินค้า ITEC — เริ่มที่นี่** | [[ITEC Category Toolkit]] |
| **อธิบาย notebook ทีละ cell · YAML คืออะไร · ใช้โมเดลอะไร ทำไม** | [[ITEC Category Toolkit]] |
| **fine-tune backbone · พิสูจน์ว่าคุ้มไหม** | [[ITEC Category Model (ML)]] |
| **ควรเพิ่ม/ลด flag ตัวไหน · กอง Accessory 31.6% แก้ยังไง** | [[ITEC Item Category Mapping (SQL to Python)]] |

### สถานะ · ปัญหา · อ้างอิง

| อยากรู้ | เปิด |
|---|---|
| ตอนนี้โครงการถึงไหน | [[Current Status]] |
| **ผลงานแรกให้ CBO: map ลูกค้าแต่ละ BU + customer main (ธ.ค. 2026)** | [[Customer Main MVP]] |
| ตกลงอะไรไปแล้ว | [[Decisions]] |
| **ติดอะไรอยู่ ใครต้องตอบ** | [[Issue Index]] |
| ความเสี่ยงระดับโครงการ | [[Open Questions & Risks]] |
| ศัพท์นี้แปลว่าอะไร | [[Glossary]] |
| ใครดูแลอะไร | [[People & Teams]] |
| ข้อมูลใน vault มาจากไหน | [[Source Inventory]] |
| **library ไหนใช้ทำอะไร · เลือกยังไง** | [[Python Libraries]] |
| **ใช้ git/GitHub ยังไง · SSH 2 บัญชี · แก้ตอน push ไม่ผ่าน** | [[Git & GitHub]] |
| **ทำ dashboard Power BI · แก้ .pbip ด้วยโค้ด · สี CI · กับดัก TMDL/DAX** | [[Power BI PBIP Cookbook]] |
| **ตั้งเครื่องใหม่ · pip · ODBC · env · GPU · Colab** | [[Environment Setup]] |
| **จัดหมวดหมู่สินค้า ITEC ใหม่ · 29 Main / 98 Sub** | [[ITEC Product Dimension]] |
| บันทึกประชุม | [[Meeting Index]] |
| ของเก่าที่เลิกใช้ | [[Archive]] |

---

## โครงสร้างโฟลเดอร์

```
00_Home/        Home · Current Status · Glossary
01_Business/    Group Structure · UFUND · Retail · EV Business
02_System/      System Inventory
                ├── UFUND (K2 + ITOS)/    K2 Overview · K2 - *.md (12) · ITOS Overview
                │                         ITOS - Address & Geography · ITOS - Query Cookbook
                ├── Retail (ITEC + CRM)/  ITEC Overview · ITEC - Data Dictionary · ITEC - Query Cookbook
                │                         CRM Overview · CRM - Data Dictionary
                ├── EV/                   EV Systems
                ├── TBD/                  Other Systems · iCare Insurance (ICI) · Smart Care Service
│                         ICS (iCare Service)
                └── _raw/                 ไฟล์ดิบ · sample ที่ mask แล้ว
03_Data/        Customer Identity · Consent & PDPA · Data Standardization · Customer 360 · K2 Field Survey
04_DataLake/    Architecture · AWS Services · Network & VPN · Decisions · Redshift · Glue Crawler
                Snapshot Change Detection (ITEC DMS)
                └── Reconcile Pipeline (Terraform)/  Overview · Arguments & Variables · Source Simulator
                                                     Terraform Modules · Glue Jobs · Orchestration & Alerts · Runbook
05_ETL/         ETL & Spark · Collection Union (K2 + ITOS) · Google Sheet to S3 (Lambda)
                ITEC Item Category Mapping (SQL to Python)
                ITEC Flag & Category Review Guide · ITEC Category Toolkit
                ITEC Model - Notebook Explained
                ITEC Model - Fine-tune Design
                Google Sheet to S3 - Code Walkthrough
                DMS Full Load Validation (Lambda) · ADLS Gen2 to S3 (+ Console Runbook)
06_Project/     K2 + ITOS Integration · GI + EV7 → 7Club · OD6 Collection Delivery
                Data Framework Scope · SSOT Roadmap · K2 Termination Automation
                Google Sheet Pipeline · Warehouse Consultant Data Request
                ITOS Flood Waiver 2026-09
07_Meeting/     บันทึกประชุม (ภาษาไทย)
08_Reference/   Source Inventory · People & Teams · SQL & Source Schemas · Python Libraries · Git & GitHub
                Analytics & AI · Athena Benchmark · EV China Benchmark
                Power BI PBIP Cookbook · Environment Setup
09_Issues/      คำถามที่ยังไม่มีคำตอบ · งานค้าง · ความเสี่ยง
10_AI-ML/       AI-ML Index · How AI Assistant Works · Train vs Prompting · Text-to-SQL Fine-tune
                EV7 Taxi Q&A Notebook / Design · ITEC Model - Run on EC2 · BaNANA IT AI Assistant
11_DB_Catalog/  DB Catalog · Metric Dictionary · Join Rules
                ต่อฐาน: Retail (ITEC-Rep · ITEC-MIS · CRM) · UFUND (K2 · ITOS) · ERP (D365 ×2) · EV (GI Core · EV7)
                แต่ละฐาน = Query Guide · Schema Reference · Lookups · dictionary/cookbook เดิม · _data/ (CSV)
99_Archive/     ของเก่าที่เลิกใช้แล้ว
```

| ธุรกิจ | ระบบต้นทาง | โฟลเดอร์ |
|---|---|---|
| [[UFUND]] — เช่าซื้อ IT | K2 · ITOS | `02_System/UFUND (K2 + ITOS)/` |
| [[Retail]] — ค้าปลีก IT | ITEC · CRM | `02_System/Retail (ITEC + CRM)/` |
| [[EV Business]] — รถไฟฟ้า | Ev7core · Ev7 tracking · GI Core · 365 · **K2** | `02_System/EV/` |
| ยังไม่ระบุ | D365 · SAP B1 · Tech Trade · Synapse · iCare Insurance · Smart Care | `02_System/TBD/` |

> **K2 อยู่ 2 ธุรกิจ** — ไฟล์เก็บไว้ใต้ UFUND เพราะเป็นเจ้าของหลัก แต่ทำใบแจ้งหนี้/บิลค้าง/ค่าปรับจราจรให้ EV ด้วย → [[EV System Landscape]]

---

## กติกาการเขียนโน้ต

| กติกา | หมายความว่า |
|---|---|
| **โน้ตความรู้เก็บเฉพาะเนื้อหา** | คำถามที่ยังไม่มีคำตอบ · สถานะงาน · ใครรับผิดชอบ → ไปที่ `09_Issues` |
| **บอกที่มาได้เสมอ** | ข้อความปกติ = มาจากเอกสาร/ฐานข้อมูลจริง · `[อนุมาน]` = สรุปเอง |
| **ไม่มีหลักฐาน เขียนว่าไม่รู้** | ห้ามเดา |
| **ภาษา** | ชื่อไฟล์และหัวข้อเป็นอังกฤษ · คำอธิบายเป็นไทย · บันทึกประชุมเป็นไทยทั้งหมด |
| **ทุกโน้ตต้องมีลิงก์เข้าและออก** | จบด้วยหัวข้อ "เชื่อมกับโน้ตอื่น" |

> **บทเรียน:** vault เวอร์ชันแรกมีข้อมูลผิดเพราะไปอ้างไฟล์สรุปที่ AI เขียนเอง ทำให้ตัวเลขอย่าง "1,000 สาขา" หลุดเข้ามาทั้งที่ไม่มีในเอกสารจริง — **อ้างเฉพาะเอกสารต้นทาง**

---

## ตัวเลขที่ยืนยันแล้ว

| | ค่า | ที่มา |
|---|---|---|
| Region เป้าหมาย | ap-southeast-7 (Bangkok) | AWS Proposal |
| ขนาด lake | 30 TB | AWS Proposal |
| ข้อมูลเข้า / ออก | ~50 GB/วัน · ~1 TB/วัน | AWS Proposal |
| Pipeline | ~30 เส้น | AWS Proposal |
| Survey เสร็จ | 2 จาก 11 ระบบ (ITEC · K2) | Project Timeline |
| view ใน ITEC (ITEC-MIS) | 23 view · 297 คอลัมน์ · ไม่มี table | probe ฐานจริง 2026-08-28 |
| **ITEC-Rep ตัวหลักใหม่** | `SSSynced50` 472 ตาราง · `Sell` 53M · `SellItem` 143M · `Customer2` 24.8M · ประวัติตั้งแต่ 2007 | probe 2026-11-10 |
| บรรทัดขายใน ITEC-MIS (`rpt.fact_sales_itec`) | 79,828,304 (2025-01 → 2026-08) | probe |
| สาขา · สินค้า | ITEC-MIS (view ทำความสะอาด) 3,205 · 216,009 — ITEC-Rep (ตารางดิบ `Branch` · `Product`) 3,390 · 220,725 | probe |
| ตาราง K2 | 545 ตาราง · 165 view · FK 16 ตัว | probe ฐานจริง (ตารางนับ 2026-11-10) |
| สัญญาใน K2 | 288,205 | probe |
| เลขบัตรไม่ซ้ำใน K2 | 343,249 (จาก 404,627 แถว) | probe |
| สมาชิก CRM | สมาชิก 8,964,616 · 7Club+ 1,992,680 · ลูกค้าทั้งหมด 21,013,427 | นับฐานจริง 2026-11-10 |
| ลูกค้าใน ITOS | 165,722 | schema wiki |
| ความพร้อมฟิลด์ลูกค้าใน K2 | 69 มี / 4 ทดแทนได้ / 25 ขาด (จาก 98) | [[K2 Customer Field Survey]] |
| **ความพร้อมฟิลด์ลูกค้าใน CRM** | **17 มี / 7 ทดแทนได้ / 78 ขาด (จาก 102)** | [[CRM Customer Field Survey]] |
| **ความแม่นการจัดหมวดหมู่สินค้า ITEC** | 85.7% จาก gold set 300 แถว (ยังปนเปื้อน) | [[ITEC Product Dimension]] |
| ช่วงเวลาโครงการ | ส.ค. 2569 – ก.พ. 2570 | Project Timeline |

---

## ข้อมูลอ่อนไหว

- ห้าม commit ไฟล์ที่มี PII (ชื่อ · เลขบัตร · ที่อยู่ · เบอร์โทร) — `.gitignore` กัน `*.xlsx` `*.csv` ไว้แล้ว
- ห้ามเก็บรหัสผ่าน / Pre-Shared Key ในโน้ต — ใช้ env var หรือ AWS Secrets Manager
- ตัวอย่างข้อมูลใน `02_System/_raw/` ผ่านการ mask แล้ว
