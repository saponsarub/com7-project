# -*- coding: utf-8 -*-
"""
CRM_SSOT_Results_v1.pptx — สรุปผล CRM ให้ทีม CRM: ingest raw → clean → silver → gold → mkt_crm_map → .84 + เคสตัวอย่างทุกแบบ (27 พ.ย. 2026)
ใช้ template เดิม (CRM_Cleansing_Plan_v5.pptx: สไลด์ปกเข้ม · แถบซ้าย · โลโก้ · footer) และตัวช่วยจาก build_crm_cleansing_v5.py
ตัวเลข + เคส: 02_code\\gold\\_out\\crm_cases_<วันที่>.json (สร้างด้วย 02_code\\gold\\case_examples.py · ข้อมูลส่วนบุคคลซ่อนแล้ว)

    python build_crm_ssot_results_v1.py
"""
import glob
import json
import os
import sys

from pptx import Presentation
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_crm_cleansing_v5 import (AMBER, AMBER_BG, CARD, FAINT, GREEN, GREEN_BG, INK, LINE, MUTED, NAVY, WHITE,  # noqa: E402
                                    box, must, new_slide, renumber, table, text)

SLIDES = os.path.dirname(HERE)
TPL = os.path.join(SLIDES, "CRM_Cleansing_Plan_v5.pptx")
OUT = os.path.join(SLIDES, "CRM_SSOT_Results_v1.pptx")
DATA = sorted(glob.glob(r"D:\SSOT_TEST\02_code\gold\_out\crm_cases_*.json"))[-1]
D = json.load(open(DATA, encoding="utf-8"))
ST = D["stages"]
CASES = {c["key"]: c for c in D["cases"]}
FOOT = "CRM → SSOT Customer  |  Phase 1 Results"
TABLES = ["customer_master", "members", "member_auth"]
TNAME = {"customer_master": "customer_master", "members": "members", "member_auth": "member_auth"}


def f(n):
    return f"{int(n):,}"


def m(n):
    n = int(n)
    return f"{n / 1e6:.2f}M" if n >= 1e6 else (f"{n / 1e3:.0f}k" if n >= 1e4 else f"{n:,}")


def by(rows, key):
    return {r[key]: r for r in rows}


def idmask(v):
    v = str(v or "")
    return v if len(v) <= 8 else v[:6] + "xxx" + v[-3:]


def dash(v):
    return "–" if v in (None, "", "-") else str(v)


def chip(s, x, y, w, label, fill=GREEN_BG, color=GREEN):
    box(s, x, y, w, 0.30, fill=fill, radius=0.5)
    text(s, x, y + 0.03, w, 0.26, label, size=9, color=color, bold=True, align=PP_ALIGN.CENTER)


def stat(s, x, y, w, label, value, sub="", color=INK, fill=CARD):
    box(s, x, y, w, 1.15, fill=fill, line=LINE)
    text(s, x + 0.2, y + 0.12, w - 0.4, 0.26, label, size=10, color=MUTED)
    text(s, x + 0.2, y + 0.38, w - 0.4, 0.46, value, size=22, color=color, bold=True)
    if sub:
        text(s, x + 0.2, y + 0.82, w - 0.4, 0.26, sub, size=9, color=FAINT)


def note(s, y, label, body, fill=GREEN_BG, color=GREEN, h=0.38):
    chip(s, 0.60, y + 0.04, 1.80, label, fill=fill, color=color)
    text(s, 2.60, y, 10.10, h, body, size=11, anchor=MSO_ANCHOR.MIDDLE)


def rec_table(s, x, y, w, recs, cols=("src_table", "silver_rule", "match_rule", "name_masked", "phone_masked", "email_masked", "birth_masked", "idno_masked"),
              heads=("ตาราง", "silver", "gold", "ชื่อ", "เบอร์", "อีเมล", "วันเกิด", "เลขบัตร"), widths=None, size=9, row_h=0.28, maxrows=8):
    widths = widths or [1.35, 0.55, 0.55, 1.75, 1.20, 2.10, 0.95, 1.35]
    rows = [list(heads)] + [[dash(r.get(c)) for c in cols] for r in recs[:maxrows]]
    if len(recs) > maxrows:
        rows.append([f"… อีก {len(recs) - maxrows} แถว"] + [""] * (len(cols) - 1))
    scale = w / sum(widths)
    return table(s, x, y, w, rows, [c * scale for c in widths], size=size, row_h=row_h, left_cols=tuple(range(len(cols))))


