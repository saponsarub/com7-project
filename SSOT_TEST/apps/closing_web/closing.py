# -*- coding: utf-8 -*-
"""
closing.py — ข้อมูลสัญญาจาก [Public-Zone].collection.closed + สร้างหนังสือปิดสัญญาเป็น PDF

ใช้ template และรูปแบบเดียวกับแอพเดิม D:\\Doc_Close\\gen_closing.py
  ช่องใน template: {{ date }} {{ contract_no }} {{ customer_name }} {{ contract_date }} {{ last_paid }}
  วันที่ทุกช่อง = "17 กันยายน 2568" (เดือนไทย · ปี พ.ศ.) เหมือน Excel เดิม ([$-107041E]d mmmm yyyy)

แปลง Word → PDF:
  ค่าเริ่มต้น = Microsoft Word ในเครื่อง (เปิด Word แยกตัวใหม่ ไม่ยุ่งกับ Word ที่ผู้ใช้เปิดอยู่ · ทำทีละงาน)
  CLOSING_SOFFICE=<path soffice.exe> = ใช้ LibreOffice แทน (แนะนำบน server ที่ไม่มีคน login)
"""
import os
import re
import shutil
import subprocess
import tempfile
import threading
from datetime import date, datetime
from pathlib import Path

from docxtpl import DocxTemplate
from pypdf import PdfWriter

HERE = Path(__file__).parent
TEMPLATE = Path(os.environ.get("CLOSING_TEMPLATE", HERE / "templates" / "closing_template.docx"))
SERVER = os.environ.get("SSOT_TEST_SERVER", "192.168.43.250,18963")
DATABASE = "Public-Zone"
TABLE = "[collection].[closed]"
DRIVER = os.environ.get("ODBC_DRIVER", "ODBC Driver 18 for SQL Server")
SOFFICE = os.environ.get("CLOSING_SOFFICE", "").strip()
FIELDS = ["date", "contract_no", "customer_name", "contract_date", "last_paid"]
MAX_PER_REQUEST = 200

TH_MONTHS = ["มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน",
             "กรกฎาคม", "สิงหาคม", "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม"]
STATUS_TH = {"CLS": "ปิดสัญญาแล้ว", "ACT": "ยังไม่ปิด (ใช้งานอยู่)", "TEM": "TEM"}


def th_date(d) -> str:
    """date / datetime / 'YYYY-MM-DD' → '17 กันยายน 2568' · ว่าง → ''"""
    if not d:
        return ""
    if isinstance(d, str):
        d = date.fromisoformat(d[:10])
    return f"{d.day} {TH_MONTHS[d.month - 1]} {d.year + 543}"


# ชื่อในระบบไม่มีคำนำหน้า → ใส่ "คุณ" ให้ (เจ้าหน้าที่แก้ในหน้าเว็บได้)
# ข้าม: มีคำนำหน้าอยู่แล้ว (ต้องมีเว้นวรรค/จุดตามหลัง — กันชื่อจริงอย่าง "นางนวล") · นิติบุคคล
_HAS_TITLE = re.compile(r"^(คุณ|นาย\s|นางสาว|นาง\s|น\.ส\.|ด\.ช\.|ด\.ญ\.|(mr|mrs|ms|miss)\.?\s)", re.I)
_COMPANY = re.compile(r"บริษัท|หจก|ห้างหุ้นส่วน|จำกัด|มูลนิธิ|สหกรณ์", re.I)


def with_title(name: str) -> str:
    name = re.sub(r"\s+", " ", (name or "").strip())
    if not name or _HAS_TITLE.match(name) or _COMPANY.search(name):
        return name
    return ("คุณ " if re.match(r"[A-Za-z]", name) else "คุณ") + name     # คุณสมชาย · คุณ John


def _iso(v):
    return v.date().isoformat() if isinstance(v, datetime) else v.isoformat() if isinstance(v, date) else None


# ── ข้อมูลสัญญา ─────────────────────────────────────────────────────
def _connect():
    """บัญชีอ่านอย่างเดียวของเว็บนี้ (ไม่ใช้บัญชี pipeline ที่เขียนได้) · รหัสอ่านจาก env เท่านั้น"""
    import pyodbc
    user, pwd = os.environ.get("CLOSING_DB_USER", "AI-36613"), os.environ.get("CLOSING_DB_PWD")
    if not pwd:
        raise RuntimeError("ยังไม่ได้ตั้งรหัสฐานข้อมูล (env CLOSING_DB_PWD) บนเครื่องนี้")
    return pyodbc.connect(f"DRIVER={{{DRIVER}}};SERVER={SERVER};DATABASE={DATABASE};UID={user};PWD={pwd};"
                          "TrustServerCertificate=yes;ApplicationIntent=ReadOnly;", timeout=15, autocommit=True)


def clean_numbers(text: str) -> list[str]:
    """'24107846, 2498708\\n24117056' → ['24107846', '2498708', '24117056'] (ตัดซ้ำ · คงลำดับ)"""
    out = []
    for x in re.split(r"[\s,;]+", text or ""):
        x = re.sub(r"[^0-9A-Za-z\-/]", "", x)
        if x and x not in out:
            out.append(x)
    return out[:MAX_PER_REQUEST]


