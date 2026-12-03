# -*- coding: utf-8 -*-
"""
สำรวจ K2 (HPCOM7) ใหม่ — อ่านอย่างเดียว · เบาเครื่อง · เก็บแค่ตัวเลขสรุป (ไม่มีค่าข้อมูลลูกค้า)

    python step0_survey.py

ทำอะไร
  A. ทุกตาราง: จำนวนแถว (sys.partitions ไม่สแกน) · เทียบกับ survey ส.ค. 2026 → ตารางใหม่ / ตารางที่โต / ตารางที่หยุดโต
  B. ตารางที่จะ migrate: PK · index · คอลัมน์วันที่ · คอลัมน์อ่อนไหว · "แถวล่าสุด" ตาม PK (TOP 1 ORDER BY PK DESC = อ่านแถวเดียว)
     → บอกว่าตารางยังมีข้อมูลเข้าไหม และมีคอลัมน์ให้ทำ incremental ได้ไหม
  C. โปรไฟล์ตารางเล็ก (< 1 ล้านแถว): ค่าว่าง % ของคอลัมน์สำคัญ · จำนวนไม่ซ้ำ · สถานะสัญญา · สัญญาใหม่รายเดือน
ผล: _out/survey_<วันที่>.md + .csv
"""
import csv
import os
import re
import sys
import time
from datetime import date, datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import db  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except AttributeError:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "_out")
OLD = r"C:\Projects\my-first-project\COM7-Knowledge-Base\11_DB_Catalog\_archive\k2_2026-08\tables.csv"

# กลุ่ม: core = แกน · credit = เครดิต · extra = ต้องตัดสินใจก่อน · master
CANDIDATES = {
    "core":   ["PERSON", "ADDRESS", "APPLICATION", "QUOTATION", "PRODUCT", "CONTRACT", "CUSTOMER_CARD", "REPAYMENT"],
    "credit": ["APPLICATION_SCORING", "APPLICATION_SCORING_DETAIL", "Outsource_Credit_Scoring", "CHECKER", "BLACKLIST",
               "CONTRACT_WRITE_OFF", "LEGAL_INACTIVECONTRACT", "CONTRACT_HISTORY_STATUS"],
    "extra":  ["PROSPECT_CUSTOMER", "ADDRESS_PROSPECT_CUSTOMER", "GUARANTOR", "ADDRESS_GUARANTOR", "CONTACT_DEBT_COLLECTION",
               "COLLECTION_OD", "LOG_EditCustomerInfo", "INVOICE"],
    "master": ["MT_STATUS", "MT_OCCUPATION", "MT_BRAND", "MT_SERIES", "MT_CATEGORY", "SETUP_PARTNER", "SETUP_PARTNER_BRANCH",
               "MT_FACULTY", "MT_UNIVERSITY_NAME", "MT_PROVINCE", "MT_DISTRICT", "MT_SUB_DISTRICT", "MT_POST_CODE",
               "MT_BLACKLIST_LEVEL"],
}
SENSITIVE = re.compile(r"FILE|PASSWORD|PASSWD|DISEASE|NARCOTIC|FACE_|SLIP|BASE64|IMAGE|PHOTO|SIGNATURE", re.I)
DATE_HINT = re.compile(r"CREATE|UPDATE|MODIF|EDIT|MAKE|DATE|_DT$|TIME", re.I)
BIG = 1_000_000          # ตารางใหญ่กว่านี้ ไม่สแกน (อ่านแค่แถวล่าสุดตาม PK)

cn = db.connect("k2", timeout=120)
cur = cn.cursor()
md, rows_csv = [], []


def q(sql, *p):
    return cur.execute(sql, *p).fetchall()


def say(s=""):
    print(s, flush=True)
    md.append(s)


t0 = time.time()
today = date.today().isoformat()
say(f"# K2 survey {today}")
say(f"ฐาน HPCOM7 · {q('SELECT @@VERSION')[0][0].splitlines()[0]}")
say()

