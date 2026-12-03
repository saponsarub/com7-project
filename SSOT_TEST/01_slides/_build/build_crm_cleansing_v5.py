# -*- coding: utf-8 -*-
"""
CRM_Cleansing_Plan_v4 → v5  และ  Customer_Cleansing_SSOT_v9 → v10  (comment ทีม 2026-11-20)
  ข้อ 1  "How we count unique" แถว #3 (Thai ↔ English) รู้ได้ไงว่าตรงกัน · AI?  → สไลด์ใหม่อธิบายกฎ R6
  ข้อ 2  คำนำหน้า: ตัดจากชื่อได้ แต่เก็บไว้ (reconcile เพศ · สถานะสมรส)        → แก้ข้อความ + สไลด์ใหม่
  ข้อ 3  วันเกิด: ไม่ clean · นับ 1 ม.ค. รายช่วงอายุ ให้ทีม CRM พิจารณา          → แก้ข้อความ + สไลด์ใหม่
ตัวเลขสไลด์ใหม่มาจาก 02_code/cleansing/_out/crm_title_birth_<วันที่>.json (crm_title_birth_counts.py)

    python build_crm_cleansing_v5.py
"""
import copy
import glob
import json
import os
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
SLIDES = os.path.dirname(HERE)
SRC_CRM = r"C:\Users\Sapon.S\Downloads\CRM_Cleansing_Plan_v4.pptx"
OUT_CRM = os.path.join(SLIDES, "CRM_Cleansing_Plan_v5.pptx")
SRC_ALL = os.path.join(SLIDES, "_archive", "Customer_Cleansing_SSOT_v9.pptx")
OUT_ALL = os.path.join(SLIDES, "Customer_Cleansing_SSOT_v10.pptx")
COUNTS = sorted(glob.glob(r"D:\SSOT_TEST\02_code\cleansing\_out\crm_title_birth_*.json"))[-1]

NAVY, INK, MUTED, FAINT = RGBColor(0x23, 0x4B, 0x5E), RGBColor(0x1E, 0x2A, 0x33), RGBColor(0x6B, 0x76, 0x80), RGBColor(0x98, 0xA3, 0xAD)
GREEN, GREEN_BG, CARD, LINE = RGBColor(0x2E, 0x7D, 0x5B), RGBColor(0xE3, 0xF2, 0xEC), RGBColor(0xF5, 0xF7, 0xF8), RGBColor(0xDD, 0xE2, 0xE6)
AMBER, AMBER_BG, WHITE = RGBColor(0x9A, 0x65, 0x12), RGBColor(0xFD, 0xF1, 0xDE), RGBColor(0xFF, 0xFF, 0xFF)
FONT, FONT_B = "Segoe UI", "Segoe UI Semibold"


# ── ตัวช่วย ───────────────────────────────────────────────────────────────────────────
def set_font(run, name):
    """ตั้งฟอนต์ latin + ea + cs (เหมือนเด็คเดิม) — ไม่งั้นตัวไทยใช้ฟอนต์ theme แล้วตัวเล็กผิดสัดส่วน"""
    from pptx.oxml.ns import qn
    run.font.name = name
    rpr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rpr.find(qn(tag))
        if el is None:
            el = rpr.makeelement(qn(tag), {})
            rpr.append(el)
        el.set("typeface", name)


def replace_text(slide, old, new):
    """แทนข้อความระดับย่อหน้า (เก็บรูปแบบของ run แรก) · คืนจำนวนที่แทน"""
    n = 0
    frames = [sh.text_frame for sh in slide.shapes if sh.has_text_frame]
    for sh in slide.shapes:
        if sh.has_table:
            frames += [c.text_frame for r in sh.table.rows for c in r.cells]
    for tf in frames:
        for p in tf.paragraphs:
            full = "".join(r.text for r in p.runs)
            if old in full and p.runs:
                p.runs[0].text = full.replace(old, new)
                for r in p.runs[1:]:
                    r.text = ""
                n += 1
    return n


def must(slide, old, new):
    if not replace_text(slide, old, new):
        sys.exit(f"ไม่พบข้อความ: {old!r}")


