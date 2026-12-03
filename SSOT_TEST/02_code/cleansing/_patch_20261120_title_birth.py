# -*- coding: utf-8 -*-
"""
แก้ notebook cleansing ตาม comment ทีม 2026-11-20 (สไลด์ CRM)
  ข้อ 2  คำนำหน้า: ตัดออกจากชื่อได้ แต่ต้องเก็บไว้ → title_std · title_gender · title_marital + reconcile กับคอลัมน์เพศ
  ข้อ 3  วันเกิด: ไม่แก้ค่า (กรอกอะไรมายึดตามนั้น) · 1 ม.ค. ไม่ใช้เป็นคีย์ R7 · นับ 1 ม.ค. รายช่วงอายุส่งทีม CRM
รันครั้งเดียว (ถ้ารันซ้ำ จะหยุดเพราะหาข้อความเดิมไม่เจอ) · สำรองไฟล์เดิมเป็น .bak_20261120
"""
import json
import shutil
import sys

DIR = r"D:\SSOT_TEST\02_code\cleansing"


def load(n):
    p = rf"{DIR}\{n}.ipynb"
    shutil.copy(p, p + ".bak_20261120")
    return p, json.load(open(p, encoding="utf-8"))


def src(nb, i):
    return "".join(nb["cells"][i]["source"])


def put(nb, i, s):
    nb["cells"][i]["source"] = s.splitlines(keepends=True)


def rep(nb, i, old, new):
    s = src(nb, i)
    if old not in s:
        sys.exit(f"ไม่พบข้อความใน cell {i}: {old[:70]!r}")
    put(nb, i, s.replace(old, new, 1))


def cell(kind, text):
    c = {"cell_type": kind, "metadata": {}, "source": text.splitlines(keepends=True)}
    if kind == "code":
        c.update(execution_count=None, outputs=[])
    return c


def save(p, nb):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("แก้แล้ว", p)


COUNT_BLOCK = """
{ind}# คำนำหน้า → เพศ/สมรส · 1 ม.ค. รายช่วงอายุ (comment ทีม 2026-11-20)
{ind}for k_, v_ in {nm}['title_std'][{nm}['title_std'] != ''].value_counts().items(): cnt[f'tstd_{{k_}}'] += int(v_)
{ind}for k_, v_ in {nm}['title_marital'][{nm}['title_std'] != ''].replace('', '-').value_counts().items(): cnt[f'tmar_{{k_}}'] += int(v_)
{ind}for (a_, b_), v_ in pd.Series(1, index=pd.MultiIndex.from_arrays([{nm}['title_gender'].replace('', '-').to_numpy(), gender_std({gsrc}).replace('', '-').to_numpy()])).groupby(level=[0, 1]).size().items(): cnt[f'tgx_{{a_}}|{{b_}}'] += int(v_)
{ind}for k_, v_ in {bd}['age_band'][{bd}['date'] > 0].value_counts().items(): cnt[f'band_{{k_}}'] += int(v_)
{ind}for k_, v_ in {bd}['age_band'][{bd}['jan1'].to_numpy()].value_counts().items(): cnt[f'jan1band_{{k_}}'] += int(v_)"""

SHOW_MD = """### คำนำหน้า → เพศ / สถานะสมรส · วันเกิด 1 ม.ค. รายช่วงอายุ (comment ทีม 2026-11-20)
- **คำนำหน้าไม่ทิ้ง**: ตัดออกจากช่องชื่อเพื่อใช้จับคู่ แต่เก็บไว้ใน `title` → `title_std` · `title_gender` (M/F) · `title_marital`
  (นาง/Mrs = เคยสมรส · นางสาว/Miss = โสด · ด.ช./ด.ญ. = เด็ก · นาย/Mr/Ms/คุณ = บอกไม่ได้) → reconcile กับคอลัมน์เพศของระบบ
  ตาราง "เพศจากคำนำหน้า | เพศในระบบ": `M|F` หรือ `F|M` = ขัดกัน → ส่งตรวจ · `-|...` = คำนำหน้าบอกเพศไม่ได้
- **วันเกิดไม่แก้ค่า**: กรอกอะไรมาเก็บตามนั้น (แปลงแค่ พ.ศ. → ค.ศ.) · 1 ม.ค. ไม่ใช้เป็นคีย์ R7 เพราะอาจเป็นค่า default
  ถ้าเป็นวันเกิดสุ่มจริง 1 ม.ค. ควรมีราว 0.27% (1/365) — ช่วงอายุไหนสูงกว่านี้มาก = ค่า default → ทีมธุรกิจพิจารณา
  (เช่น โปรวันเกิด + ยืนยันบัตรประชาชนตอนใช้สิทธิ์ที่สาขา)"""

