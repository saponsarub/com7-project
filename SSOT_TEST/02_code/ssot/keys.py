# -*- coding: utf-8 -*-
"""
คีย์สำหรับจับคู่ (identity) — ชุดเดียวกันทุก BU · แต่ละ BU เรียกผ่าน silver\\<bu>\\<bu>_keys.py
  keys_sql()          อ่านจาก view silver.v_<bu>_record บน 250 · hash ชื่อ/อีเมลฝั่งเซิร์ฟเวอร์ (ส่งแค่ตัวเลข ไม่ส่งชื่อ/อีเมลลงเครื่อง)
  keys_from_frame()   จาก DataFrame ผล transform (simulate / notebook · ไม่เขียนอะไร)

รหัสตาราง (t) ไม่ซ้ำกันข้าม BU: CRM 1–3 · GI Core 11–12 · (ต่อไป K2 21– · ITOS 31– · ITEC 41– · D365 51–)
→ gold รวมคีย์ทุก BU ใน array เดียวแล้วจับคู่ได้ทันที · กฎ R0 ต่อลิงก์ด้วย (t ปลายทาง, src_id)
ย้ายมาจาก silver\\crm\\crm_keys.py เมื่อ 26 พ.ย. 2026
"""
import numpy as np
import pandas as pd

DTYPES = dict(t="u1", src_id="i8", record_type="u1", lang="u1", init="u2", name="u8", phone="i8", email="u8",
              email_company="u1", birth="i4", idno="i8", link="i8", link_t="u1", noname="u1", old_id="i8", old_rule="u1")

def noname_tables(sources):
    """ตารางที่ไม่มีช่องชื่อเลย (เช่น CRM member_auth) · R0 เชื่อลิงก์ของตารางพวกนี้โดยไม่ต้องมีชื่อยืนยัน"""
    return [t for t, v in sources.items() if "first_name" not in v["cols"] and not v.get("full_name")]


_RULE = "CASE {c} " + " ".join(f"WHEN 'R{i}' THEN {r}" for i, r in
                               zip([0, 1, 2, 4, 3, 5, 6, 7], range(8))) + " ELSE 255 END"


def keys_sql(level, sources, view, src_bu, table=None):
    """level = silver (เลขเดิม = silver_id) | gold (เลขเดิม = master_id) · table = เฉพาะตารางเดียว
    เลขเดิมทั้งสองระดับอยู่ใน gold.customer_xref (ตารางอ้างอิงเดียว · key = src_bu + src_table + src_id)"""
    code = " ".join(f"WHEN '{t}' THEN {v['code']}" for t, v in sources.items())
    link_t = " ".join(f"WHEN '{t}' THEN {sources[v['link_to']]['code']}" for t, v in sources.items() if v.get("link_to"))
    old = f"LEFT JOIN gold.customer_xref x ON x.src_bu = '{src_bu}' AND x.src_table = r.src_table AND x.src_id = r.src_id"
    if level == "silver":
        old_cols = "ISNULL(x.silver_id, 0) AS old_id, " + _RULE.format(c="x.silver_rule") + " AS old_rule"
    else:
        old_cols = "ISNULL(x.master_id, 0) AS old_id, " + _RULE.format(c="x.match_rule") + " AS old_rule"
    nn = " ".join(f"WHEN '{t}' THEN 1" for t in noname_tables(sources)) or "WHEN '' THEN 0"
    where = f"WHERE r.src_table = '{table}'" if table else ""
    return f"""
SELECT CASE r.src_table {code} END AS t, r.src_id, r.record_type,
       ISNULL(r.name_lang, 0) AS lang, ISNULL(r.name_init, 0) AS init,
       CASE WHEN r.name_key IS NULL THEN 0 ELSE CAST(SUBSTRING(HASHBYTES('SHA2_256', r.name_key), 1, 8) AS bigint) END AS name,
       ISNULL(TRY_CAST(r.phone AS bigint), 0) AS phone,
       CASE WHEN r.email IS NULL THEN 0 ELSE CAST(SUBSTRING(HASHBYTES('SHA2_256', r.email), 1, 8) AS bigint) END AS email,
       CAST(r.email_company AS int) AS email_company,
       CASE WHEN r.birth_date IS NOT NULL AND ISNULL(r.birth_jan1, 0) = 0
            THEN CONVERT(int, CONVERT(char(8), r.birth_date, 112)) ELSE 0 END AS birth,
       ISNULL(TRY_CAST(r.idno AS bigint), 0) AS idno, ISNULL(r.link_id, 0) AS link,
       CASE r.src_table {link_t or "WHEN '' THEN 0"} ELSE 0 END AS link_t,
       CASE r.src_table {nn} ELSE 0 END AS noname,
       {old_cols}
FROM {view} r WITH (NOLOCK) {old} {where}"""


def _h(s):
    s = pd.Series(s, dtype=object)
    return np.where(s.isna(), 0, pd.util.hash_array(s.fillna("").to_numpy(object))).astype("u8")


def keys_from_frame(df, sources):
    """df = ผลจาก transform (หลายตารางรวมกันได้) → dict ของ array (old_id = 0 ทั้งหมด)"""
    n = len(df)
    num = lambda c: pd.to_numeric(df[c], errors="coerce").fillna(0)
    birth = pd.to_datetime(df.birth_date, errors="coerce")
    b = np.where(birth.notna() & (num("birth_jan1") == 0), birth.dt.strftime("%Y%m%d").fillna("0").astype(int), 0)
    return dict(
        t=df.src_table.map({k: v["code"] for k, v in sources.items()}).to_numpy("u1"),
        src_id=num("src_id").to_numpy("i8"), record_type=num("record_type").to_numpy("u1"),
        lang=num("name_lang").to_numpy("u1"), init=num("name_init").to_numpy("u2"),
        name=_h(df.name_key), phone=pd.to_numeric(df.phone, errors="coerce").fillna(0).to_numpy("i8"),
        email=_h(df.email), email_company=num("email_company").to_numpy("u1"), birth=b.astype("i4"),
        idno=pd.to_numeric(df.idno, errors="coerce").fillna(0).to_numpy("i8"), link=num("link_id").to_numpy("i8"),
        link_t=df.src_table.map({k: (sources[v["link_to"]]["code"] if v.get("link_to") else 0) for k, v in sources.items()}).to_numpy("u1"),
        noname=df.src_table.isin(noname_tables(sources)).to_numpy("u1"),
        old_id=np.zeros(n, "i8"), old_rule=np.full(n, 255, "u1"))


def subset(a, mask):
    return {k: v[mask] for k, v in a.items()}


def concat(parts):
    """รวม dict ของ array หลาย BU เป็นชุดเดียว (gold)"""
    parts = [p for p in parts if p and len(p["src_id"])]
    return {k: np.concatenate([p[k] for p in parts]) for k in parts[0]} if parts else {}
