# -*- coding: utf-8 -*-
"""สร้าง Excel master ของตาราง SSOT RAW ทั้งหมด → D:\\SSOT_TEST\\03_docs\\SSOT_Table_Master.xlsx

    python make_table_master.py

อ่านจาก manifest.py (แผน) + _out/schema/*.json (โครงสร้างต้นทางจาก 01_discover) · ไม่ต่อฐานข้อมูล
Tab แรก = รายการตาราง · tab ต่อไป = คอลัมน์ของแต่ละตาราง (ชนิดต้นทาง → ชนิดปลายทาง)
"""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


from lib import SKIP_TYPES, SKIP_TYPES_MYSQL, is_mysql, load_schema, target_type
from manifest import TABLES

OUT = Path(r"D:\SSOT_TEST\03_docs\SSOT_Table_Master.xlsx")
F = "Arial"
NAVY, WHITE = "234B5E", "FFFFFF"
CAT_FILL = {"Customer": "E3F2EC", "Link": "E6EEEC", "Value": "E8EEF6", "Master": "EEEAF3"}
STATUS_FILL = {"Done · Phase 2 CDC": "9FD4B5", "Loading · Phase 1": "C9E7D6", "Created on 250 (empty)": "E3F2EC", "Planned": "F1F3F5", "Waiting (masked)": "F8E0DC"}
SYSTEM = {"itec": "ITEC-Rep", "crm": "CRM / 7Club", "k2": "K2 (UFUND legacy)", "itos": "ITOS (UFUND new)", "d365": "D365 F&O", "gicore": "EV GI = GI Core"}
SRC_LOC = {"itec": ("10.100.101.50", "SSSynced50", "ODBC · NOLOCK"),
           "crm": ("Aurora MySQL crm-pool-th (AWS)", "crm_pool_prod", "office IP (no VPN) · pymysql + SSL"),
           "k2": ("43.254.133.123", "HPCOM7", "ODBC · NOLOCK"),
           "itos": ("via K2 linked server", "ILOAN_DATASOURCE", "linked server · no NOLOCK"),
           "d365": ("192.168.43.84", "syndpdev001", "ODBC · NOLOCK"),
           "gicore": ("MySQL 8 DigitalOcean (db-com7operation)", "aion", "pymysql + SSL · SELECT only")}
# จำนวนแถว: นับจากต้นทาง 16 พ.ย. 2026 (หลังกรอง) — ใช้แทนค่าประมาณจาก metadata
ROWS_TO_LOAD = {
    "raw_itec.Cus2Sell": 23_820_385, "raw_itec.Sell": 29_685_074, "raw_itec.SellItem": 82_643_176, "raw_itec.CNCus": 219_536,
    "raw_itec.CNCusItem": 448_129, "raw_k2.COLLECTION_OD_LATEST": 105_523, "raw_d365.tb_SalesInvoice": 1_585_004,
    "raw_d365.tm_Customer": 15_040, "raw_d365.tm_Item": 10_577,
    # CRM นับจริง COUNT(*) 19 พ.ย. 2026
    "raw_crm.customer_master": 21_052_030, "raw_crm.members": 8_996_349, "raw_crm.member_auth": 2_031_050,
    "raw_crm.customers_order_ingestion": 12_286_223,
    "raw_itos.M_CUST_CUSTOMER": 1_108_807, "raw_itos.M_CUST_PHONE_NO": 1_120_000, "raw_itos.M_CUST_ADDRESS": 4_430_000,
    "raw_itos.S_CONTRACT": 401_930, "raw_itos.S_ASSET": 401_963, "raw_itos.S_OUTSTANDING": 392_006,
}
# บน 250 วันที่ 19 พ.ย. 2026 (step1_check.py) · CRM โหลดด้วย 02_code/bronze/crm · GI Core สร้างตารางแล้วยังไม่โหลด
ON_250 = {"raw_crm.customer_master": 900_000, "raw_crm.members": 550_000, "raw_crm.member_auth": 2_030_934,
          "raw_crm.customers_order_ingestion": 2_350_000}