SHOW_CODE_MULTI = """def by_prefix(p):
    return pd.DataFrame({k: {c[len(p):]: v for c, v in RESULTS[k]['cnt'].items() if c.startswith(p)} for k in RESULTS}).fillna(0).astype(int)
display(by_prefix('tstd_').sort_values(list(RESULTS)[0], ascending=False).rename_axis('title_std'))
display(by_prefix('tmar_').rename_axis('title_marital'))
display(by_prefix('tgx_').rename_axis('เพศจากคำนำหน้า | เพศในระบบ'))
B = by_prefix('band_'); J1 = by_prefix('jan1band_').reindex(B.index, fill_value=0)
J = pd.concat({'วันเกิดใช้ได้': B, '1 ม.ค.': J1, '% 1 ม.ค.': J1 / B.where(B > 0) * 100}, axis=1)
J.reindex(['<20', '20-39', '40-59', '60-69', '70+']).style.format('{:,.1f}')"""

SHOW_CODE_ONE = """def by_prefix(p):
    return pd.Series({c[len(p):]: v for c, v in cnt.items() if c.startswith(p)}, dtype='int64')
display(by_prefix('tstd_').sort_values(ascending=False).rename_axis('title_std').to_frame('แถว'))
display(by_prefix('tmar_').rename_axis('title_marital').to_frame('แถว'))
display(by_prefix('tgx_').rename_axis('เพศจากคำนำหน้า | เพศในระบบ').to_frame('แถว'))
B = by_prefix('band_'); J1 = by_prefix('jan1band_').reindex(B.index, fill_value=0)
pd.DataFrame({'วันเกิดใช้ได้': B, '1 ม.ค.': J1, '% 1 ม.ค.': J1 / B.where(B > 0) * 100}).reindex(['<20', '20-39', '40-59', '60-69', '70+']).style.format('{:,.1f}')"""

R7_OLD_NOTE = "1 ม.ค. ไม่ใช้เป็นคีย์ เพราะอาจเป็นค่า default · ค่าวันเกิดยังเก็บตามที่กรอก"

# ══ CRM ═══════════════════════════════════════════════════════════════════════════════
p, nb = load("crm_cleansing")
rep(nb, 0, "| L1 Standardize | ตัดคำนำหน้า ·", "| L1 Standardize | แยกคำนำหน้าไปเก็บใน `title` (ไม่ทิ้ง · ได้เพศ/สถานะสมรส) ·")
rep(nb, 0, "· แก้ปี พ.ศ. |", "· แก้ปี พ.ศ. (วันเกิดไม่แก้ค่าอื่น) |")
rep(nb, 1, "import db   # credential อ่านจาก env CRM_USER / CRM_PWD · ต้องเปิด VPN\n",
    "import db   # credential อ่านจาก env CRM_USER / CRM_PWD · ต้องเปิด VPN\n"
    "from ssot.cleanse import title_info, gender_std, clean_birth   # คำนำหน้า → เพศ/สมรส · วันเกิดไม่แก้ค่า (comment 2026-11-20)\n")