def slide(prs, like, title, sub):
    return new_slide(prs, len(prs.slides), like, title, sub, FOOT)


# ── สไลด์ ─────────────────────────────────────────────────────────────────────────────
def s_title(prs):
    s = prs.slides[0]
    must(s, "CRM Customer", "CRM Customer")
    must(s, "Data Cleansing", "→ SSOT Results")
    must(s, "Phase 1 · Intra-source Deduplication", "raw → silver → gold → MKT map → .84")
    must(s, "Customer Type · Data Quality · Duplicate Check · Next Plan", "ผลจริงบนเครื่อง 250 · กฎจับคู่ · เคสตัวอย่างทุกแบบ · สิ่งที่ขอทีม CRM")
    must(s, "2026-11-13", D["as_of"][:10])
    g = ST["gold"]
    rec = sum(int(r["records"]) for r in ST["silver"])
    for old, new in [("customer_master", "All CRM records"), ("17.88M", m(rec)), ("members", "Unique customers (gold)"),
                     ("8.67M", m(g["masters"])), ("member_auth", "MKT map · persons"), ("1.99M", m(ST["mkt_map"]["persons"]))]:
        must(s, old, new)
    sub = {"Text 8": "customer_master · members · member_auth", "Text 12": "master_id (1 คน 1 แถว)", "Text 16": "cuscode → master_id"}
    for sh in s.shapes:
        if sh.name in sub and sh.has_text_frame:
            p = sh.text_frame.paragraphs[0]
            p.runs[0].text = sub[sh.name]
            for r in p.runs[1:]:
                r.text = ""


def s_flow(prs, like):
    s = slide(prs, like, "Pipeline Overview", "ทุกคืน 01:00 · ดึงเฉพาะที่เปลี่ยน → clean → หาคนซ้ำในตาราง → หาคนซ้ำข้ามตาราง → mapping ให้ MKT")
    raw = sum(int(r["n"]) for r in ST["raw"] if r["tbl"] in TABLES)
    rec = sum(int(r["records"]) for r in ST["silver"])
    uniq_t = sum(int(r["unique_in_table"]) for r in ST["silver"])
    g, mm = ST["gold"], ST["mkt_map"]
    steps = [("1 · Ingest raw", "raw_crm.*", m(raw), "แถวจาก CRM (3 ตารางลูกค้า)", "ทุกคืน · CDC", GREEN_BG, GREEN),
             ("2 · Clean", "silver.crm_*", m(rec), "record ที่ clean แล้ว", "ทุกคืน", GREEN_BG, GREEN),
             ("3 · Silver", "silver_id", m(uniq_t), "คนไม่ซ้ำ (นับแยกตาราง)", "ทุกคืน", GREEN_BG, GREEN),
             ("4 · Gold", "gold.customer_master", m(g["masters"]), "คนไม่ซ้ำ (ข้ามตาราง)", "ทุกคืน", GREEN_BG, GREEN),
             ("5 · MKT map", "gold.mkt_crm_map", m(mm["persons"]), f"คน · {m(mm['cuscodes'])} cuscode", "ทุกคืน", GREEN_BG, GREEN),
             ("6 · .84", "CRM.dbo.crmid", "รอสิทธิ์", "นำเข้า + เทียบกับ crmid ของ MKT", "รอ", AMBER_BG, AMBER)]
    w, gap, y = 1.92, 0.14, 1.75
    for i, (h, tbl, num, sub, st, bg, fg) in enumerate(steps):
        x = 0.60 + i * (w + gap)
        box(s, x, y, w, 2.35, fill=CARD, line=LINE)
        text(s, x + 0.16, y + 0.14, w - 0.3, 0.3, h, size=12, bold=True, color=NAVY)
        text(s, x + 0.16, y + 0.46, w - 0.3, 0.3, tbl, size=9, color=MUTED)
        text(s, x + 0.16, y + 0.86, w - 0.3, 0.5, num, size=22, bold=True, color=fg)
        text(s, x + 0.16, y + 1.38, w - 0.3, 0.5, sub, size=9, color=MUTED)
        chip(s, x + 0.16, y + 1.88, 1.0, st, fill=bg, color=fg)
    note(s, 4.45, "หลักการ", "ไม่แก้ข้อมูลต้นทาง · ทุก record เดิมยังอยู่ครบ ตามกลับได้ด้วยเลขเดิม (gold.customer_xref: src_table + src_id → master_id)")
    note(s, 4.93, "เลขคงที่", "master_id ของคนเดิมไม่เปลี่ยนข้ามรอบ · ถ้ากลุ่มรวม/แยก บันทึกใน gold.id_merge_log")
    note(s, 5.41, "กฎจับคู่", "รวมเมื่อชื่อตรง + หลักฐานอีก 1 อย่าง (เบอร์ · อีเมล · วันเกิด · เลขบัตร · ลิงก์ของ CRM) · เบอร์หรืออีเมลอย่างเดียวไม่รวม")
    note(s, 5.89, "ข้อมูลส่วนบุคคล", "ตัวอย่างในเด็คนี้ซ่อนแล้ว (ชื่อ 2 ตัวแรก · เบอร์ 3 ตัวแรก + 2 ตัวท้าย) · เลขแถวจริงอยู่ในไฟล์ Excel แนบ", fill=AMBER_BG, color=AMBER)


