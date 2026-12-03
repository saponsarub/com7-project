# -*- coding: utf-8 -*-
"""
SSOT_Pipeline_CRM_UFUND_v1.pptx — สรุป pipeline CRM และ UFUND (ขั้นตอน · เวลา · ตาราง · สถานะ · งานค้าง) ข้อมูล ณ 2 ธ.ค. 2026
ใช้ template เดิม (CRM_Cleansing_Plan_v5.pptx: สไลด์ปกเข้ม · แถบซ้าย · โลโก้ · footer) และตัวช่วยจาก build_crm_cleansing_v5.py
ตัวเลขนับจากตารางบนเครื่อง 250 วันที่ 2 ธ.ค. 2026 · เวลาแต่ละขั้นจาก log รอบที่ผ่านครบล่าสุด (CRM 30 พ.ย. · UFUND 30 พ.ย.)
ฉบับ HTML: 03_docs\\pipeline_crm_ufund.html

    python build_pipeline_summary_v1.py
"""
import os
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_crm_cleansing_v5 import (AMBER, AMBER_BG, CARD, FAINT, GREEN, GREEN_BG, INK, LINE, MUTED, NAVY, WHITE,  # noqa: E402
                                    box, must, new_slide, renumber, table, text)
from build_crm_ssot_results_v1 import chip, drop_slides  # noqa: E402

SLIDES = os.path.dirname(HERE)
TPL = os.path.join(SLIDES, "CRM_Cleansing_Plan_v5.pptx")
OUT = os.path.join(SLIDES, "SSOT_Pipeline_CRM_UFUND_v1.pptx")
FOOT = "Pipeline CRM · UFUND  |  ข้อมูล ณ 2 ธ.ค. 2026"

CRM, CRM_BG = RGBColor(0x0E, 0x74, 0x72), RGBColor(0xE1, 0xF1, 0xF0)
UF, UF_BG = RGBColor(0xA9, 0x5C, 0x17), RGBColor(0xF8, 0xEB, 0xDD)
RED, RED_BG = RGBColor(0xB0, 0x34, 0x1C), RGBColor(0xFB, 0xE6, 0xE1)


def slide(prs, like, title, sub):
    return new_slide(prs, len(prs.slides), like, title, sub, FOOT)


def arrow(s, x, y, color):
    a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(0.16), Inches(0.20))
    a.fill.solid()
    a.fill.fore_color.rgb = color
    a.line.fill.background()
    a.shadow.inherit = False


def stripe(s, x, y, h, color, w=0.08):
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    r.fill.solid()
    r.fill.fore_color.rgb = color
    r.line.fill.background()
    r.shadow.inherit = False


def station(s, x, y, w, h, color, head, tbl, num="", sub="", when=""):
    """กล่อง 1 ขั้น: หัว · ชื่อตาราง · ตัวเลข · คำอธิบาย · เวลา"""
    box(s, x, y, w, h, fill=WHITE, line=LINE)
    stripe(s, x, y + 0.12, h - 0.24, color, w=0.06)
    text(s, x + 0.18, y + 0.14, w - 0.28, 0.30, head, size=12, bold=True, color=color)
    text(s, x + 0.18, y + 0.46, w - 0.28, 0.44, tbl, size=9, color=MUTED)
    if num:
        text(s, x + 0.18, y + 0.86, w - 0.28, 0.42, num, size=20, bold=True, color=INK)
    if sub:
        text(s, x + 0.18, y + (1.28 if num else 0.90), w - 0.28, 0.44, sub, size=9, color=MUTED)
    if when:
        text(s, x + 0.18, y + h - 0.36, w - 0.28, 0.26, when, size=10, bold=True, color=INK)