PHASE1_DONE = {"raw_crm.member_auth"}               # Phase 1 ครบแล้ว (19 พ.ย.) → คืนถัดไปเป็น CDC
# Phase 2 CDC ของ migrate/crm (config.py): คอลัมน์ที่ใช้หาแถวเปลี่ยน · ย้อนกี่วัน
CDC = {"raw_crm.customer_master": "new id + updated_at − 1 d", "raw_crm.members": "new id + updated_at − 1 d",
       "raw_crm.member_auth": "new id + created_at − 1 d", "raw_crm.customers_order_ingestion": "new id + order_date − 7 d"}
STG = {t for t in ("raw_crm.customer_master", "raw_crm.members", "raw_crm.member_auth")}

thin = Side(style="thin", color="D5DCE1")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)


def head(ws, row, labels, widths=None):
    for j, t in enumerate(labels, 1):
        c = ws.cell(row=row, column=j, value=t)
        c.font = Font(name=F, bold=True, color=WHITE); c.fill = PatternFill("solid", fgColor=NAVY)
        c.alignment = Alignment(vertical="center", wrap_text=True); c.border = BORDER
    if widths:
        for j, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(j)].width = w


def body(c, fill=None, bold=False, num=None, color=None):
    c.font = Font(name=F, bold=bold, color=color); c.border = BORDER
    c.alignment = Alignment(vertical="top", wrap_text=True)
    if fill:
        c.fill = PatternFill("solid", fgColor=fill)
    if num:
        c.number_format = num


def src_type(c, mysql):
    if mysql:
        return c.get("column_type") or c["type"]
    ty, L = c["type"].lower(), c.get("length")
    if ty in ("varchar", "char", "binary", "varbinary"):
        return f"{ty}({'max' if L == -1 else L})"
    if ty in ("nvarchar", "nchar"):
        return f"{ty}({'max' if L == -1 else L // 2})"
    if ty in ("decimal", "numeric"):
        return f"{ty}({c['precision']},{c['scale']})"
    return ty


wb = Workbook()
wb.calculation.fullCalcOnLoad = True                       # Excel คำนวณสูตรใหม่ตอนเปิดไฟล์

# ── README ──
rd = wb.active; rd.title = "README"
lines = [("SSOT RAW · Table Master", True),
         ("All Phase 1A RAW tables (6 systems incl. EV GI = GI Core · EV7 Taxi DB / GPS not in SSOT): where each comes from and where it lands on server 250.", False),
         ("", False),
         ("Tab 'Tables'  → one row per table · click the table name to open its column list", False),
         ("Other tabs    → one tab per table: column · source type → target type · key · loaded or not", False),
         ("Tab 'meta'    → control tables used by the loader (state · log · validation)", False),
         ("", False),
         ("Target         SQL Server 192.168.43.250 · DB _db1_3f9c2a7e-8b41-4d6f-9c25-1a7e5c0d2b8f · our schemas raw_<system> · stg · meta", False),
         ("System columns  every RAW table gets _run_id (load run) + _ingest_time (time the row was written)", False),
         ("Row counts     'Rows to load' counted at source after filters: CRM COUNT(*) 19 Nov 2026 · others 16 Nov (ITEC sales from 2023 · D365 dou7 + bnn) · 'Rows in source' = metadata estimate (InnoDB can be 10–20% off)", False),
         ("Status         Loading · Phase 1 = CRM migrate running (02_code/bronze/crm, rows on 250 as of 19 Nov) · Created on 250 (empty) = GI Core tables ready, not loaded · Planned = not created yet · Waiting = masked, needs permission", False),
         ("Phases         Phase 1 = first migrate by id, resumable (--max-rows per run) · Phase 2 = CDC every night: new ids + rows changed since last run − overlap (column 'Phase 2 CDC')", False),
         ("Updated        19 Nov 2026", False),
         ("Regenerate     D:\\SSOT_TEST\\02_code\\ssot\\ingest\\make_table_master.py (reads manifest.py + _out/schema)", False)]
for i, (t, b) in enumerate(lines, 1):
    c = rd.cell(row=i, column=1, value=t); c.font = Font(name=F, bold=b, size=16 if i == 1 else 11)
rd.column_dimensions["A"].width = 150

# ── Tables (overview) ──
ov = wb.create_sheet("Tables")
cols = ["No", "System", "Source server", "Source DB", "How we connect", "Source table", "Target table (250)", "Staging table", "Category",
        "Load mode", "Paging key", "Filter", "Watermark", "Fields in source", "Fields in target", "Rows in source", "Rows to load", "Status", "Note",
        "Code", "Phase 2 CDC", "Rows on 250 (19 Nov)"]