def s_raw(prs, like):
    s = slide(prs, like, "1 · Ingest Raw", "ดึงจาก CRM (Aurora MySQL · อ่านอย่างเดียว) → raw_crm บนเครื่อง 250 · ครั้งแรกโหลดเต็ม แล้วดึงเฉพาะที่เปลี่ยนทุกคืน")
    raw = by(ST["raw"], "tbl")
    ls = by(ST["load_state"], "tbl")
    rows = [["ตาราง", "แถวใน raw", "โหมด", "ดึงถึง (เวลา CRM)", "รอบล่าสุด"]]
    for t in ["customer_master", "members", "member_auth", "customers_order_ingestion"]:
        if t in raw:
            st = ls.get(t, {})
            rows.append([t, f(raw[t]["n"]), st.get("mode", "-") == "incr" and "CDC (เฉพาะที่เปลี่ยน)" or st.get("mode", "-"),
                         str(st.get("watermark") or "-")[:16].replace("T", " "), str(st.get("updated_at") or "-")[:16]])
    table(s, 0.60, 1.60, 12.10, rows, [3.0, 2.0, 2.4, 2.4, 2.3], size=11, row_h=0.40, left_cols=(0, 2))
    note(s, 4.00, "วิธีดึง", "ทีละ ≤ 50,000 แถว · ไม่ SELECT * · ทุกแถวมี _run_id บอกว่ามาจากรอบไหน · สถานะอยู่ใน meta.load_state / load_history")
    note(s, 4.48, "ความเร็ว", "รอบกลางคืน ดึง + เขียนราว 1 นาที (แถวที่เปลี่ยน ~100k–200k ต่อคืน)")
    note(s, 4.96, "ถ้าล้ม", "ตารางที่ดึงไม่สำเร็จ คืนถัดไปทำต่อจากจุดเดิมเอง · ขั้นถัดไปใช้ข้อมูลล่าสุดที่มี")


def s_clean(prs, like):
    s = slide(prs, like, "2 · Clean", "แต่ละ record ถูกจัดรูปแบบก่อนเทียบ — ไม่แก้ค่าต้นทาง เก็บผลไว้ใน silver.crm_<ตาราง>")
    c = by(ST["clean"], "src_table")
    rows = [["", *TABLES]]
    for lab, k in [("Records", "records"), ("เป็นบุคคล", "person"), ("ไม่ใช่บุคคล (นิติบุคคล / ชื่อขยะ / ภายใน)", "not_person"),
                   ("มีคำนำหน้า (แยกเก็บ)", "has_title"), ("เบอร์มือถือใช้ได้", "phone_ok"), ("อีเมลใช้ได้", "email_ok"),
                   ("มีวันเกิด", "birth"), ("  วันเกิด 1 ม.ค. (ไม่ใช้เป็นคีย์)", "birth_jan1"), ("  วันเกิด 1 ม.ค. 1980 (default)", "birth_1980"),
                   ("เลขบัตรผ่าน checksum", "idno_ok"), ("เพศขัดกับคำนำหน้า", "gender_conflict")]:
        rows.append([lab] + [f(c[t][k]) if t in c else "-" for t in TABLES])
    table(s, 0.60, 1.55, 8.20, rows, [3.6, 1.6, 1.5, 1.5], size=10, row_h=0.36)
    x = 9.10
    box(s, x, 1.55, 3.60, 4.30, fill=CARD, line=LINE)
    text(s, x + 0.2, 1.70, 3.2, 0.3, "ทำอะไรบ้าง", size=12, bold=True, color=NAVY)
    text(s, x + 0.2, 2.05, 3.2, 3.8, [
        "ชื่อ: ตัดคำนำหน้า ช่องว่าง จุด ขีด → name_key",
        "คำนำหน้า: เก็บแยก ใช้ดูเพศ / สถานะสมรส",
        "เบอร์: เหลือ 10 หลัก มือถือเท่านั้น",
        "อีเมล: ตัวเล็ก ตรวจรูปแบบ แก้โดเมนพิมพ์ผิด",
        "วันเกิด: ไม่แก้ค่า แปลง พ.ศ. → ค.ศ. · 1 ม.ค. ไม่เป็นคีย์ · 1980-01-01 ไม่คิดช่วงอายุ",
        "เลขบัตร: ตรวจ checksum 13 หลัก",
        "แยกประเภท: บุคคล / นิติบุคคล / ชื่อขยะ / ภายใน"], size=10, spacing=6)