def lane(s, y, color, bg, name, sched, sched_fill, sched_color, steps, h=1.95):
    """แถว 1 pipeline: ป้ายซ้าย + กล่องขั้นต่อกันด้วยลูกศร"""
    box(s, 0.60, y, 1.55, h, fill=bg)
    text(s, 0.75, y + 0.18, 1.30, 0.40, name, size=16, bold=True, color=color)
    chip(s, 0.75, y + h - 0.48, 1.25, sched, fill=sched_fill, color=sched_color)
    x0, x1, gap = 2.35, 12.73, 0.26
    w = (x1 - x0 - gap * (len(steps) - 1)) / len(steps)
    for i, st in enumerate(steps):
        x = x0 + i * (w + gap)
        station(s, x, y, w, h, color, *st)
        if i:
            arrow(s, x - gap + 0.05, y + h / 2 - 0.10, color)


def row_note(s, y, label, body, fill, color, h=0.42, label_w=1.55):
    chip(s, 0.60, y + (h - 0.30) / 2, label_w, label, fill=fill, color=color)
    text(s, 0.60 + label_w + 0.20, y, 12.10 - label_w - 0.20, h, body, size=11, anchor=MSO_ANCHOR.MIDDLE)


def panel(s, x, y, w, h, title, lines, color=NAVY, size=11):
    box(s, x, y, w, h, fill=CARD, line=LINE)
    text(s, x + 0.25, y + 0.18, w - 0.5, 0.34, title, size=14, bold=True, color=color)
    body = []
    for ln in lines:
        if isinstance(ln, tuple):                       # (ตัวหนา, ต่อท้าย)
            body.append([(ln[0], {"bold": True}), (ln[1], {})])
        else:
            body.append(ln)
    text(s, x + 0.25, y + 0.62, w - 0.5, h - 0.75, body, size=size, spacing=7)


# ── สไลด์ ─────────────────────────────────────────────────────────────────────────────
def s_title(prs):
    s = prs.slides[0]
    must(s, "CRM Customer", "Pipeline")
    must(s, "Data Cleansing", "CRM · UFUND")
    must(s, "Phase 1 · Intra-source Deduplication", "สรุประบบดึงข้อมูลเข้าเครื่อง 250")
    must(s, "Customer Type · Data Quality · Duplicate Check · Next Plan", "ขั้นตอน · เวลา · ตาราง · สถานะล่าสุด · งานค้าง")
    must(s, "Run date 2026-11-13", "ข้อมูล ณ 2026-12-02")
    for old, new in [("customer_master", "CRM · gold.customer_master"), ("17.88M", "19.00M"),
                     ("members", "UFUND · Ufund_App"), ("8.67M", "1.27M"),
                     ("member_auth", "UFUND · Ufund_Portfolio"), ("1.99M", "522k")]:
        must(s, old, new)
    sub = {"Text 8": "คนไม่ซ้ำ (รอบ 30 พ.ย.)", "Text 12": "ใบสมัคร (รอบ 30 พ.ย.)", "Text 16": "สัญญา · ยอดคงเหลือ 14,603 ล้านบาท"}
    for sh in s.shapes:
        if sh.name in sub and sh.has_text_frame:
            p = sh.text_frame.paragraphs[0]
            p.runs[0].text = sub[sh.name]
            for r in p.runs[1:]:
                r.text = ""