rep(nb, 4, "**คำนำหน้า** — ตัดออกจากต้น `first_name` เก็บแยกเป็น `title`",
    "**คำนำหน้า** — แยกออกจากต้น `first_name` แต่**เก็บไว้**ใน `title` → `title_std` · `title_gender` (M/F) · "
    "`title_marital` (นาง/Mrs = เคยสมรส · นางสาว/Miss = โสด · ด.ช./ด.ญ. = เด็ก) ใช้ reconcile กับคอลัมน์เพศ (comment ทีม 2026-11-20)\n\n"
    "**วันเกิด** — ไม่แก้ค่า (แปลงแค่ พ.ศ. → ค.ศ.) · 1 ม.ค. เก็บตามที่กรอก แต่ไม่ใช้เป็นคีย์ R7 · นับ 1 ม.ค. รายช่วงอายุส่งทีม CRM")
rep(nb, 7, "    full = (f + ' ' + l).str.strip()\n    return dict(first=f, last=l, title=title, title_in=title_in, split=split,",
    "    full = (f + ' ' + l).str.strip()\n"
    "    title_std, title_gender, title_marital = title_info(title)   # เก็บคำนำหน้าไว้ ไม่ทิ้ง\n"
    "    return dict(first=f, last=l, title=title, title_in=title_in, title_std=title_std, title_gender=title_gender,\n"
    "                title_marital=title_marital, split=split,")
s8 = src(nb, 8)
a, b = s8.index("def clean_birth(s):"), s8.index("def init_class(")
put(nb, 8, s8[:a] + "# clean_birth ใช้ของ ssot.cleanse (import ใน cell แรก) — วันเกิดไม่แก้ค่า · date = ตามที่กรอก · "
               "val = คีย์ R7 (ไม่นับ 1 ม.ค.) · jan1 · age_band\n\n" + s8[b:])
rep(nb, 10, "SELECT id, first_name, last_name, email, phone, birth_date, is_staff ",
    "SELECT id, first_name, last_name, email, phone, birth_date, gender, is_staff ")
rep(nb, 10, "type, title, first_name, last_name, email, phone, birth_date \"",
    "type, title, first_name, last_name, email, phone, birth_date, gender \"")
rep(nb, 10, "m.first_name, m.last_name, m.birth_date \"", "m.first_name, m.last_name, m.birth_date, m.gender \"")
rep(nb, 10, "cnt['birth_present'] += int((bd['val'] > 0).sum())", "cnt['birth_present'] += int((bd['date'] > 0).sum())")
rep(nb, 10, "cnt['birth_invalid'] += int(bd['invalid'].sum()); cnt['birth_jan1'] += int(bd['jan1'].sum())\n",
    "cnt['birth_invalid'] += int(bd['invalid'].sum()); cnt['birth_jan1'] += int(bd['jan1'].sum())"
    + COUNT_BLOCK.format(ind="        ", nm="nm", bd="bd", gsrc="df['gender'] if 'gender' in df else pd.Series('', index=df.index)")
    + "\n")
rep(nb, 10, "add_ex(ex, 'ตัดคำนำหน้า',", "add_ex(ex, 'แยกคำนำหน้า → title',")
rep(nb, 13, "| R7 | ชื่อ + วันเกิด (ไม่นับ 1 ม.ค. ที่น่าจะเป็นค่า default) | กลาง-สูง |", f"| R7 | ชื่อ + วันเกิด ({R7_OLD_NOTE}) | กลาง-สูง |")
rep(nb, 13, "*ชื่อ* = ชื่อ+นามสกุลหลังตัดคำนำหน้า", "*ชื่อ* = ชื่อ+นามสกุลไม่รวมคำนำหน้า (คำนำหน้าอยู่ใน `title`)")
rep(nb, 18, "('title', 'L1 มีคำนำหน้าในช่องชื่อ → ตัดออก')", "('title', 'L1 มีคำนำหน้าในช่องชื่อ → ย้ายไป title (เก็บไว้)')")
rep(nb, 18, "('birth_present', 'L2 วันเกิดใช้ได้')", "('birth_present', 'L2 วันเกิดใช้ได้ (เก็บตามที่กรอก)')")
rep(nb, 18, "'L2 วันเกิด 1 ม.ค. (ไม่ใช้จับคู่)'", "'L2 วันเกิด 1 ม.ค. (เก็บค่า · ไม่ใช้เป็นคีย์ R7)'")
nb["cells"][19:19] = [cell("markdown", SHOW_MD), cell("code", SHOW_CODE_MULTI)]
last = len(nb["cells"]) - 1
rep(nb, last, "## หมายเหตุ / ข้อจำกัด\n", "## หมายเหตุ / ข้อจำกัด\n"
    "- **คำนำหน้าไม่ทิ้ง** (comment ทีม 2026-11-20): เก็บ `title` + เพศ/สถานะสมรสจากคำนำหน้า ไว้ reconcile กับคอลัมน์เพศ\n"
    "- **วันเกิดไม่แก้ค่า** (comment ทีม 2026-11-20): 1 ม.ค. เก็บตามที่กรอก · ไม่ใช้เป็นคีย์ R7 · "
    "จำนวน 1 ม.ค. รายช่วงอายุส่งทีม CRM ตัดสินว่าจะทำโปรวันเกิด + ยืนยันบัตรประชาชนที่สาขาหรือไม่\n")