def s_silver(prs, like):
    s = slide(prs, like, "3 · Silver — ซ้ำภายในตาราง", "แต่ละตารางหาคนซ้ำของตัวเองก่อน (silver_id) ด้วยกฎชุดเดียวกับ gold")
    sv = by(ST["silver"], "src_table")
    sr = {}
    for r in ST["silver_rules"]:
        sr.setdefault(r["src_table"], {})[r["rule_code"]] = int(r["n"])
    for i, t in enumerate(TABLES):
        x = 0.60 + i * 4.12
        r = sv[t]
        stat(s, x, 1.55, 3.90, t, f(r["unique_in_table"]), f"คนไม่ซ้ำ จาก {f(r['records'])} record · ซ้ำ {(1 - int(r['unique_in_table']) / int(r['records'])) * 100:.1f}%")
    rows = [["กฎ", "ความหมาย", *TABLES]]
    for code, _k, _l, name, _e in RULE_REF:
        if code in ("BASE", "NONE"):
            continue
        rows.append([code, name] + [f(sr.get(t, {}).get(code, 0)) for t in TABLES])
    table(s, 0.60, 2.95, 12.10, rows, [0.8, 5.0, 2.1, 2.1, 2.1], size=10, row_h=0.33, left_cols=(0, 1))
    text(s, 0.60, 6.05, 12.1, 0.5, "ตัวเลข = จำนวน record ที่ถูกรวมเข้ากลุ่มด้วยกฎนั้น (1 record นับกฎแรงสุดกฎเดียว)", size=9, color=FAINT)


def s_gold(prs, like):
    s = slide(prs, like, "4 · Gold — ซ้ำข้ามตาราง", "รวม 3 ตารางเป็นคนเดียวกัน → gold.customer_master (1 คน 1 แถว · master_id คงที่)")
    g = ST["gold"]
    rec = sum(int(r["records"]) for r in ST["silver"])
    stat(s, 0.60, 1.55, 2.90, "Records ทั้งหมด", m(rec), "3 ตาราง")
    stat(s, 3.65, 1.55, 2.90, "คนไม่ซ้ำ (master_id)", f(g["masters"]), f"ซ้ำ {(1 - int(g['masters']) / rec) * 100:.1f}%", color=GREEN)
    stat(s, 6.70, 1.55, 2.90, "มี crm_id", f(g["with_crm_id"]), "เป็นสมาชิก CRM")
    stat(s, 9.75, 1.55, 2.95, "มี cuscode", f(g["with_cuscode"]), "รหัสลูกค้า ITEC หลัก")
    rows = [["คนหนึ่งมีข้อมูลใน", "คน"]] + [[r["tables"], f(r["masters"])] for r in ST["gold_overlap"]]
    table(s, 0.60, 2.95, 6.30, rows, [4.6, 1.7], size=10, row_h=0.33)
    gr = by(ST["gold_rules"], "rule_code")
    rows = [["กฎ (gold)", "record"]] + [[f"{c} · {n}", f(gr[c]["n"]) if c in gr else "0"] for c, _k, _l, n, _e in RULE_REF if c not in ("BASE", "NONE")]
    table(s, 7.20, 2.95, 5.50, rows, [3.9, 1.6], size=10, row_h=0.33)


def s_rules(prs, like):
    s = slide(prs, like, "Match Rule Codes", "รหัสกฎในตาราง gold.match_rule — ใช้แปล silver_rule / match_rule และ match_by ใน mapping ของ MKT")
    rows = [["รหัส", "ชั้น", "กฎ", "หลักฐานที่ใช้ตัดสินว่าเป็นคนเดียวกัน"]] + [[c, l or "–", n, e] for c, _k, l, n, e in RULE_REF]
    table(s, 0.60, 1.55, 12.10, rows, [0.75, 0.55, 2.8, 8.0], size=9, row_h=0.43, left_cols=(0, 1, 2, 3))
    text(s, 0.60, 6.40, 12.1, 0.3, "ชั้น: L0 ลิงก์ · L1 เลขบัตร · L2 ชื่อ+วันเกิด · L3 เบอร์ · L4 อีเมล · ไม่รวมด้วยชื่ออย่างเดียว / เบอร์อย่างเดียว / อีเมลอย่างเดียว",
         size=9, color=FAINT)