def s_overview(prs, like):
    s = slide(prs, like, "ภาพรวม 2 สาย", "ทั้งสองสายลงเครื่อง 250 · CRM ทำ customer master · UFUND ทำตารางรายงานใน Public-Zone")
    lane(s, 1.65, CRM, CRM_BG, "CRM", "ทุกคืน 01:00", GREEN_BG, GREEN, [
        ("ต้นทาง", "CRM · crm_pool_prod (MySQL)", "", "อ่านอย่างเดียว · ครั้งละ ≤ 50k แถว"),
        ("1 · bronze", "raw_crm.*", "7", "ตาราง · ดึงเฉพาะที่เปลี่ยน"),
        ("2 · clean", "silver.crm_*", "32.2M", "record ที่ clean แล้ว"),
        ("3 · silver", "silver_id", "", "หาคนซ้ำในตารางเดียวกัน"),
        ("4 · gold", "gold.customer_master", "19.0M", "คนไม่ซ้ำ ข้ามตาราง"),
        ("5 · mapping", "gold.mkt_crm_map", "9.04M", "แถวให้ทีม MKT"),
    ])
    lane(s, 3.95, UF, UF_BG, "UFUND", "ยังไม่ตั้งเวลา", AMBER_BG, AMBER, [
        ("ต้นทาง", "ITOS ผ่าน linked server ของ K2", "", "อ่านอย่างเดียว · เพดาน 600 วิ ต่อ query"),
        ("ตารางดิบ", "_db1_.raw_itos.*", "15", "ตาราง · ดึงเฉพาะคอลัมน์ที่ใช้"),
        ("join บน 250", "ตารางพัก _load → ตรวจ → สลับ", "", "ตารางเดิมใช้ได้ระหว่างสร้าง"),
        ("Public-Zone", "Ufund_App · Ufund_Portfolio · collection.closed", "3", "ตารางรายงาน"),
    ])
    text(s, 0.60, 6.20, 12.10, 0.60,
         [[("ตัวเลข: ", {"bold": True}), ("นับจากตารางบนเครื่อง 250 วันที่ 2 ธ.ค. 2026 · gold และตาราง UFUND เป็นผลของรอบ 30 พ.ย.", {})]],
         size=10, color=MUTED)


def s_status(prs, like):
    s = slide(prs, like, "สถานะวันนี้", "สิ่งที่ต้องดูก่อน เรียงจากเรื่องที่ต้องแก้")
    rows = [
        (RED, RED_BG, "ต้องตรวจ", "CRM · silver / gold", "รันอัตโนมัติทุกคืน 01:00",
         "ดึงข้อมูลครบ 7 ตาราง แต่ขั้นต่อจากนั้นหยุดกลางทาง 2 วันติด (1 ธ.ค. ที่ขั้น silver · 2 ธ.ค. ที่ขั้น clean) "
         "โดยไม่มีข้อความ error ใน log → gold.customer_master ค้างที่รอบ 30 พ.ย."),
        (AMBER, AMBER_BG, "รอตั้งเวลา", "UFUND · Ufund_App / Portfolio", "ยังไม่ได้ตั้งรันอัตโนมัติ",
         "รันมือล่าสุด 30 พ.ย. สำเร็จทุกขั้น ใช้ 167 นาที · ข้อมูลในตารางเป็นภาพ ณ วันนั้น จนกว่าจะรันรอบใหม่"),
        (AMBER, AMBER_BG, "รอตั้งเวลา", "UFUND · collection.closed", "ยังไม่ได้ตั้งรันอัตโนมัติ",
         "โหลดเต็มและทดสอบดึงเฉพาะที่เปลี่ยนแล้ว (30 พ.ย.) · 522,866 สัญญา · เสนอตั้งเวลา 02:00"),
        (GREEN, GREEN_BG, "ปกติ", "CRM · ดึงข้อมูล (bronze)", "รอบ 2 ธ.ค.",
         "ครบ 7 ตาราง รวม 3 ตารางใหม่ที่เพิ่ม 1 ธ.ค. · ใช้ 29 นาที (รันช่วงกลางวัน เครื่อง 250 เขียนช้ากว่ากลางคืน)"),
    ]
    y, h = 1.65, 1.08
    for color, bg, label, name, small, body in rows:
        box(s, 0.60, y, 12.10, h, fill=WHITE, line=LINE)
        stripe(s, 0.60, y, h, color, w=0.10)
        text(s, 0.92, y + 0.20, 3.10, 0.34, name, size=13, bold=True)
        text(s, 0.92, y + 0.58, 3.10, 0.30, small, size=10, color=MUTED)
        text(s, 4.15, y + 0.10, 6.75, h - 0.20, body, size=11, anchor=MSO_ANCHOR.MIDDLE)
        chip(s, 11.15, y + (h - 0.30) / 2, 1.35, label, fill=bg, color=color)
        y += h + 0.16