head(ov, 1, cols, [5, 16, 24, 18, 24, 34, 34, 26, 11, 10, 26, 34, 18, 10, 10, 14, 14, 20, 40, 18, 24, 14])
ov.freeze_panes = "G2"
r = 2
for t in TABLES:
    sc = load_schema(t)
    mysql = is_mysql(t)
    sheet = f"{t.bu}.{t.name}"[:31]
    srv, dbn, how = SRC_LOC[t.bu]
    key = list(t.page_key or t.key or sc.get("pk") or [])
    status = ("Waiting (masked)" if t.wait else "Done · Phase 2 CDC" if t.fq in PHASE1_DONE else "Loading · Phase 1" if t.fq in ON_250
              else "Created on 250 (empty)" if t.bu == "gicore" else "Planned")
    stg = (f"stg.{t.bu}__{t.name}" if t.mode == "snapshot" else f"stg.{t.bu}__{t.name}__chg (CDC, temporary)" if t.bu == "crm" else "—")
    code = "02_code/bronze/crm" if t.bu == "crm" else "02_code/ssot/ingest"
    vals = [r - 1, SYSTEM[t.bu], srv, dbn, how, t.src, t.fq, stg, t.cat, t.mode, ", ".join(key), t.where or "—", t.watermark or "—",
            f"=COUNTIF('{sheet}'!$H:$H,\"source\")", f"=COUNTIF('{sheet}'!$G:$G,\"Yes\")",
            sc.get("rows") or None, ROWS_TO_LOAD.get(t.fq, sc.get("rows") or None), status, t.wait or t.note,
            code, CDC.get(t.fq, "snapshot (whole table)" if t.mode == "snapshot" else "incr by watermark" if t.watermark else "—"),
            ON_250.get(t.fq, 0)]
    for j, v in enumerate(vals, 1):
        c = ov.cell(row=r, column=j, value=v)
        body(c, fill=CAT_FILL.get(t.cat) if j == 9 else (STATUS_FILL.get(status) if j == 18 else None),
             num="#,##0" if j in (14, 15, 16, 17, 22) else None)
    link = ov.cell(row=r, column=7)
    link.hyperlink = f"#'{sheet}'!A1"; link.font = Font(name=F, color="1F5FA8", underline="single")

    # ── detail sheet ──
    ws = wb.create_sheet(sheet)
    info = [("System", SYSTEM[t.bu]), ("Source", f"{srv} · {dbn} · {t.src}"), ("Target", t.fq), ("Load mode", t.mode),
            ("Paging key", ", ".join(key)), ("Filter", t.where or "—"), ("Status", status), ("Code", code)]
    for i, (k, v) in enumerate(info, 1):
        a = ws.cell(row=i, column=2, value=k); a.font = Font(name=F, bold=True, color="6B7680")
        b = ws.cell(row=i, column=3, value=v); b.font = Font(name=F)
    back = ws.cell(row=1, column=9, value="← back to Tables"); back.hyperlink = "#'Tables'!A1"
    back.font = Font(name=F, color="1F5FA8", underline="single")
    H0 = len(info) + 2
    head(ws, H0, ["#", "Column", "Source type", "Nullable", "Target type (250)", "In key", "Loaded", "Origin", "Note"],
         [5, 30, 22, 9, 22, 8, 8, 9, 40])
    skip = SKIP_TYPES_MYSQL if mysql else SKIP_TYPES
    rr = H0 + 1
    for n, c_ in enumerate(sc["columns"], 1):
        loaded = c_["type"].lower() not in skip and c_["name"] not in t.drop
        row = [n, c_["name"], src_type(c_, mysql), "Y" if c_["nullable"] else "N",
               target_type(c_, mysql) if loaded else "—", "Y" if c_["name"] in key else "", "Yes" if loaded else "No", "source",
               "" if loaded else "binary / row-version — not copied"]
        for j, v in enumerate(row, 1):
            body(ws.cell(row=rr, column=j, value=v), fill="F8E0DC" if not loaded else ("FFF4D6" if row[5] == "Y" else None))
        rr += 1
    for nm, ty, note in [("_run_id", "bigint", "added by ingest · run that wrote the row (meta.load_history.run_id)"),
                         ("_ingest_time", "datetime2(3)", "added by ingest · time the row was written (server 250 clock)")]:
        row = [rr - H0, nm, "—", "Y" if nm == "_run_id" else "N", ty, "", "Yes", "added", note]
        for j, v in enumerate(row, 1):
            body(ws.cell(row=rr, column=j, value=v), fill="E8EEF6")
        rr += 1
    ws.freeze_panes = ws.cell(row=H0 + 1, column=3)
    ws.auto_filter.ref = f"A{H0}:I{rr - 1}"
    r += 1