SHORT = {"R0": "ระบบ CRM ผูก record ไว้ด้วยกัน (members → customer_master) และชื่อตรงกัน → รวม · ลิงก์อย่างเดียวไม่รวม",
         "R1": "เลขบัตร 13 หลักตรงกัน (member_auth) · ทั้งระบบมีแค่ 2 record · ตัวอย่างนี้วันเกิดตรงแต่ชื่อต่างกัน → เปลี่ยนชื่อ หรือใช้บัตรคนอื่น? ขอทีม CRM ตรวจ"}


def s_rule_examples(prs, like):
    codes = [c for c, *_ in RULE_REF if f"rule_{c}" in CASES]
    for i in range(0, len(codes), 2):
        pair = codes[i:i + 2]
        s = slide(prs, like, "Examples · " + " / ".join(pair), "ตัวอย่างจริงของแต่ละกฎ (ซ่อนข้อมูลแล้ว) · silver = รวมในตาราง · gold = รวมข้ามตาราง")
        for j, code in enumerate(pair):
            c = CASES[f"rule_{code}"]
            y = 1.55 + j * 2.65
            text(s, 0.60, y, 9.0, 0.32, c["title"], size=13, bold=True, color=NAVY)
            chip(s, 10.70, y, 2.0, f"master {c['master_id']}")
            text(s, 0.60, y + 0.34, 12.1, 0.32, SHORT.get(code, c["why"]), size=10, color=MUTED)
            rec_table(s, 0.60, y + 0.72, 12.10, c["records"], maxrows=4 if j == 0 else 6)


def s_case(prs, like, key, title, sub, insight, cols=None, heads=None, widths=None, maxrows=10, stats=None):
    c = CASES.get(key)
    if not c:
        return
    s = slide(prs, like, title, sub)
    y = 1.55
    if stats:
        for i, (lab, val, sub2) in enumerate(stats):
            stat(s, 0.60 + i * 3.06, y, 2.90, lab, val, sub2)
        y += 1.35
    kw = dict(maxrows=maxrows)
    if cols:
        kw.update(cols=cols, heads=heads, widths=widths)
    rec_table(s, 0.60, y, 12.10, c.get("records", []), **kw)
    note(s, 6.30, "สรุป", insight, h=0.5)