def s_crm_steps(prs, like):
    s = slide(prs, like, "CRM · 5 ขั้นและเวลา", "ไฟล์เดียว silver\\crm\\pipeline.py รันตามลำดับ · Task Scheduler \"SSOT pipeline crm\" ทุกคืน 01:00")
    steps = [("1 · bronze", "bronze/crm/nightly.py", "ดึงข้อมูลใหม่จาก CRM → raw_crm", "1.5 นาที", "รอบ 2 ธ.ค. 29 นาที (กลางวัน)"),
             ("2 · clean", "silver/crm/run_clean.py", "clean ชื่อ · เบอร์ · เลขบัตร · จังหวัด → silver.crm_*", "1 นาที", ""),
             ("3 · silver", "silver/crm/run_silver.py", "หาคนซ้ำในตารางเดียวกัน → silver_id", "11 นาที", ""),
             ("4 · gold", "gold/run_gold.py", "หาคนซ้ำข้ามตาราง → gold.customer_master", "26 นาที", ""),
             ("5 · mapping", "gold/build_mkt_map.py --apply", "ตารางจับคู่ให้ทีม MKT → gold.mkt_crm_map", "–", "ไม่ได้จับเวลาแยก")]
    w, gap, y, h = 2.26, 0.20, 1.65, 2.30
    for i, (head, f, what, t, extra) in enumerate(steps):
        x = 0.60 + i * (w + gap)
        box(s, x, y, w, h, fill=CARD, line=LINE)
        text(s, x + 0.18, y + 0.16, w - 0.3, 0.30, head, size=13, bold=True, color=CRM)
        text(s, x + 0.18, y + 0.50, w - 0.3, 0.30, f, size=8, color=MUTED)
        text(s, x + 0.18, y + 0.84, w - 0.3, 0.70, what, size=10)
        text(s, x + 0.18, y + 1.56, w - 0.3, 0.40, t, size=20, bold=True, color=INK)
        if extra:
            text(s, x + 0.18, y + 1.96, w - 0.3, 0.26, extra, size=8, color=MUTED)
        if i:
            arrow(s, x - gap + 0.02, y + h / 2 - 0.10, CRM)
    text(s, 0.60, 4.08, 12.10, 0.30, [[("รวมราว 40 นาที ", {"bold": True}), ("ถึงขั้น gold (รอบ 30 พ.ย. 09:47 → 10:26)", {})]], size=11, color=MUTED)
    row_note(s, 4.55, "ถ้าล้ม", "bronze ล้มบางตาราง → ทำขั้นต่อไปด้วยข้อมูลที่มี · ขั้นอื่นล้ม → หยุดทันที เพราะขั้นต่อไปใช้ผลของขั้นก่อน", CRM_BG, CRM)
    row_note(s, 5.07, "กันรันซ้อน", "ล็อก pipeline:ssot บนเครื่อง 250 · มีรอบอื่นค้างอยู่ รอบใหม่ออกเลย", CRM_BG, CRM)
    row_note(s, 5.59, "รันเอง", "python pipeline.py   ·   --from clean (ข้ามดึงข้อมูล)   ·   --from gold", CRM_BG, CRM)
    row_note(s, 6.11, "ต้องแก้", "error ของแต่ละขั้นไม่ลง log (Task Scheduler ไม่เก็บหน้าจอ) → 2 คืนล่าสุดหยุดโดยไม่รู้สาเหตุ", RED_BG, RED)