save(p, nb)

# ══ ITEC-Rep ══════════════════════════════════════════════════════════════════════════
p, nb = load("itec_rep_customer_cleansing")
rep(nb, 0, "| Name Standardization | ตัดคำนำหน้า ·", "| Name Standardization | แยกคำนำหน้าไปเก็บใน `title` (ไม่ทิ้ง · ได้เพศ/สถานะสมรส) ·")
rep(nb, 0, "· อีเมล · วันเกิด ·", "· อีเมล · วันเกิด (ไม่แก้ค่า · 1 ม.ค. ไม่ใช้เป็นคีย์) ·")
rep(nb, 6, "cnt['birth_present'] += int((bd['val'] > 0).sum())", "cnt['birth_present'] += int((bd['date'] > 0).sum())")
rep(nb, 6, "cnt['birth_invalid'] += int(bd['invalid'].sum()); cnt['birth_jan1'] += int(bd['jan1'].sum())\n",
    "cnt['birth_invalid'] += int(bd['invalid'].sum()); cnt['birth_jan1'] += int(bd['jan1'].sum())"
    + COUNT_BLOCK.format(ind="        ", nm="nm", bd="bd", gsrc="df.Gender") + "\n")
rep(nb, 6, "add_ex(ex, 'ตัดคำนำหน้า',", "add_ex(ex, 'แยกคำนำหน้า → title',")
rep(nb, 8, "| R7 | ชื่อ + วันเกิด (ไม่นับ 1 ม.ค.) | กลาง-สูง |", f"| R7 | ชื่อ + วันเกิด ({R7_OLD_NOTE}) | กลาง-สูง |")
rep(nb, 11, "('title', 'Name · มีคำนำหน้าในช่องชื่อ → ตัดออก')", "('title', 'Name · มีคำนำหน้าในช่องชื่อ → ย้ายไป title (เก็บไว้)')")
rep(nb, 11, "('birth_present', 'Contact · วันเกิดใช้ได้')", "('birth_present', 'Contact · วันเกิดใช้ได้ (เก็บตามที่กรอก)')")
rep(nb, 11, "'Contact · วันเกิด 1 ม.ค. (ไม่ใช้จับคู่)'", "'Contact · วันเกิด 1 ม.ค. (เก็บค่า · ไม่ใช้เป็นคีย์ R7)'")
nb["cells"][14:14] = [cell("markdown", SHOW_MD + "\n- ITEC `Gender` เป็นรหัส — `gender_std` แปลง 1/2 → M/F ตามแบบ K2 (**ต้องยืนยันรหัสกับทีม ITEC**)"),
                      cell("code", SHOW_CODE_ONE)]
save(p, nb)