def s_specials(prs, like):
    cr = ("crm_id", "name_masked", "phone_masked", "email_masked", "birth_masked", "created_at", "store_id", "client")
    ch = ("crm_id", "ชื่อ", "เบอร์", "อีเมล", "วันเกิด", "สร้างเมื่อ", "สาขา", "ช่องทาง")
    cw = [1.6, 1.7, 1.2, 2.2, 1.0, 1.9, 0.6, 0.9]
    c = CASES.get("sys_dup")
    if c:
        for r in c["records"]:
            r["crm_id"] = idmask(r.get("crm_id"))
            r["created_at"] = str(r.get("created_at"))[:19]
        st = c["stats"]
        s_case(prs, like, "sys_dup", "Case · ระบบสร้างสมาชิกซ้ำ", f"master {c['master_id']} · 13 crm_id สร้างวินาทีเดียวกัน",
               f"รวมเป็น 1 คนถูกต้อง · ทั้งระบบมีกลุ่มแบบนี้ (ชื่อ + เบอร์ + เวลาสร้างตรงกัน ≥ 5 แถว) {f(st['bursts'])} กลุ่ม รวม {f(st['rows_total'])} แถว "
               f"ใหญ่สุด {st['largest']} แถว → ขอทีม CRM ตรวจหน้าสมัคร (กดซ้ำ / retry)", cr, ch, cw, maxrows=8)
    c = CASES.get("link_email")
    if c:
        st = c["stats"]
        s_case(prs, like, "link_email", "Case · ลิงก์ของ CRM ผูกคนต่างชื่อ", "members หลายคนชี้ customer_master_id เดียวกัน เพราะใช้อีเมลเดียวกัน",
               f"ตัวอย่างนี้: {st['members_linked']} สมาชิก {st['names']} ชื่อ → ตอนนี้แยกเป็น {st['masters_now']} คน · customer_master ที่ผูกสมาชิก ≥ 5 ชื่อ "
               f"มี {f(st['links_with_5plus_names'])} ตัว (มากสุด {st['worst_link_names']} ชื่อ) · กฎใหม่: ลิงก์ต้องมีชื่อ / เลขบัตรตรงด้วย",
               ("src_table", "match_rule", "master_id", "name_masked", "phone_masked", "email_masked"),
               ("ตาราง", "gold", "master_id", "ชื่อ", "เบอร์", "อีเมล"), [1.4, 0.8, 1.4, 2.2, 1.6, 2.6], maxrows=9)
    c = CASES.get("farming")
    if c:
        for r in c["records"]:
            r["crm_id"] = idmask(r.get("crm_id"))
            r["created_at"] = str(r.get("created_at"))[:16]
        s_case(prs, like, "farming", "Case · 1 คน 20 บัญชี", f"master {c['master_id']} · ชื่อ + วันเกิดเดียวกัน แต่คนละเบอร์ คนละอีเมล",
               f"รวมด้วย R7 (ถูกตามกฎ) · สมัครผ่าน portal สาขาเดียวใน 14 ชม. → น่าจะเปิดบัญชีรับโปร · ทั้งระบบมีคนที่มีบัญชี ≥ 5 เบอร์ "
               f"{f(c['stats']['persons'])} คน → ขอทีม CRM ตรวจ", cr, ch, cw, maxrows=8)
    # ชื่อหลายแบบ + 1980
    c, d = CASES.get("name_variants"), CASES.get("dob_1980")
    s = slide(prs, like, "Case · ชื่อหลายแบบ / วันเกิด default", "ชื่อที่พิมพ์ต่างกันยังเป็นคนเดียว · วันเกิดที่ระบบใส่ให้ไม่ใช้ตัดสิน")
    if c:
        text(s, 0.60, 1.55, 6.0, 0.3, "ชื่อเดียวกัน 8 แบบ (master 163220)", size=13, bold=True, color=NAVY)
        rows = [["คำนำหน้าที่กรอก", "มาตรฐาน", "ชื่อ (ยาว)", "นามสกุล (ยาว)", "record"]] + \
               [[dash(r["title_raw"]), dash(r["title_std"]), r["first_len"], r["last_len"], f(r["n"])] for r in c["records"]]
        table(s, 0.60, 1.95, 6.30, rows, [1.45, 1.0, 1.35, 1.6, 0.9], size=9, row_h=0.32, left_cols=(0, 1, 2, 3))
        text(s, 0.60, 5.05, 6.3, 0.8, "ต่างกันแค่คำนำหน้า ช่องว่าง จุด ขีด → ตัดออกก่อนเทียบ ได้ name_key เดียว · คำนำหน้าเก็บแยกไว้", size=10, color=MUTED)
    if d:
        st = d["stats"]
        x = 7.20
        text(s, x, 1.55, 5.5, 0.3, "วันเกิด 1 ม.ค. 1980", size=13, bold=True, color=NAVY)
        stat(s, x, 1.95, 2.65, "customer_master (raw)", f(st["raw_customer_master"]), f"วันอื่นที่เจอบ่อยสุด {f(st['next_top'])}", color=AMBER)
        stat(s, x + 2.85, 1.95, 2.65, "คนใน gold", f(st["masters"]), "age_band = ว่าง")
        text(s, x, 3.30, 5.5, 2.0, ["ค่า default ของระบบ ไม่ใช่วันเกิดจริง",
                                    "ไม่ใช้เป็นคีย์ R7 (เหมือน 1 ม.ค. ทุกปี)",
                                    "ไม่คิดช่วงอายุ · ค่ายังเก็บตามที่กรอก",
                                    "1 ม.ค. ปีอื่นยังคิดช่วงอายุ (ผู้สูงอายุมักมี 1 ม.ค. ในบัตร)"], size=10, spacing=6)
    # เบอร์กลาง + cuscode shared
    c, d = CASES.get("shared_contact"), CASES.get("cuscode_shared")
    s = slide(prs, like, "Case · เบอร์กลาง / cuscode ผูก 2 crm_id", "สองกรณีที่ไม่รวมอัตโนมัติ หรือต้องตรวจเพิ่ม")
    if c:
        st = c["stats"]
        text(s, 0.60, 1.55, 6.0, 0.3, "เบอร์ / อีเมลที่ใช้ร่วม ≥ 5 ชื่อ", size=13, bold=True, color=NAVY)
        stat(s, 0.60, 1.95, 3.0, "เบอร์กลาง", f(st["shared_phones"]), "ไม่ใช้เป็นคีย์")
        stat(s, 3.80, 1.95, 3.0, "อีเมลกลาง", f(st["shared_emails"]), "ไม่ใช้เป็นคีย์")
        text(s, 0.60, 3.30, 6.2, 1.6, [f"ตัวอย่าง: เบอร์เดียว {f(st['records'])} record · {f(st['names'])} ชื่อ → ยังแยกเป็น {f(st['masters'])} คน",
                                       "มักเป็นเบอร์ร้าน / พนักงานกรอกแทนลูกค้า",
                                       "ถ้าใช้เป็นคีย์ จะรวมคนแปลกหน้าเป็นคนเดียว"], size=10, spacing=6)
    if d:
        st = d["stats"]
        x = 7.20
        text(s, x, 1.55, 5.5, 0.3, "1 cuscode ผูก 2 crm_id", size=13, bold=True, color=NAVY)
        stat(s, x, 1.95, 2.65, "cuscode", f(st["cuscodes"]), "ผูกมากกว่า 1 crm_id", color=AMBER)
        stat(s, x + 2.85, 1.95, 2.65, "เป็นคนเดียวกัน", f(st["same_person"]), f"{int(st['same_person']) / max(int(st['cuscodes']), 1) * 100:.0f}% (ตาม gold)")
        text(s, x, 3.30, 5.5, 1.6, ["mapping ใช้ crm_id ที่อัปเดตล่าสุด + ธง cuscode_shared = 1",
                                    "ต้องเทียบกับ CRM.dbo.crmid บน .84 อีกครั้ง",
                                    "ขอทีม CRM ยืนยันว่า cuscode ควรผูกได้ 1 crm_id"], size=10, spacing=6)