def text(slide, x, y, w, h, s, size=12, color=INK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=None):
    """กล่องข้อความ · s เป็น str หรือ list ของย่อหน้า · ย่อหน้าเป็น str หรือ list ของ (ข้อความ, dict รูปแบบ)"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    paras = s if isinstance(s, list) else [s]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if spacing:
            p.space_after = Pt(spacing)
        for t, f in (para if isinstance(para, list) else [(para, {})]):
            r = p.add_run()
            r.text = t
            r.font.size = Pt(f.get("size", size))
            set_font(r, FONT_B if f.get("bold", bold) else FONT)
            r.font.color.rgb = f.get("color", color)
    return tb


def box(slide, x, y, w, h, fill=CARD, line=None, radius=0.04):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = radius
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line:
        s.line.color.rgb = line
        s.line.width = Pt(0.75)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    return s


def table(slide, x, y, w, rows, col_w, size=11, hdr_fill=NAVY, first_bold=False, row_h=0.34, highlight=None, left_cols=(0,)):
    t = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(row_h * len(rows))).table
    for j, cw in enumerate(col_w):
        t.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        t.rows[i].height = Inches(row_h)
        for j, v in enumerate(row):
            c = t.cell(i, j)
            c.margin_left = c.margin_right = Inches(0.08)
            c.margin_top = c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            hl = highlight and highlight(i, j)
            c.fill.fore_color.rgb = hdr_fill if i == 0 else (hl or WHITE)
            p = c.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j in left_cols else PP_ALIGN.RIGHT
            r = p.add_run()
            r.text = str(v)
            r.font.size = Pt(size)
            set_font(r, FONT_B if (i == 0 or (first_bold and j == 0)) else FONT)
            r.font.color.rgb = WHITE if i == 0 else INK
    return t


def new_slide(prs, after, like, title, subtitle, footer):
    """สไลด์ใหม่โครงเดียวกับเด็ค (แถบซ้าย · หัวเรื่อง · โลโก้ · footer) วางต่อจากสไลด์ที่ after (1-based)"""
    s = prs.slides.add_slide(like.slide_layout)
    for sh in like.shapes:                       # แถบซ้าย + โลโก้ คัดลอกจากสไลด์ต้นแบบ
        if sh.shape_type == 13:
            import io
            s.shapes.add_picture(io.BytesIO(sh.image.blob), sh.left, sh.top, sh.width, sh.height)
        elif sh.left == 0 and sh.top == 0 and not sh.has_text_frame or (sh.left == 0 and sh.width < Inches(0.2)):
            s.shapes._spTree.append(copy.deepcopy(sh._element))
    text(s, 0.60, 0.38, 10.40, 0.60, title, size=26, bold=True)
    text(s, 0.60, 0.98, 10.80, 0.36, subtitle, size=13, color=MUTED)
    text(s, 0.60, 7.02, 6.00, 0.28, footer, size=9, color=FAINT)
    text(s, 12.20, 7.02, 0.60, 0.28, "", size=9, color=FAINT, align=PP_ALIGN.RIGHT).name = "PageNo"
    ids = prs.slides._sldIdLst
    el = ids[-1]
    ids.remove(el)
    ids.insert(after, el)
    return s


def renumber(prs):
    for i, s in enumerate(prs.slides, 1):
        for sh in s.shapes:
            if sh.has_text_frame and abs(sh.left - Inches(12.20)) < Inches(0.05) and abs(sh.top - Inches(7.02)) < Inches(0.05):
                tf = sh.text_frame
                if tf.paragraphs[0].runs:
                    tf.paragraphs[0].runs[0].text = str(i)
                    for r in tf.paragraphs[0].runs[1:]:
                        r.text = ""
                else:
                    r = tf.paragraphs[0].add_run()
                    r.text = str(i)
                    r.font.size, r.font.name, r.font.color.rgb = Pt(9), FONT, FAINT
                tf.paragraphs[0].alignment = PP_ALIGN.RIGHT


def fmt(n):
    return f"{n:,.0f}"


def short(v):
    return f"{v / 1e6:.2f}M" if v >= 1e6 else f"{v / 1e3:.0f}k" if v >= 10_000 else fmt(v)


# ── ตัวเลขจากการนับ ────────────────────────────────────────────────────────────────────
C = json.load(open(COUNTS, encoding="utf-8"))
CM, MB = C["sets"]["customer_master"], C["sets"]["members"]
BANDS = ["<20", "20-39", "40-59", "60-69", "70+"]


def jan1_rows(S):
    out = []
    for b in BANDS:
        a, j = S["age_band_all"].get(b, 0), S["age_band_jan1"].get(b, 0)
        out.append((b, a, j, 100 * j / a if a else 0))
    return out


def conflict(S):
    x = S["title_gender_vs_source_gender"]
    both = sum(v for k, v in x.items() if k.split("|")[0] != "-" and k.split("|")[1] != "-")
    bad = x.get("M|F", 0) + x.get("F|M", 0)
    return both, bad


# ══ เด็ค CRM v5 ═══════════════════════════════════════════════════════════════════════
def slide_r6(s):
    """ข้อ 1 · แถว #3 จับคู่ข้ามภาษาได้ยังไง"""
    text(s, 0.60, 1.55, 7.6, 0.32, "Row #3   สมชาย ใจดี  ↔  Somchai Jaidee  —  merged only if all 3 checks pass",
         size=13, color=NAVY, bold=True)
    steps = [
        ("1", "Same contact", "Both records have the same mobile (or email) after normalising.  "
                              "A mobile / email used by 5+ different names (shop phone, staff email) is never used."),
        ("2", "First sounds agree", "First letter of the first name and of the surname fall in the same sound group:  "
                                    "ส ศ ษ ซ = S  ·  จ ฉ ช = J / C  ·  ก ข ค = K / G  ·  ป พ = P  ·  ต ท ธ = T …\n"
                                    "สมชาย → S · ใจดี → J      Somchai → S · Jaidee → J   ✓"),
        ("3", "One name per language", "On that mobile there is exactly 1 Thai name and 1 English name.  "
                                       "Two different Thai (or English) names on the same mobile → not merged."),
    ]
    y = 2.05
    for n, head, body in steps:
        box(s, 0.60, y, 7.6, 1.18, fill=CARD)
        c = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.80), Inches(y + 0.22), Inches(0.42), Inches(0.42))
        c.fill.solid(); c.fill.fore_color.rgb = NAVY; c.line.fill.background(); c.shadow.inherit = False
        tf = c.text_frame; tf.margin_left = tf.margin_right = 0
        r = tf.paragraphs[0].add_run(); r.text = n; r.font.size, r.font.color.rgb = Pt(14), WHITE; set_font(r, FONT_B)
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER
        text(s, 1.40, y + 0.16, 6.6, 0.32, head, size=14, color=NAVY, bold=True)
        text(s, 1.40, y + 0.48, 6.65, 0.66, body, size=11, color=INK)
        y += 1.30
    text(s, 0.60, y + 0.02, 7.6, 0.5, [[("Result  ", {"bold": True, "color": GREEN}),
                                        ("the two records get the same customer group, tagged with rule R6 — every merge can be traced back.",
                                         {"color": INK})]], size=11.5)
    # ขวา: AI ไหม · ตัวเลข · ข้อจำกัด
    box(s, 8.55, 1.55, 4.2, 1.55, fill=GREEN_BG)
    text(s, 8.80, 1.70, 3.75, 1.3, [[("Is this AI?", {"bold": True, "size": 15, "color": GREEN})],
                                    [("No. Fixed rules written by the data team (dictionary + sound groups).  "
                                      "Same input → same result, and each rule can be switched off on its own.", {"size": 11})]],
         spacing=4)
    box(s, 8.55, 3.25, 4.2, 1.45, fill=CARD)
    text(s, 8.80, 3.38, 3.75, 0.3, "Merged by R6", size=13, color=NAVY, bold=True)
    text(s, 8.80, 3.72, 3.75, 0.9, [[("customer_master  ", {}), ("65,380", {"bold": True})],
                                    [("members  ", {}), ("5,707", {"bold": True}), ("   ·   member_auth  ", {}), ("902", {"bold": True})],
                                    [("= 2.6% of the merges in customer_master — Name + Mobile does most of the work",
                                      {"size": 10, "color": MUTED})]],
         size=12, spacing=3)
    box(s, 8.55, 4.85, 4.2, 1.95, fill=AMBER_BG)
    text(s, 8.80, 4.98, 3.75, 1.8, [[("Not measured yet", {"bold": True, "size": 13, "color": AMBER})],
                                    [("Only first letters are compared, so precision is unknown.", {"size": 11})],
                                    [("Next  ① hand-check 200 R6 pairs before production use  "
                                      "② full romanisation (PyThaiNLP + Thai soundex), tuned on ITEC records that hold "
                                      "a Thai and an English name under the same national ID", {"size": 10.5})]], spacing=3)


