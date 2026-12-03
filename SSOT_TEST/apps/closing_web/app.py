# -*- coding: utf-8 -*-
"""
app.py — เว็บออกหนังสือปิดสัญญา: กรอกเลขสัญญา → ดึงรายละเอียด → กด Gen PDF

  GET  /                      หน้าเว็บ (web/index.html)
  GET  /api/health            พร้อมใช้ไหม · template · ตัวแปลง PDF · วันที่ของข้อมูล
  GET  /api/contracts?no=…    รายละเอียดสัญญา (หลายเลขคั่นด้วย , / เว้นวรรค / ขึ้นบรรทัด)
  POST /api/pdf               {items: [{date, contract_no, customer_name, contract_date, last_paid}]} → PDF

รัน: run_local.bat (เครื่องนี้เท่านั้น) · run_lan.bat (ให้เครื่องอื่นในออฟฟิศเข้า ต้องตั้ง CLOSING_USER / CLOSING_PASS)
ฐานข้อมูล: บัญชีอ่านอย่างเดียว AI-36613 (env CLOSING_DB_USER / CLOSING_DB_PWD) — ไม่ใช้บัญชี pipeline
บันทึกการออกหนังสือ: logs\\YYYY-MM.csv (เวลา · ผู้ใช้ · IP · เลขสัญญา · จำนวน) — ไม่เก็บชื่อลูกค้า ไม่เก็บไฟล์ PDF
"""
import base64
import csv
import json
import os
import secrets
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

from fastapi import FastAPI, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

import closing

HERE = Path(__file__).parent
LOG_DIR = Path(os.environ.get("CLOSING_LOG_DIR", HERE / "logs"))
AUTH = (os.environ.get("CLOSING_USER"), os.environ.get("CLOSING_PASS"))

app = FastAPI(title="ออกหนังสือปิดสัญญา", docs_url=None, redoc_url=None, openapi_url=None)
app.mount("/assets", StaticFiles(directory=HERE / "web" / "assets"), name="assets")     # โลโก้ UFUN


def _user(request: Request) -> str:
    h = request.headers.get("authorization", "")
    if h.lower().startswith("basic "):
        try:
            return base64.b64decode(h[6:]).decode().partition(":")[0]
        except Exception:
            pass
    return "-"


@app.middleware("http")
async def guard(request: Request, call_next):
    if AUTH[0] and AUTH[1]:          # หน้านี้แสดงชื่อลูกค้า → ต้อง login เมื่อเปิดให้เครื่องอื่นเข้า
        ok = False
        h = request.headers.get("authorization", "")
        if h.lower().startswith("basic "):
            try:
                u, _, p = base64.b64decode(h[6:]).decode().partition(":")
                ok = secrets.compare_digest(u, AUTH[0]) and secrets.compare_digest(p, AUTH[1])
            except Exception:
                ok = False
        if not ok:
            return Response(status_code=401, headers={"WWW-Authenticate": 'Basic realm="closing"'})
    res = await call_next(request)
    res.headers["Cache-Control"] = "no-store"                    # ไม่ให้เบราว์เซอร์เก็บข้อมูลลูกค้าไว้
    res.headers["X-Content-Type-Options"] = "nosniff"
    res.headers["Referrer-Policy"] = "same-origin"
    return res


def _audit(request: Request, numbers: list[str], result: str) -> None:
    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        f = LOG_DIR / f"{datetime.now():%Y-%m}.csv"
        new = not f.exists()
        with open(f, "a", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            if new:
                w.writerow(["time", "user", "ip", "contracts", "count", "result"])
            w.writerow([datetime.now().isoformat(timespec="seconds"), _user(request),
                        request.client.host if request.client else "-", " ".join(numbers), len(numbers), result])
    except Exception:
        pass                                                     # บันทึกไม่ได้ต้องไม่ทำให้ออกหนังสือไม่ได้


@app.get("/")
def index():
    return FileResponse(HERE / "web" / "index.html")


@app.get("/api/health")
async def health():
    out = {"ok": True, "converter": closing.converter(), "template": closing.TEMPLATE.name}
    try:
        missing = sorted(set(closing.FIELDS) ^ closing.template_fields())
        out["template_ok"] = not missing
        if missing:
            out["template_problem"] = f"ช่องใน template ไม่ตรง: {missing}"
    except Exception as e:
        out.update(template_ok=False, template_problem=str(e))
    try:
        out["data_date"] = (await run_in_threadpool(closing.lookup, ["__none__"]))["data_date"]
    except Exception as e:
        out.update(ok=False, db_problem=str(e))
    return out


@app.get("/api/contracts")
async def contracts(no: str = ""):
    numbers = closing.clean_numbers(no)
    if not numbers:
        return JSONResponse({"error": "กรอกเลขสัญญาอย่างน้อย 1 เลข"}, status_code=400)
    try:
        return await run_in_threadpool(closing.lookup, numbers)
    except Exception as e:
        return JSONResponse({"error": f"ดึงข้อมูลไม่ได้: {e}"}, status_code=502)


@app.post("/api/pdf")
async def pdf(request: Request):
    try:
        items = json.loads(await request.body())["items"]
        assert isinstance(items, list) and items and all(isinstance(x, dict) for x in items)
    except Exception:
        return JSONResponse({"error": "คำขอไม่ถูกต้อง"}, status_code=400)
    numbers = [str(x.get("contract_no", "")) for x in items]
    try:
        data, name = await run_in_threadpool(closing.make_pdf, items)
    except ValueError as e:
        return JSONResponse({"error": str(e)}, status_code=400)
    except Exception as e:
        _audit(request, numbers, f"error: {type(e).__name__}")
        return JSONResponse({"error": f"สร้าง PDF ไม่สำเร็จ: {e}"}, status_code=500)
    _audit(request, numbers, "ok")
    return Response(data, media_type="application/pdf",
                    headers={"Content-Disposition": f"attachment; filename=\"closing.pdf\"; filename*=UTF-8''{quote(name)}"})