def s_map(prs, like):
    s = slide(prs, like, "5 · MKT Map", "gold.mkt_crm_map — 1 แถว = 1 cuscode → unique_customer_id (= master_id) · ไม่แตะตาราง / dashboard เดิมของ MKT")
    mm = ST["mkt_map"]
    stat(s, 0.60, 1.55, 2.90, "cuscode", f(mm["cuscodes"]), "สมาชิกที่มี cuscode")
    stat(s, 3.65, 1.55, 2.90, "คนจริง", f(mm["persons"]), "COUNT(DISTINCT unique_customer_id)", color=GREEN)
    stat(s, 6.70, 1.55, 2.90, "อยู่ในกลุ่มซ้ำ", f(mm["in_dup_group"]), f"มากสุด {mm['max_cuscodes']} cuscode ต่อคน")
    stat(s, 9.75, 1.55, 2.95, "ผูกกับ master", "100%", "แถวหลักตรง cuscode / crm_id ของ master", color=GREEN)
    rows = [["match_by", "กฎ", "cuscode"]] + [[r["match_by"], r["rule_name"] or "-", f(r["n"])] for r in ST["mkt_match_by"]]
    table(s, 0.60, 2.95, 6.30, rows, [1.1, 3.7, 1.5], size=10, row_h=0.33, left_cols=(0, 1))
    box(s, 7.20, 2.95, 5.50, 3.15, fill=CARD, line=LINE)
    text(s, 7.40, 3.07, 5.1, 0.3, "วิธีใช้ฝั่ง MKT", size=12, bold=True, color=NAVY)
    text(s, 7.40, 3.45, 5.1, 2.6, ["นับคนจริง: COUNT(DISTINCT unique_customer_id) หรือ WHERE is_main = 1",
                                   "รวมยอดตามคน: JOIN ตารางเดิมด้วย cuscode แล้ว GROUP BY unique_customer_id",
                                   "ดูว่ารวมด้วยกฎอะไร: JOIN gold.match_rule ON code = match_by",
                                   "ชื่อ / อีเมล / เบอร์ในตารางซ่อนแล้ว (3 ตัวแรก + xxxxx)",
                                   "สร้างใหม่ทุกคืนต่อจาก gold"], size=10, spacing=6)