def s_crm_tables(prs, like):
    s = slide(prs, like, "CRM · ตารางที่ดึง 7 ตาราง", "จาก crm_pool_prod → raw_crm · ตั้งรายการตารางที่ config.py (TABLES)")
    rows = [["ตารางใน CRM", "เก็บอะไร", "แถว", "ดึงยังไงทุกคืน", "ไปถึงขั้น"],
            ["customer_master", "ลูกค้าหลัก · ธง BU · consent · ยอดสะสม", "21.1M", "เฉพาะที่เปลี่ยน ตาม updated_at", "gold"],
            ["members", "สมาชิก 7Club", "9.04M", "เฉพาะที่เปลี่ยน ตาม updated_at", "gold"],
            ["member_auth", "บัญชีล็อกอิน (ที่เดียวที่มีเลขบัตร)", "2.08M", "แถวใหม่อย่างเดียว ตาม created_at", "gold"],
            ["customers_order_ingestion", "หัวออเดอร์ทุกช่องทาง", "12.5M", "ตาม order_date ย้อน 7 วัน", "raw"],
            ["customers_order_mkp", "ออเดอร์ Shopee / Lazada / TikTok", "1.8k", "เฉพาะที่เปลี่ยน ตาม updated_at", "raw · ใหม่"],
            ["member_line_accounts", "บัญชี LINE ที่ผูกไว้", "503k", "เฉพาะที่เปลี่ยน ตาม updated_at", "raw · ใหม่"],
            ["member_backup_register", "สำรองการสมัคร (เห็นได้ 4 คอลัมน์)", "201k", "โหลดใหม่ทั้งตารางทุกคืน", "raw · ใหม่"]]
    table(s, 0.60, 1.60, 12.10, rows, [2.75, 3.75, 1.05, 3.20, 1.35], size=11, row_h=0.42, left_cols=(0, 1, 3, 4),
          highlight=lambda i, j: CRM_BG if i >= 5 else None)
    row_note(s, 5.20, "ใหม่ 1 ธ.ค.", "3 ตารางสุดท้ายเก็บแค่ขั้น raw · clean / silver / gold ยังไม่ได้ใช้ · เพิ่มเวลาต่อคืนราว 1.5–3 นาที", CRM_BG, CRM)
    row_note(s, 5.72, "ไปถึง gold", "ขั้น clean ใช้ 3 ตารางลูกค้า (customer_master · members · member_auth) · ออเดอร์ยังอยู่ที่ raw", CRM_BG, CRM)
    row_note(s, 6.24, "ข้อมูลส่วนตัว", "ทุกตารางอยู่ใน _db1_ ของเรา ไม่ได้ส่งออกไป Public-Zone", AMBER_BG, AMBER)


def s_crm_cdc(prs, like):
    s = slide(prs, like, "CRM · ดึงเฉพาะที่เปลี่ยนทำงานยังไง", "ทุกคืนดึงแค่แถวที่ใหม่หรือถูกแก้ตั้งแต่รอบก่อน ไม่ดึงทั้งตารางซ้ำ")
    panel(s, 0.60, 1.65, 5.90, 3.35, "ต่อ 1 ตาราง ทำ 3 ขั้น", [
        ("① แถวที่ถูกแก้  ", "อ่านแถวที่ updated_at ใหม่กว่ารอบก่อน ย้อนเผื่อ 1 วัน · ลบแถว id เดียวกันแล้วใส่ฉบับใหม่ จึงไม่ซ้ำ"),
        ("② แถวใหม่  ", "อ่านแถวที่ id มากกว่าที่มีอยู่"),
        ("③ จำเวลา  ", "เก็บเวลาเริ่มรอบไว้ใน meta.load_state รอบหน้าเริ่มต่อจากตรงนี้"),
    ], color=CRM)
    panel(s, 6.80, 1.65, 5.90, 3.35, "ข้อจำกัด", [
        ("แถวที่ถูกลบ  ", "ใน CRM ยังค้างฝั่งเรา → เดือนละครั้งรัน --restart โหลดตารางนั้นใหม่"),
        ("member_auth  ", "ไม่มี updated_at → เห็นแค่แถวใหม่"),
        ("ออเดอร์  ", "ถูกแก้หลังวันสั่งซื้อเกิน 7 วัน จะไม่ถูกดึงซ้ำ"),
        ("กลางวัน  ", "เขียนช้ากว่ากลางคืนหลายเท่า (50k แถว: 3–13 วิ กลางคืน · 26–104 วิ กลางวัน)"),
    ], color=RED)
    box(s, 0.60, 5.25, 12.10, 1.45, fill=CRM_BG)
    text(s, 0.85, 5.40, 11.6, 0.32, "ตารางที่ทำแบบนี้ไม่ได้: member_backup_register", size=13, bold=True, color=CRM)
    text(s, 0.85, 5.80, 11.6, 0.80,
         "บัญชีของเราเห็นแค่ 4 คอลัมน์ ไม่มี id และคอลัมน์เวลา → โหลดใหม่ทั้งตารางทุกคืน (~2 แสนแถว · 1–3 นาที) · "
         "อ่านลงตารางพักก่อน ถ้าจำนวนแถวเปลี่ยนระหว่างอ่านจะอ่านใหม่ แล้วสลับเข้า raw ทีเดียว ระหว่างโหลดคนอ่านยังเห็นของเมื่อวานครบ",
         size=11)