# totals
tr = r
ov.cell(row=tr, column=6, value="Total").font = Font(name=F, bold=True)
for j in (14, 15, 16, 17, 22):
    L = get_column_letter(j)
    c = ov.cell(row=tr, column=j, value=f"=SUM({L}2:{L}{tr - 1})"); body(c, bold=True, num="#,##0")
c = ov.cell(row=tr, column=18, value=f"=COUNTIF(R2:R{tr - 1},\"Done*\")&\" done · \"&COUNTIF(R2:R{tr - 1},\"Loading*\")&\" loading · \"&COUNTIF(R2:R{tr - 1},\"Created*\")&\" created · \"&COUNTIF(R2:R{tr - 1},\"Planned\")&\" planned\"")
body(c, bold=True)
ov.auto_filter.ref = f"A1:V{tr - 1}"

# ── meta tables ──
mt = wb.create_sheet("meta", 2)
head(mt, 1, ["Table", "Column", "Type", "Meaning"], [24, 16, 18, 70])
META = [("meta.load_state", [
            ("(grain)", "", "1 row per table · NOW: status, resume point, next watermark · updated every batch in the same commit as the data"),
            ("bu · tbl", "varchar(20) · varchar(128)", "system · table (PK)"),
            ("mode", "varchar(10)", "full = Phase 1 migrate · incr = Phase 2 CDC · snapshot (latest run)"), ("status", "varchar(10)", "running = Phase 1 not finished (resumes) · done · failed"),
            ("stage", "varchar(10)", "raw · stg (stg = snapshot staged, waiting to swap)"),
            ("last_key", "nvarchar(2000)", "key of the last committed row (JSON) → resume point"),
            ("watermark", "nvarchar(40)", "source clock when the latest run started → next CDC reads rows changed since watermark − overlap_days"),
            ("rows_loaded · batches", "bigint · int", "running totals of the current / latest load (incl. resumed parts)"),
            ("run_id", "bigint", "latest run that touched the table → meta.load_history"),
            ("last_ok_at", "datetime2(0)", "last time the table finished OK (validate: loaded within 26 h?)"),
            ("updated_at", "datetime2(0)", "last change")]),
        ("meta.load_history", [
            ("(grain)", "", "1 row per run × table · HISTORY: what each run loaded, how long, check results, errors · batch detail → _out/logs/*.log"),
            ("run_id", "bigint", "run start time yyyymmddhhmmss · same id for every system in one nightly run (PK)"),
            ("bu · tbl", "varchar(20) · varchar(128)", "system · table (PK)"),
            ("mode · status", "varchar(10)", "mode used · running · done · partial (stopped by --max-rows, resumes next run) · failed"),
            ("started_at · ended_at", "datetime2(0)", "table start / end"),
            ("rows_loaded · batches", "bigint · int", "rows / batches written in THIS run"),
            ("read_sec · write_sec", "decimal(10,1)", "total time reading the source / writing to 250"),
            ("since", "nvarchar(40)", "incr only: rows with watermark ≥ this value were read"),
            ("last_key · watermark", "nvarchar", "last key and max watermark after the run"),
            ("raw_rows", "bigint", "rows in the raw table after the run"),
            ("checks_ok · checks_failed", "int", "filled by 04_validate"),
            ("checks", "nvarchar(max)", "JSON list: check · ok · source · target · detail"),
            ("error", "nvarchar(2000)", "error text when status = failed"),
            ("host", "varchar(64)", "machine that ran the load")])]
r = 2
for tb, cs in META:
    for cn_, ty, m in cs:
        for j, v in enumerate([tb, cn_, ty, m], 1):
            body(mt.cell(row=r, column=j, value=v))
        r += 1
mt.freeze_panes = "B2"

OUT.parent.mkdir(parents=True, exist_ok=True)
wb.save(OUT)
print("saved", OUT, "·", len(TABLES), "tables ·", len(wb.sheetnames), "sheets")