def s_84(prs, like):
    s = slide(prs, like, "6 · .84 — CRM.dbo.crmid", "ปลายทาง: นำ mapping เข้าเทียบกับ crmid ที่ dashboard ของ MKT ใช้")
    note(s, 1.60, "สถานะ", "รอสิทธิ์อ่าน · user tan-mis เปิดฐาน CRM บนเครื่อง 192.168.43.84 ไม่ได้ (เช็ก 26–27 พ.ย. 2026)", fill=AMBER_BG, color=AMBER)
    note(s, 2.08, "สิ่งที่ขอ", "เจ้าของฐาน CRM: CREATE USER [tan-mis] FOR LOGIN [tan-mis]; GRANT SELECT ON dbo.crmid TO [tan-mis];", fill=AMBER_BG, color=AMBER)
    rows = [["ขั้น", "ทำอะไร", "ผล"],
            ["1", "ดูโครงตาราง crmid (คอลัมน์ · จำนวนแถว · คีย์)", "ยืนยันว่า join ด้วย crmid / cuscode ได้"],
            ["2", "เทียบ crmid ↔ gold.mkt_crm_map", "% ที่เจอ · ที่ไม่เจอเพราะอะไร"],
            ["3", "ตรวจ 526 cuscode ที่ผูก 2 crm_id กับข้อมูลของ MKT", "ตัดสินว่าใช้ crm_id ไหน"],
            ["4", "ส่ง mapping ให้ MKT ใช้ (ตารางแยก ไม่แตะของเดิม)", "dashboard นับคนจริงได้"]]
    table(s, 0.60, 2.75, 12.10, rows, [0.7, 6.4, 5.0], size=11, row_h=0.42, left_cols=(0, 1, 2))


def s_asks(prs, like):
    s = slide(prs, like, "สิ่งที่ขอทีม CRM", "เรื่องที่ต้องให้ทีม CRM ตัดสินใจ / ตรวจ / แก้ที่ต้นทาง")
    rows = [["#", "เรื่อง", "พบอะไร", "ขอให้"],
            ["1", "สมัครสมาชิกซ้ำ", "สมาชิกซ้ำในวินาทีเดียวกัน (เช่น 13 บัญชี)", "ตรวจหน้าสมัคร / API กันกดซ้ำ"],
            ["2", "บัญชีจำนวนมากของคนเดียว", "ชื่อ + วันเกิดเดียวกัน หลายเบอร์ หลายอีเมล", "ตรวจว่าเป็นการเปิดบัญชีรับโปรหรือไม่"],
            ["3", "ลิงก์ customer_master_id", "ผูกคนต่างชื่อเพราะอีเมลเดียวกัน", "ทบทวนเงื่อนไขการผูกในระบบ CRM"],
            ["4", "วันเกิด 1980-01-01", "ค่า default ~22k แถว", "ไม่ใส่ค่า default · ให้ว่างแทน"],
            ["5", "cuscode ผูก 2 crm_id", "526 cuscode", "ยืนยันว่าควรเป็น 1 ต่อ 1"],
            ["6", "เลขบัตรเดียวกัน ชื่อต่าง", "member_auth 2 บัญชีใช้เลขบัตรเดียวกัน (R1)", "ตรวจว่าเปลี่ยนชื่อ หรือใช้บัตรคนอื่น"],
            ["7", "สิทธิ์ .84", "อ่าน CRM.dbo.crmid ไม่ได้", "ให้สิทธิ์อ่านกับ tan-mis"]]
    table(s, 0.60, 1.55, 12.10, rows, [0.5, 2.8, 4.4, 4.4], size=11, row_h=0.50, left_cols=(0, 1, 2, 3))
    text(s, 0.60, 5.75, 12.1, 0.4, "เคสตัวอย่างทั้งหมด (พร้อมเลขแถวจริง) อยู่ในไฟล์แนบ crm_cases_<วันที่>.xlsx", size=10, color=MUTED)


def drop_slides(prs, keep):
    ids = prs.slides._sldIdLst
    for i, sid in reversed(list(enumerate(list(ids)))):
        if i not in keep:
            prs.part.drop_rel(sid.rId)
            ids.remove(sid)


def main():
    global RULE_REF
    sys.path.insert(0, r"D:\SSOT_TEST\02_code")
    from ssot.identity import RULE_REF as RR
    RULE_REF = RR
    prs = Presentation(TPL)
    n0 = len(prs.slides)
    like = prs.slides[2]
    s_title(prs)
    for fn in (s_flow, s_raw, s_clean, s_silver, s_gold, s_rules, s_rule_examples, s_specials, s_map, s_84, s_asks):
        fn(prs, like)
    drop_slides(prs, keep={0} | set(range(n0, len(prs.slides))))
    renumber(prs)
    prs.save(OUT)
    print("saved", OUT, "·", len(prs.slides), "slides · data", DATA)


RULE_REF = []
if __name__ == "__main__":
    main()