# ══ K2 · ITOS (โครงเดียวกัน) ══════════════════════════════════════════════════════════
for name in ("k2_customer_cleansing", "itos_customer_cleansing"):
    p, nb = load(name)
    rep(nb, 0, "| Name Standardization | ตัดคำนำหน้า ·", "| Name Standardization | คำนำหน้าเก็บใน `title` (ไม่ทิ้ง · ได้เพศ/สถานะสมรส) ·")
    rep(nb, 0, "· อีเมล · วันเกิด ·", "· อีเมล · วันเกิด (ไม่แก้ค่า · 1 ม.ค. ไม่ใช้เป็นคีย์) ·")
    if name.startswith("k2"):
        rep(nb, 4, "SELECT PERSON_ID, PREFIX, FIRST_NAME, LAST_NAME, FIRST_NAME_ENG, LAST_NAME_ENG, TAX_ID, BIRTHDAY, PHONE, PHONE_SECOND, EMAIL, CREATE_DATE\nFROM dbo.PERSON WITH (NOLOCK)",
            "SELECT p.PERSON_ID, ISNULL(x.Prefix_name, p.PREFIX) AS PREFIX, p.SEX, p.FIRST_NAME, p.LAST_NAME, p.FIRST_NAME_ENG, p.LAST_NAME_ENG,\n"
            "       p.TAX_ID, p.BIRTHDAY, p.PHONE, p.PHONE_SECOND, p.EMAIL, p.CREATE_DATE\n"
            "FROM dbo.PERSON p WITH (NOLOCK) LEFT JOIN dbo.MT_PREFIX x ON x.Prefix_ID = p.PREFIX   -- PREFIX เป็นรหัส 1 นาย · 2 นาง · 3 นางสาว · 4 อื่น ๆ")
        rep(nb, 4, "'email': raw.EMAIL, 'link': None})", "'email': raw.EMAIL, 'link': None, 'gender': raw.SEX})   # SEX 1 ชาย · 2 หญิง (MT_GENDER)")
    else:
        rep(nb, 4, "SELECT CUSTOMER_ID, CUSTOMER_CODE, CUSTOMER_TYPE_ID, FIRST_NAME, LAST_NAME, IDENTITY_NO, BIRTHDATE, EMAIL_ADDRESS",
            "SELECT CUSTOMER_ID, CUSTOMER_CODE, CUSTOMER_TYPE_ID, TITLE_ID, GENDER_ID, MARITAL_STATUS_ID, FIRST_NAME, LAST_NAME, IDENTITY_NO, BIRTHDATE, EMAIL_ADDRESS")
        rep(nb, 4, "S = pd.DataFrame({'src_id': code_, 'title': None,",
            "TITLE_MAP = {'1': 'นาย', '2': 'นาง', '3': 'นางสาว'}   # รหัสเดียวกับ K2 MT_PREFIX (ITOS ส่ง TITLE_ID เป็น PREFIX ให้ K2) — ต้องยืนยันกับทีม ITOS\n"
            "S = pd.DataFrame({'src_id': code_, 'title': raw.TITLE_ID.astype(str).str.strip().map(TITLE_MAP),")
        rep(nb, 4, "'email': raw.EMAIL_ADDRESS, 'link': None})",
            "'email': raw.EMAIL_ADDRESS, 'link': None, 'gender': raw.GENDER_ID})   # GENDER_ID 1/2 (สมมติ 1 ชาย · 2 หญิง แบบ K2)")
    rep(nb, 6, "birth_present=int((bd['val'] > 0).sum())", "birth_present=int((bd['date'] > 0).sum())")
    rep(nb, 6, "for k, v in nt['junk'][nt['junk'] != ''].value_counts().items(): cnt[f'junk_th_{k}'] += int(v)",
        "for k, v in nt['junk'][nt['junk'] != ''].value_counts().items(): cnt[f'junk_th_{k}'] += int(v)"
        + COUNT_BLOCK.format(ind="", nm="nt", bd="bd", gsrc="S.gender"))
    rep(nb, 7, "('ตัดคำนำหน้า', nt['title_in'])", "('แยกคำนำหน้า → title', nt['title_in'])")
    nb["cells"][8:8] = [cell("markdown", SHOW_MD), cell("code", SHOW_CODE_ONE)]
    save(p, nb)
print("เสร็จ")