# ── A. inventory ───────────────────────────────────────────────────────────────────────
inv = {r[0]: dict(rows=r[1], cols=r[2], created=r[3], modified=r[4]) for r in q("""
SELECT t.name, SUM(p.rows), (SELECT COUNT(*) FROM sys.columns c WHERE c.object_id = t.object_id),
       CAST(t.create_date AS date), CAST(t.modify_date AS date)
FROM sys.tables t JOIN sys.schemas s ON s.schema_id = t.schema_id
JOIN sys.partitions p ON p.object_id = t.object_id AND p.index_id IN (0, 1)
WHERE s.name = 'dbo' GROUP BY t.object_id, t.name, t.create_date, t.modify_date""")}
old = {}
if os.path.exists(OLD):
    with open(OLD, encoding="utf-8-sig") as f:
        old = {r["table"]: int(r["row_count"] or 0) for r in csv.DictReader(f)}

say("## A. ภาพรวมทั้งฐาน")
say(f"- ตาราง dbo ตอนนี้ **{len(inv)}** · survey ส.ค. 2026 มี {len(old)}")
new_t = sorted(set(inv) - set(old), key=lambda t: -inv[t]["rows"])
gone = sorted(set(old) - set(inv))
say(f"- ตารางใหม่หลัง ส.ค.: {len(new_t)} · หายไป: {len(gone)}")
if new_t:
    say("\n| ตารางใหม่ | แถว | สร้าง |\n|---|---:|---|")
    for t in new_t[:25]:
        say(f"| `{t}` | {inv[t]['rows']:,} | {inv[t]['created']} |")
if gone:
    say(f"\nหายไป: {', '.join(f'`{t}`' for t in gone[:30])}")
grow = sorted(((t, inv[t]["rows"] - old[t]) for t in inv if t in old), key=lambda x: -x[1])
say("\n**โตมากสุดตั้งแต่ ส.ค. (แถวที่เพิ่ม)**\n\n| ตาราง | ส.ค. | ตอนนี้ | เพิ่ม |\n|---|---:|---:|---:|")
for t, d in grow[:15]:
    say(f"| `{t}` | {old[t]:,} | {inv[t]['rows']:,} | {d:+,} |")
say()

# ── B. ตารางที่จะ migrate ───────────────────────────────────────────────────────────────
say("## B. ตารางที่จะ migrate")
say("แถวล่าสุด = แถวที่ PK สูงสุด (อ่านแถวเดียว) · วันที่ในแถวนั้นบอกว่าตารางยังมีข้อมูลเข้าไหม\n")
say("| กลุ่ม | ตาราง | แถว ส.ค. | แถวตอนนี้ | PK | วันที่ในแถวล่าสุด | คอลัมน์ทำ incremental | คอลัมน์อ่อนไหว |")
say("|---|---|---:|---:|---|---|---|---|")
detail = {}
for grp, tables in CANDIDATES.items():
    for t in tables:
        if t not in inv:
            say(f"| {grp} | `{t}` | {old.get(t, 0):,} | ไม่พบ | | | | |")
            rows_csv.append(dict(group=grp, table=t, status="missing"))
            continue
        cols = q("""SELECT c.name, ty.name, c.max_length FROM sys.columns c JOIN sys.types ty ON ty.user_type_id = c.user_type_id
                    WHERE c.object_id = OBJECT_ID(?) ORDER BY c.column_id""", f"dbo.{t}")
        pk = [r[0] for r in q("""SELECT c.name FROM sys.indexes i JOIN sys.index_columns ic ON ic.object_id = i.object_id
                    AND ic.index_id = i.index_id JOIN sys.columns c ON c.object_id = ic.object_id AND c.column_id = ic.column_id
                    WHERE i.object_id = OBJECT_ID(?) AND i.is_primary_key = 1 ORDER BY ic.key_ordinal""", f"dbo.{t}")]
        idx_lead = {r[0] for r in q("""SELECT c.name FROM sys.index_columns ic JOIN sys.columns c ON c.object_id = ic.object_id
                    AND c.column_id = ic.column_id WHERE ic.object_id = OBJECT_ID(?) AND ic.key_ordinal = 1""", f"dbo.{t}")}
        dcols = [c for c, ty, _ in cols if ty in ("datetime", "datetime2", "date", "smalldatetime") and DATE_HINT.search(c)]
        sens = [c for c, ty, ml in cols if SENSITIVE.search(c)]
        latest = ""
        if pk and dcols:
            sel = ", ".join(f"[{c}]" for c in dcols[:6])
            r = q(f"SELECT TOP 1 {sel} FROM dbo.[{t}] WITH (NOLOCK) ORDER BY {', '.join(f'[{k}] DESC' for k in pk)}")
            if r:
                latest = " · ".join(f"{c}={v:%Y-%m-%d}" for c, v in zip(dcols[:6], r[0]) if v)
        elif not pk and dcols and inv[t]["rows"] <= BIG:
            r = q(f"SELECT {', '.join(f'MAX([{c}])' for c in dcols[:6])} FROM dbo.[{t}] WITH (NOLOCK)")
            latest = "MAX: " + " · ".join(f"{c}={v:%Y-%m-%d}" for c, v in zip(dcols[:6], r[0]) if v)
        upd = [c for c in dcols if re.search(r"UPDATE|MODIF|EDIT", c, re.I)]
        inc = ", ".join(f"{c}{' (index)' if c in idx_lead else ''}" for c in upd) or "—"
        say(f"| {grp} | `{t}` | {old.get(t, 0):,} | {inv[t]['rows']:,} | {', '.join(pk) or '**ไม่มี**'} | {latest or '—'} | "
            f"{inc} | {', '.join(sens[:8]) + (' …' if len(sens) > 8 else '') or '—'} |")
        detail[t] = dict(cols=cols, pk=pk, dcols=dcols, upd=upd)
        rows_csv.append(dict(group=grp, table=t, rows_aug=old.get(t, 0), rows_now=inv[t]["rows"], n_cols=len(cols),
                             pk="|".join(pk), date_cols="|".join(dcols), update_cols="|".join(upd), latest=latest,
                             sensitive="|".join(sens)))