def slide_title_dob(s):
    """ข้อ 2 + 3 · คำนำหน้าเก็บไว้ · วันเกิดไม่ clean"""
    # ซ้าย · คำนำหน้า
    box(s, 0.60, 1.55, 5.75, 5.25, fill=CARD)
    text(s, 0.85, 1.70, 5.3, 0.32, "Title — taken out of the name, but kept", size=15, color=NAVY, bold=True)
    text(s, 0.85, 2.05, 5.3, 0.55, "Matching uses the name without the title.  The title is stored in its own columns "
                                   "so it can be checked against gender and tell marital status.", size=10.5, color=MUTED)
    table(s, 0.85, 2.70, 5.3, [["Title", "Gender", "Marital status"],
                               ["นาย · Mr", "M", "– (cannot tell)"],
                               ["นาง · Mrs", "F", "married (or was)"],
                               ["นางสาว · Miss", "F", "single"],
                               ["ด.ช. · ด.ญ.", "M · F", "child"],
                               ["คุณ · Ms · ดร.", "–", "–"]], [1.9, 1.0, 2.4], size=10.5, row_h=0.3, left_cols=(0, 1, 2))
    mb_both, mb_bad = conflict(MB)
    ts = MB["title_std"]
    top = " · ".join(f"{k} {short(v)}" for k, v in list(ts.items())[:4])
    text(s, 0.85, 4.70, 5.3, 2.0,
         [[("customer_master  ", {"bold": True}), (f"{fmt(CM['counts']['title_in_name'])} titles typed into the name → moved to title "
                                                   "(no gender column filled, so no check)", {})],
          [("members  ", {"bold": True}), (f"{top}", {})],
          [("Title vs gender column  ", {"bold": True}),
           (f"{fmt(mb_bad)} conflicts of {fmt(mb_both)} members where both are known ({100 * mb_bad / max(mb_both, 1):.1f}%) → review list",
            {})]], size=10.5, spacing=5)
    # ขวา · วันเกิด
    box(s, 6.60, 1.55, 6.15, 5.25, fill=CARD)
    text(s, 6.85, 1.70, 5.7, 0.32, "Date of birth — kept as entered, not cleaned", size=15, color=NAVY, bold=True)
    text(s, 6.85, 2.05, 5.7, 0.55, "1 Jan is stored as typed.  It is only left out as a matching key (R7), "
                                   "because many people with an unknown birthday get 1 Jan.  If birthdays were random, "
                                   "1 Jan would be ≈ 0.27%.", size=10.5, color=MUTED)
    rows = [["Age (2026)", "cm · valid DOB", "cm · 1 Jan", "%", "members · 1 Jan", "%"]]
    for (b, a, j, p), (_, a2, j2, p2) in zip(jan1_rows(CM), jan1_rows(MB)):
        rows.append([b, fmt(a), fmt(j), f"{p:.1f}", fmt(j2), f"{p2:.1f}"])
    rows.append(["All", fmt(CM["counts"]["birth_valid"]), fmt(CM["counts"]["birth_jan1"]),
                 f"{100 * CM['counts']['birth_jan1'] / max(CM['counts']['birth_valid'], 1):.1f}",
                 fmt(MB["counts"]["birth_jan1"]), f"{100 * MB['counts']['birth_jan1'] / max(MB['counts']['birth_valid'], 1):.1f}"])
    table(s, 6.85, 2.75, 5.7, rows, [0.9, 1.15, 0.95, 0.6, 1.4, 0.7], size=10, row_h=0.3,
          highlight=lambda i, j: AMBER_BG if (j in (3, 5) and 0 < i < len(rows) - 1 and float(rows[i][j]) >= 1.0) else None)
    yr = CM["jan1_by_birth_year_top"]
    y1, n1 = next(iter(yr.items()))
    old = [r for r in jan1_rows(CM) if r[0] == "70+"][0][3], [r for r in jan1_rows(MB) if r[0] == "70+"][0][3]
    text(s, 6.85, 5.0, 5.7, 1.8,
         [[("Age 70+  ", {"bold": True, "color": AMBER}),
           (f"{min(old):.1f}–{max(old):.1f}% have 1 Jan (≈ 1 in 8) vs 0.27% expected → the elderly-ID case the team described", {})],
          [("Spike  ", {"bold": True, "color": AMBER}),
           (f"1 Jan {y1} alone = {fmt(n1)} of {fmt(CM['counts']['birth_jan1'])} 1-Jan dates in customer_master → "
            "looks like a system default, not an elderly-ID case", {})],
          [("Ask the CRM team  ", {"bold": True, "color": GREEN}),
           ("do we want the real birthday?  If yes: birthday promotion + check the national ID card when the "
            "customer redeems at a branch.", {})]], size=10.5, spacing=6)