def lookup(numbers: list[str]) -> dict:
    """→ {"items": [แถวที่เจอ ตามลำดับที่กรอก], "missing": [เลขที่ไม่เจอ], "data_date": วันที่ของข้อมูล}"""
    if not numbers:
        return {"items": [], "missing": [], "data_date": None}
    cn = _connect()
    try:
        cur = cn.cursor()
        marks = ",".join("?" * len(numbers))
        rows = cur.execute(f"SELECT cont_code, Cus_name, contract_date, Ins_LastPaidDate, status, data_date "
                           f"FROM {TABLE} WHERE cont_code IN ({marks})", *numbers).fetchall()
        data_date = cur.execute(f"SELECT MAX(data_date) FROM {TABLE}").fetchone()[0]
    finally:
        cn.close()
    found = {}
    for no, name, cdate, last, status, ddate in rows:
        found[str(no).strip()] = {
            "contract_no": str(no).strip(), "customer_name": with_title(name),
            "contract_date": _iso(cdate), "last_paid": _iso(last),
            "status": (status or "").strip(), "status_th": STATUS_TH.get((status or "").strip(), status or "-"),
            "data_date": _iso(ddate),
        }
    return {"items": [found[n] for n in numbers if n in found], "missing": [n for n in numbers if n not in found],
            "data_date": _iso(data_date)}


# ── หนังสือ ────────────────────────────────────────────────────────
def template_fields() -> set[str]:
    return DocxTemplate(TEMPLATE).get_undeclared_template_variables()


def safe_filename(text: str) -> str:
    name = re.sub(r'[\\/:*?"<>|\r\n\t]', "_", text)
    return re.sub(r"\s+", " ", name).strip(" ._-")[:150]


def file_name(item: dict) -> str:
    """รูปแบบเดียวกับแอพเดิม (FILE_NAME=ปิดบัญชี_{contract_no}_{customer_name})"""
    return safe_filename(f"ปิดบัญชี_{item['contract_no']}_{item['customer_name']}")


_word_lock = threading.Lock()          # Word ทำทีละงาน — สองคำขอพร้อมกันจะรอคิวกัน


def _to_pdf_word(docxs: list[Path], out: Path) -> None:
    import pythoncom
    import win32com.client
    pythoncom.CoInitialize()
    word = None
    try:
        word = win32com.client.DispatchEx("Word.Application")   # Word ตัวใหม่ ไม่แตะเอกสารที่ผู้ใช้เปิดอยู่
        word.Visible = False
        word.DisplayAlerts = 0
        for d in docxs:
            doc = word.Documents.Open(str(d), ReadOnly=True, AddToRecentFiles=False, Visible=False)
            try:
                doc.SaveAs2(str(out / (d.stem + ".pdf")), FileFormat=17)          # 17 = PDF
            finally:
                doc.Close(SaveChanges=0)
    finally:
        if word is not None:
            word.Quit()
        pythoncom.CoUninitialize()


def _to_pdf_soffice(docxs: list[Path], out: Path) -> None:
    subprocess.run([SOFFICE, "--headless", "--norestore", "--convert-to", "pdf", "--outdir", str(out), *map(str, docxs)],
                   check=True, timeout=180, capture_output=True)


def converter() -> str:
    return "libreoffice" if SOFFICE else "word"


def make_pdf(items: list[dict]) -> tuple[bytes, str]:
    """items = [{date, contract_no, customer_name, contract_date, last_paid}] (วันที่เป็น YYYY-MM-DD)
    → (ไฟล์ PDF, ชื่อไฟล์) · หลายฉบับ = รวมเป็นไฟล์เดียวตามลำดับ · ไม่เก็บไฟล์ใดไว้บนเครื่อง"""
    if not items:
        raise ValueError("ไม่มีรายการที่จะสร้าง")
    if len(items) > MAX_PER_REQUEST:
        raise ValueError(f"สร้างได้ครั้งละไม่เกิน {MAX_PER_REQUEST} ฉบับ")
    tmp = Path(tempfile.mkdtemp(prefix="closing_"))
    try:
        docxs = []
        for i, it in enumerate(items, 1):
            if not it.get("contract_no") or not it.get("customer_name"):
                raise ValueError(f"รายการที่ {i}: ต้องมีเลขสัญญาและชื่อลูกค้า")
            ctx = {"date": th_date(it.get("date") or date.today().isoformat()),
                   "contract_no": it["contract_no"].strip(), "customer_name": it["customer_name"].strip(),
                   "contract_date": th_date(it.get("contract_date")), "last_paid": th_date(it.get("last_paid"))}
            doc = DocxTemplate(TEMPLATE)
            doc.render(ctx, autoescape=True)                  # autoescape กันชื่อที่มี & < > ทำไฟล์เสีย
            p = tmp / f"{i:03d}.docx"
            doc.save(p)
            docxs.append(p)
        if SOFFICE:
            _to_pdf_soffice(docxs, tmp)
        else:
            with _word_lock:
                _to_pdf_word(docxs, tmp)
        pdfs = [tmp / f"{p.stem}.pdf" for p in docxs]
        if not all(p.exists() for p in pdfs):
            raise RuntimeError("แปลงเป็น PDF ไม่สำเร็จ (เครื่องมี Microsoft Word ไหม)")
        if len(pdfs) == 1:
            return pdfs[0].read_bytes(), file_name(items[0]) + ".pdf"
        w = PdfWriter()
        for p in pdfs:
            w.append(str(p))
        out = tmp / "merged.pdf"
        with open(out, "wb") as fh:
            w.write(fh)
        w.close()
        return out.read_bytes(), f"ปิดบัญชี_รวม_{len(pdfs)}ฉบับ_{datetime.now():%Y%m%d_%H%M}.pdf"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)           # ข้อมูลลูกค้า → ไม่ค้างบนเครื่อง