say()

# ── C. โปรไฟล์ ─────────────────────────────────────────────────────────────────────────
say("## C. โปรไฟล์ (สแกนเฉพาะตารางไม่เกิน 1 ล้านแถว · ตัวเลขสรุปเท่านั้น)")


def null_profile(t, cols_want):
    have = [c for c in cols_want if any(c == x[0] for x in detail.get(t, {}).get("cols", []))]
    if not have or inv.get(t, {}).get("rows", 0) > BIG:
        return
    parts = ", ".join(f"SUM(CASE WHEN NULLIF(LTRIM(RTRIM(CAST([{c}] AS nvarchar(200)))), '') IS NULL THEN 1 ELSE 0 END)"
                      for c in have)
    r = q(f"SELECT COUNT(*), {parts} FROM dbo.[{t}] WITH (NOLOCK)")[0]
    n = r[0] or 1
    say(f"\n**`{t}`** {r[0]:,} แถว · ค่าว่าง %\n\n| คอลัมน์ | ว่าง % |\n|---|---:|")
    for c, v in zip(have, r[1:]):
        say(f"| `{c}` | {100 * v / n:.1f} |")


null_profile("PERSON", ["TAX_ID", "PREFIX", "FIRST_NAME", "LAST_NAME", "BIRTHDAY", "SEX", "MOBILE", "PHONE", "EMAIL", "LINEID",
                        "MAIN_INCOME", "OCCUPATION_ID", "STUDENT_ID", "UNIVERSITY_NAME", "FACULTY_NAME", "MARITAL_STATUS",
                        "CONFIRM_PDPA", "PASSWORD"])
null_profile("CONTRACT", ["CONTRACT_NUMBER", "APP_ID", "MAKE_DATE", "STATUS_ID", "PROJECT_TYPE", "CLOSE_DATE"])
null_profile("APPLICATION", ["APP_ID", "STATUS_ID", "SCORING", "PARTNER_ID", "P_BRANCH_ID", "PROJECT_TYPE"])

if "PERSON" in detail and any(c[0] == "TAX_ID" for c in detail["PERSON"]["cols"]):
    r = q("SELECT COUNT(*), COUNT(DISTINCT TAX_ID), SUM(CASE WHEN LEN(TAX_ID) = 13 AND TAX_ID NOT LIKE '%[^0-9]%' THEN 1 ELSE 0 END) "
          "FROM dbo.PERSON WITH (NOLOCK)")[0]
    say(f"\n**PERSON เลขบัตร** แถว {r[0]:,} · ไม่ซ้ำ {r[1]:,} · รูปแบบ 13 หลักถูก {r[2]:,} ({100 * r[2] / (r[0] or 1):.1f}%)")