def build_crm():
    prs = Presentation(SRC_CRM)
    S = prs.slides
    must(S[3], "= #1 · same Name + Mobile (title removed)", "= #1 · same Name + Mobile (title set aside)")
    must(S[3], "= #1 · Thai ↔ English, same Mobile", "= #1 · Thai ↔ English, same Mobile (rule R6 → next slide)")
    must(S[4], "Remove title (คุณ · นาย · Mr.)", "Title → own column, kept (คุณ · นาย · Mr.)")
    must(S[4], "Date of birth", "Date of birth (kept as entered)")
    must(S[5], "Title Removed", "Title Moved")
    must(S[5], "Title removed", "Title moved to own column (kept)")
    must(S[5], "Title removal", "Title moved out")
    must(S[6], "Jan-1 default", "1 Jan (kept)")
    must(S[6], "excluded from matching", "not used as a match key")
    v = CM["counts"]["birth_valid"] / CM["counts"]["rows"] * 100
    must(S[6], "19.7%", f"{v:.1f}%")
    must(S[6], "63,362", fmt(CM["counts"]["birth_jan1"]))
    must(S[6], "2,205", fmt(CM["counts"]["birth_invalid"]))
    must(S[6], "members 43.3%", f"members {MB['counts']['birth_valid'] / MB['counts']['rows'] * 100:.1f}%")
    dob_valid = [sh for sh in S[6].shapes if sh.has_text_frame and sh.text_frame.text == "Valid · customer_master"][-1]
    dob_valid.text_frame.paragraphs[0].runs[0].text = "Valid incl. 1 Jan · customer_master · 20 Nov"
    footer = "CRM Customer Data Cleansing  |  SSOT Phase 1"
    a = new_slide(prs, 4, S[3], "How Is Row #3 Matched?  Thai ↔ English (R6)",
                  "Rule-based, not AI — the same mobile, matching first sounds, and only one name per language", footer)
    slide_r6(a)
    b = new_slide(prs, 8, S[6], "Title & Date of Birth — Kept, Not Cleaned",
                  "Team review 20 Nov: keep the title for gender / marital status · keep the birthday as typed and count 1 Jan",
                  footer)
    slide_title_dob(b)
    renumber(prs)
    prs.save(OUT_CRM)
    print("saved", OUT_CRM)


# ══ เด็ครวม v10 ═══════════════════════════════════════════════════════════════════════
def build_all():
    prs = Presentation(SRC_ALL)
    S = prs.slides
    must(S[2], "Remove title (คุณ · Mr.)", "Title → own column (kept)")
    must(S[2], "Birth date · ID checksum", "Birth date as entered · ID checksum")
    must(S[3], "not 1 Jan", "1 Jan kept, not a key")
    must(S[7], "3.29M records — คุณ / นาย / Mr. removed before matching",
         "3.29M records — คุณ / นาย / Mr. moved to a title column (kept for gender / marital status)")
    footer = "Customer Data Cleansing  |  SSOT Phase 1"
    b = new_slide(prs, 8, S[7], "CRM · Title & Date of Birth",
                  "Team review 20 Nov: keep the title for gender / marital status · keep the birthday as typed and count 1 Jan",
                  footer)
    slide_title_dob(b)
    renumber(prs)
    prs.save(OUT_ALL)
    print("saved", OUT_ALL)


if __name__ == "__main__":
    print("counts:", COUNTS, C["run_at"])
    build_crm()
    build_all()