def s_uf_steps(prs, like):
    s = slide(prs, like, "UFUND · ขั้นตอนและเวลา", "ไฟล์เดียว pipeline_ufund.py · รอบ 30 พ.ย. สำเร็จทุกขั้น รวม 167 นาที")
    steps = [("ใบสมัคร", "apps · track · ตารางเล็ก", 7.3, "ทีละเดือน"),
             ("ใบเสนอราคา", "raw_itos.ufund_quotation", 115.9, "อ่านไหลยาวรอบเดียว"),
             ("build Ufund_App", "join บน 250 → สลับตาราง", 0.3, ""),
             ("Ufund_Portfolio", "ดึงดิบ + build", 43.8, "งวดผ่อน 12M แถว")]
    total = sum(st[2] for st in steps)
    # แถบสัดส่วนเวลา
    x, y, W, H = 0.60, 1.70, 12.10, 0.62
    shades = [RGBColor(0xD9, 0xA7, 0x76), UF, RGBColor(0xE8, 0xC9, 0xA8), RGBColor(0xC2, 0x84, 0x4C)]
    for (head, _, mins, _), col in zip(steps, shades):
        w = max(W * mins / total, 0.06)
        r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(H))
        r.fill.solid()
        r.fill.fore_color.rgb = col
        r.line.color.rgb = WHITE
        r.shadow.inherit = False
        if w > 1.3:
            text(s, x + 0.12, y + 0.16, w - 0.2, 0.32, f"{head} · {mins:.0f} นาที", size=11, bold=True, color=WHITE)
        x += w
    text(s, 0.60, 2.40, 12.10, 0.30, "ใบเสนอราคากินเวลา 69% ของรอบ เพราะตาราง INTERFACE_QUOTATIONS ที่ ITOS ไม่มี index", size=10, color=MUTED)
    w, gap, y, h = 2.88, 0.19, 2.95, 1.55
    for i, (head, sub, mins, extra) in enumerate(steps):
        bx = 0.60 + i * (w + gap)
        box(s, bx, y, w, h, fill=CARD, line=LINE)
        text(s, bx + 0.2, y + 0.15, w - 0.35, 0.30, head, size=13, bold=True, color=UF)
        text(s, bx + 0.2, y + 0.48, w - 0.35, 0.28, sub, size=9, color=MUTED)
        t = f"{mins:.1f} นาที" if mins >= 1 else f"{mins * 60:.0f} วินาที"
        text(s, bx + 0.2, y + 0.78, w - 0.35, 0.40, t, size=20, bold=True)
        if extra:
            text(s, bx + 0.2, y + 1.20, w - 0.35, 0.26, extra, size=9, color=MUTED)
    row_note(s, 4.75, "แบบเร็ว", "python pipeline_ufund.py --quick  ข้ามใบเสนอราคา ≈ 50 นาที (ใบสมัครใหม่หลังรอบใบเสนอราคาล่าสุดจะยังไม่มีรุ่นสินค้า)", UF_BG, UF)
    row_note(s, 5.27, "ทำไมดึงดิบ", "linked server ตัด query ที่เกิน 600 วิ · join 10 ตารางบน ITOS ไม่ทันทุกแบบที่ลอง → ดึงเฉพาะคอลัมน์ที่ใช้มา join บน 250", UF_BG, UF)
    row_note(s, 5.79, "ถ้าล้ม", "ตารางเดิมใน Public-Zone ยังใช้ได้ครบ · ฝั่งใบสมัครล้ม ยังทำ Portfolio ต่อ · จบรอบส่งอีเมลสรุป (สถานะ + ตัวเลข)", UF_BG, UF)
    row_note(s, 6.31, "ขอทีม ITOS", "สร้าง index ที่ QUOTATION_ID ของ INTERFACE_QUOTATIONS → ขั้นที่ช้าที่สุดจะเร็วขึ้นมาก", AMBER_BG, AMBER)