for t, col in (("PERSON", "PASSWORD"),):       # PASSWORD เป็น hash หรือ plaintext — ดูแค่ความยาว ไม่ดูค่า
    if t in detail and any(c[0] == col for c in detail[t]["cols"]):
        r = q(f"SELECT LEN([{col}]) AS n, COUNT(*) FROM dbo.[{t}] WITH (NOLOCK) WHERE NULLIF([{col}], '') IS NOT NULL "
              f"GROUP BY LEN([{col}]) ORDER BY COUNT(*) DESC")
        say(f"\n**`{t}.{col}` ความยาวของค่า (ไม่ดูค่า)**: " + (" · ".join(f"ยาว {a} = {b:,} แถว" for a, b in r[:6]) or "ว่างทั้งหมด"))

# สถานะสัญญา
if "CONTRACT" in detail and "MT_STATUS" in inv:
    st_cols = [c[0] for c in q("SELECT name FROM sys.columns WHERE object_id = OBJECT_ID('dbo.MT_STATUS')")]
    key = next((c for c in st_cols if c.upper() in ("HP_STA_ID", "STATUS_ID")), st_cols[0])
    name = next((c for c in st_cols if "NAME" in c.upper() or "DESC" in c.upper()), st_cols[-1])
    ccol = next((c[0] for c in detail["CONTRACT"]["cols"] if c[0].upper() in ("HP_STA_ID", "STATUS_ID", "CONTRACT_STATUS")), None)
    if ccol:
        r = q(f"SELECT s.[{name}], COUNT(*) FROM dbo.CONTRACT c WITH (NOLOCK) LEFT JOIN dbo.MT_STATUS s ON s.[{key}] = c.[{ccol}] "
              f"GROUP BY s.[{name}] ORDER BY COUNT(*) DESC")
        say(f"\n**CONTRACT ตามสถานะ** (`{ccol}` → MT_STATUS)\n\n| สถานะ | สัญญา |\n|---|---:|")
        for a, b in r[:20]:
            say(f"| {a} | {b:,} |")

if "CONTRACT" in detail and any(c[0] == "MAKE_DATE" for c in detail["CONTRACT"]["cols"]):
    r = q("SELECT FORMAT(MAKE_DATE, 'yyyy-MM'), COUNT(*) FROM dbo.CONTRACT WITH (NOLOCK) WHERE MAKE_DATE >= '2025-01-01' "
          "GROUP BY FORMAT(MAKE_DATE, 'yyyy-MM') ORDER BY 1")
    say("\n**สัญญาใหม่รายเดือน (MAKE_DATE ตั้งแต่ 2025)**\n\n| เดือน | สัญญา |\n|---|---:|")
    for a, b in r:
        say(f"| {a} | {b:,} |")

if "APPLICATION" in detail:
    dc = next((c for c in detail["APPLICATION"]["dcols"] if "CREATE" in c.upper()), None)
    if dc:
        r = q(f"SELECT FORMAT([{dc}], 'yyyy-MM'), COUNT(*) FROM dbo.APPLICATION WITH (NOLOCK) WHERE [{dc}] >= '2026-01-01' "
              f"GROUP BY FORMAT([{dc}], 'yyyy-MM') ORDER BY 1")
        say(f"\n**ใบคำขอใหม่รายเดือน 2026 (`{dc}`)** — ดูว่า Student ยังสมัครที่ K2 อยู่ไหม\n\n| เดือน | ใบคำขอ |\n|---|---:|")
        for a, b in r:
            say(f"| {a} | {b:,} |")

say(f"\nใช้เวลา {time.time() - t0:.0f} วินาที")
os.makedirs(OUT, exist_ok=True)
stamp = datetime.now().strftime("%Y%m%d")
with open(os.path.join(OUT, f"survey_{stamp}.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(md) + "\n")
with open(os.path.join(OUT, f"survey_{stamp}.csv"), "w", encoding="utf-8-sig", newline="") as f:
    keys = sorted({k for r in rows_csv for k in r}, key=lambda k: ["group", "table"].index(k) if k in ("group", "table") else 9)
    w = csv.DictWriter(f, fieldnames=keys)
    w.writeheader()
    w.writerows(rows_csv)
print(f"บันทึก: {OUT}\\survey_{stamp}.md · .csv")