def s_uf_tables(prs, like):
    s = slide(prs, like, "UFUND · ตารางปลายทาง", "อยู่ในฐาน [Public-Zone] บนเครื่อง 250 · ตารางดิบอยู่ที่ _db1_.raw_itos (15 ตาราง)")
    rows = [["ตาราง", "1 แถว =", "แถว", "อัปเดตล่าสุด", "วิธีอัปเดต"],
            ["Operation.Ufund_App", "ใบสมัคร 1 ใบ", "1,268,409", "30 พ.ย. 12:39", "สร้างใหม่ทั้งตาราง · ตรวจแล้วค่อยสลับ"],
            ["Operation.Ufund_Portfolio", "สัญญา 1 สัญญา (สถานะ ณ วันที่รัน)", "521,602", "30 พ.ย. 13:23", "สร้างใหม่ทั้งตาราง · ตรวจแล้วค่อยสลับ"],
            ["collection.closed", "สัญญา 1 สัญญา + วันชำระล่าสุด", "522,866", "30 พ.ย. 17:46", "โหลดเต็ม 1.5 นาที · ดึงเฉพาะที่เปลี่ยน 2 นาที"]]
    table(s, 0.60, 1.60, 12.10, rows, [2.75, 3.20, 1.30, 1.65, 3.20], size=11, row_h=0.46, left_cols=(0, 1, 3, 4))
    panel(s, 0.60, 3.70, 5.90, 3.05, "ตรวจก่อนสลับทุกครั้ง", [
        ("สร้างที่ตารางพัก  ", "…_load แล้วตรวจจำนวนแถว = ใบไม่ซ้ำ = ใบดิบ และคีย์ไม่ซ้ำ"),
        ("ผ่านแล้วค่อยสลับชื่อ  ", "คนอ่านไม่เจอตารางว่างระหว่างสร้าง"),
        ("กันรันซ้อน  ", "ไฟล์ _out\\pipeline.lock (เครื่องดับกลางรอบ ลบไฟล์ก่อนรันใหม่)"),
    ], color=UF)
    panel(s, 6.80, 3.70, 5.90, 3.05, "collection.closed", [
        ("ดึงเฉพาะที่เปลี่ยน  ", "ตามวันที่ 5 คอลัมน์ (สร้าง · แก้ · งวด · ชำระล่าสุด) ย้อน 1 วัน"),
        ("แถวที่หายจากต้นทาง  ", "ลบออก เฉพาะเมื่อต้นทางมีคีย์ ≥ 90% ของปลายทาง"),
        ("ต้องตัดสินใจ  ", "ชื่อบอกว่าปิด แต่เก็บทุกสถานะ (กรองเฉพาะปิดเหลือ 24,132) · มีชื่อลูกค้าใน Public-Zone"),
    ], color=UF)


def s_compare(prs, like):
    s = slide(prs, like, "เทียบ 2 สาย", "")
    rows = [["", "CRM", "UFUND"],
            ["ต้นทาง", "CRM (MySQL บน AWS) อ่านตรง", "ITOS อ่านผ่าน linked server ของ K2"],
            ["ปลายทาง", "_db1_: raw_crm → silver → gold", "_db1_.raw_itos → [Public-Zone] Operation / collection"],
            ["ใช้ทำอะไร", "SSOT customer master · mapping ให้ทีม MKT", "ตารางรายงานใบสมัคร · สัญญา · collection"],
            ["วิธีอัปเดต", "ดึงเฉพาะที่เปลี่ยน (1 ตารางโหลดใหม่ทั้งหมด)", "สร้างใหม่ทั้งตาราง · collection.closed ดึงเฉพาะที่เปลี่ยนได้"],
            ["เวลาต่อรอบ", "~40 นาที (ถึงขั้น gold)", "~2 ชม. 47 นาที · แบบเร็ว ~50 นาที"],
            ["ตั้งเวลา", "ทุกคืน 01:00 (ตั้งแล้ว)", "ยังไม่ได้ตั้ง"],
            ["กันรันซ้อน", "ล็อกบนเครื่อง 250", "ไฟล์ _out\\pipeline.lock"],
            ["แจ้งผล", "ดูใน log · meta.load_history", "อีเมลสรุปทุกรอบ"],
            ["ข้อมูลส่วนตัว", "เก็บใน _db1_ เท่านั้น", "ซ่อนเป็น 'xx' ตาม query ต้นฉบับ · collection.closed มีชื่อลูกค้า"]]
    hl = {(6, 1): GREEN_BG, (6, 2): AMBER_BG}
    table(s, 0.60, 1.35, 12.10, rows, [1.90, 4.70, 5.50], size=11, row_h=0.50, left_cols=(0, 1, 2), first_bold=True,
          highlight=lambda i, j: hl.get((i, j)))


def s_todo(prs, like):
    s = slide(prs, like, "งานค้าง", "เรียงตามความสำคัญ")
    items = [("ด่วน", RED_BG, RED, "หาสาเหตุที่ CRM หยุดหลังขั้นดึงข้อมูล 2 คืนติด แล้วรัน pipeline.py --from clean ให้ gold กลับมาเป็นปัจจุบัน · ให้ pipeline เขียน error ลง log", "ทีม SSOT"),
             ("ตั้งเวลา", AMBER_BG, AMBER, "ตั้งรัน UFUND อัตโนมัติ (schedule_pipeline.ps1 -At \"01:00\") และ collection.closed (เสนอ 02:00)", "ทีม SSOT"),
             ("ตัดสินใจ", AMBER_BG, AMBER, "collection.closed เก็บทุกสถานะหรือเฉพาะปิด (24,132 สัญญา) · ชื่อลูกค้าอยู่ใน Public-Zone ได้ไหม", "เจ้าของรายงาน"),
             ("ขอ", AMBER_BG, AMBER, "index ตารางใบเสนอราคาที่ ITOS · ยืนยันว่า DV = อนุมัติ เพื่อเติมวันอนุมัติ", "ทีม ITOS"),
             ("ขอ", AMBER_BG, AMBER, "สิทธิ์อ่าน id และ updated_at ของ member_backup_register จะได้เลิกโหลดใหม่ทั้งตาราง", "ทีม CRM")]
    y, h = 1.65, 0.86
    for label, bg, fg, body, who in items:
        box(s, 0.60, y, 12.10, h, fill=WHITE, line=LINE)
        chip(s, 0.85, y + (h - 0.30) / 2, 1.15, label, fill=bg, color=fg)
        text(s, 2.25, y + 0.08, 8.40, h - 0.16, body, size=11, anchor=MSO_ANCHOR.MIDDLE)
        text(s, 10.85, y + 0.08, 1.65, h - 0.16, who, size=10, color=MUTED, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.RIGHT)
        y += h + 0.14


def main():
    prs = Presentation(TPL)
    n0 = len(prs.slides)
    like = prs.slides[2]
    s_title(prs)
    for fn in (s_overview, s_status, s_crm_steps, s_crm_tables, s_crm_cdc, s_uf_steps, s_uf_tables, s_compare, s_todo):
        fn(prs, like)
    drop_slides(prs, keep={0} | set(range(n0, len(prs.slides))))
    renumber(prs)
    prs.save(OUT)
    print("saved", OUT, "·", len(prs.slides), "slides")


if __name__ == "__main__":
    main()
