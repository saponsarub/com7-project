# -*- coding: utf-8 -*-
"""
แปลงแถว raw ของทุก BU → record ชั้น SILVER (pandas ล้วน ไม่ต่อฐาน) — ชุดเดียวกันทุก BU (CRM · GI Core · …)
แต่ละ BU เตรียม DataFrame ให้มีคอลัมน์มาตรฐานก่อน (id · first_name · last_name · phone · email · birth_date · gender · _run_id
+ คอลัมน์ตาม cfg: title · link · idno · mtype) แล้วเรียก transform() · ใช้ใน run_clean.py · simulate.py · notebook ของทุก BU

กฎมาจาก ssot/cleanse.py · ทำเฉพาะสิ่งที่ตัดสินได้จาก "แถวเดียว"
สิ่งที่ต้องดูหลายแถวพร้อมกัน (เบอร์/อีเมลกลาง ≥ 5 ชื่อ · อีเมลพนักงานหลายชื่อ · จับคู่คนซ้ำ R0–R7)
→ silver\\<bu>\\run_silver.py (ซ้ำภายในตาราง) และ gold\\run_gold.py (ซ้ำข้ามตาราง/BU) · เครื่องจับคู่อยู่ใน ssot/identity.py

มติ review 2026-11-20
  คำนำหน้า  ตัดจากชื่อที่ใช้เทียบ แต่เก็บไว้: title_raw · title_std · title_gender · title_marital + เทียบกับคอลัมน์เพศ
  วันเกิด    ไม่ clean — เก็บตามที่กรอก (แปลงแค่ พ.ศ. → ค.ศ.) · ธง birth_jan1 · 1 ม.ค. ไม่ใช้เป็นคีย์จับคู่
ย้ายมาจาก silver\\crm\\crm_transform.py เมื่อ 26 พ.ย. 2026 (เพิ่ม GI Core) · crm_transform.py เหลือแค่ import จากที่นี่
"""
import numpy as np
import pandas as pd

from ssot.cleanse import clean_birth, clean_email, clean_names, clean_phone, gender_std, init_class, thai_id

RECORD_TYPE = {0: "person", 1: "no-identity", 2: "juristic", 3: "junk-name", 4: "internal"}

# คอลัมน์ของ silver.<bu>_<ตาราง> (ลำดับ = ลำดับในตาราง · src_table ใช้ในหน่วยความจำ/view ไม่เก็บในตาราง) · ชนิดอยู่ใน SILVER_BODY ข้างล่าง
COLUMNS = ["src_table", "src_id", "link_id", "record_type", "junk_reason",
           "title_raw", "title_std", "title_gender", "title_marital",
           "first_name", "last_name", "name_lang", "name_key", "name_init",
           "gender_src", "gender_std", "gender_conflict",
           "phone", "phone_status", "phone_mobile",
           "email", "email_status", "email_company",
           "birth_date", "birth_jan1", "birth_be_fixed", "birth_invalid", "age_band",
           "idno", "idno_status", "member_type", "is_staff", "src_run_id", "clean_run_id"]


def _txt(s, n):
    """ข้อความ: ตัดช่องว่างหัวท้าย · ว่าง → None · ยาวเกิน n ตัด (กันเขียนลงตารางไม่ได้)"""
    s = s.fillna("").astype(str).str.strip().str[:n]
    return s.where(s != "", None)


def transform(df, src_table, cfg, clean_run_id, ref_year=2026):
    """df = แถวจาก raw_<bu>.<src_table> (คอลัมน์ตาม cfg['cols']) → DataFrame ตาม COLUMNS"""
    n = len(df)
    idx = df.index
    blank = pd.Series("", index=idx)
    has_name = "first_name" in df
    title_col = df[cfg["title"]].fillna("").astype(str) if cfg.get("title") else None

    if has_name:
        nm = clean_names(df.first_name, df.last_name, title_col)
    else:                                                   # ตารางที่ไม่มีชื่อ (เช่น CRM member_auth)
        nm = clean_names(blank, blank)
    ph, em = clean_phone(df.phone), clean_email(df.email)
    bd = clean_birth(df.birth_date, ref_year) if "birth_date" in df else None
    g_src = df.gender if "gender" in df else pd.Series(None, index=idx, dtype=object)
    g_std = gender_std(g_src)

    # เลขบัตร (ตารางที่มี cfg["idno"])
    if cfg.get("idno"):
        idd, idv, idk = thai_id(df[cfg["idno"]])
        idno = pd.Series(np.where(idv & (idk == 1), idd, None), index=idx, dtype=object)
        idno_status = pd.Series(np.select([idd == "", ~idv, idk == 2], ["empty", "invalid", "juristic"], "ok"), index=idx)
        has_id = (idv & (idk == 1))
    else:
        idno = pd.Series(None, index=idx, dtype=object)
        idno_status = pd.Series(None, index=idx, dtype=object)
        has_id = np.zeros(n, bool)

    # ประเภทแถว (ตัดสินจากแถวเดียว)
    junk = (nm["junk"] != "").to_numpy() if has_name else np.zeros(n, bool)
    jur = nm["juristic"].to_numpy() if has_name else np.zeros(n, bool)
    if cfg.get("mtype"):
        jur = jur | df[cfg["mtype"]].fillna("").astype(str).str.lower().eq("corporate").to_numpy()
    intl = nm["internal"].to_numpy() if has_name else np.zeros(n, bool)
    contact = (ph["status"] == "ok").to_numpy() | (em["status"] == "ok").to_numpy() | has_id
    noid = (junk | (not has_name)) & ~contact
    rtype = np.select([noid, intl, jur, junk], [1, 4, 2, 3], 0).astype("u1")

    tg = nm["title_gender"]
    conflict = (tg != "") & (g_std != "") & (tg != g_std)

    out = pd.DataFrame({
        "src_table": src_table,
        "src_id": df.id.astype("int64").to_numpy(),
        "link_id": pd.to_numeric(df[cfg["link"]], errors="coerce").astype("Int64") if cfg.get("link") else pd.NA,
        "record_type": rtype,
        "junk_reason": _txt(nm["junk"], 30) if has_name else None,
        "title_raw": _txt(nm["title"], 100),
        "title_std": _txt(nm["title_std"], 50),
        "title_gender": _txt(tg, 1),
        "title_marital": _txt(nm["title_marital"], 10),
        "first_name": _txt(nm["first"], 400) if has_name else None,
        "last_name": _txt(nm["last"], 400) if has_name else None,
        "name_lang": nm["lang"] if has_name else None,
        "name_key": _txt(nm["key"].where(~pd.Series(junk, index=idx), ""), 800) if has_name else None,
        "name_init": init_class(nm["first"], nm["last"], nm["lang"]).astype(int) if has_name else 0,   # อักษรต้นชื่อ/นามสกุล (กฎ R6)
        "gender_src": _txt(g_src, 20),
        "gender_std": _txt(g_std, 1),
        "gender_conflict": conflict.astype(int),
        "phone": _txt(ph["norm"].where(ph["status"] == "ok", ""), 20),
        "phone_status": ph["status"],
        "phone_mobile": np.asarray(ph["mobile"]).astype(int),
        "email": _txt(em["norm"].where(em["status"] == "ok", ""), 400),
        "email_status": em["status"],
        "email_company": em["company"].astype(int),
        "birth_date": None, "birth_jan1": None, "birth_be_fixed": None, "birth_invalid": None, "age_band": None,
        "idno": idno, "idno_status": idno_status,
        "member_type": _txt(df[cfg["mtype"]], 40) if cfg.get("mtype") else None,
        "is_staff": pd.to_numeric(df.is_staff, errors="coerce").fillna(0).astype(int) if "is_staff" in df else None,
        "src_run_id": df._run_id.astype("int64").to_numpy(),
        "clean_run_id": clean_run_id,
    }, index=idx)
    if bd is not None:
        d = pd.Series(bd["date"], index=idx)
        out["birth_date"] = pd.to_datetime(d.where(d > 0).astype("Int64").astype(str), format="%Y%m%d", errors="coerce").dt.date
        out["birth_jan1"] = bd["jan1"].astype(int).to_numpy()
        out["birth_be_fixed"] = bd["be_fixed"].astype(int).to_numpy()
        out["birth_invalid"] = bd["invalid"].astype(int).to_numpy()
        out["age_band"] = _txt(bd["age_band"], 6)
    out = out[COLUMNS].astype(object)
    return out.where(pd.notna(out), None)


# โครงคอลัมน์ตาราง silver.<bu>_<ตาราง> (ทุก BU เหมือนกัน · ใช้ใน silver\<bu>\step1_create_tables.py)
SILVER_BODY = """    src_id           bigint         NOT NULL,   -- id ในตารางต้นทาง (เลขลูกค้าเดิม)
    link_id          bigint         NULL,       -- ลิงก์ไป record อื่น: CRM members → customer_master_id · member_auth → member_id · GI taxi → id_cus_2
    record_type      tinyint        NOT NULL,   -- 0 person · 1 no-identity · 2 juristic · 3 junk-name · 4 internal
    junk_reason      nvarchar(30)   NULL,
    title_raw        nvarchar(100)  NULL,
    title_std        nvarchar(50)   NULL,
    title_gender     char(1)        NULL,
    title_marital    varchar(10)    NULL,
    first_name       nvarchar(400)  NULL,
    last_name        nvarchar(400)  NULL,
    name_lang        tinyint        NULL,       -- 1 ไทย · 2 อังกฤษ · 3 ปน · 0 ไม่มีตัวอักษร
    name_key         nvarchar(800)  NULL,       -- ชื่อ+นามสกุล ตัวเล็ก ไม่มีช่องว่าง/จุด/ขีด (จับคู่) · ชื่อปลอม = NULL
    name_init        smallint       NULL,       -- กลุ่มเสียงอักษรต้นชื่อ×32 + นามสกุล (กฎ R6)
    gender_src       nvarchar(20)   NULL,
    gender_std       char(1)        NULL,
    gender_conflict  bit            NOT NULL,
    phone            varchar(20)    NULL,
    phone_status     varchar(10)    NOT NULL,
    phone_mobile     bit            NOT NULL,
    email            nvarchar(400)  NULL,
    email_status     varchar(10)    NOT NULL,
    email_company    bit            NOT NULL,
    birth_date       date           NULL,       -- ตามที่กรอก (แปลง พ.ศ. → ค.ศ. เท่านั้น) · ไม่ clean
    birth_jan1       bit            NULL,
    birth_be_fixed   bit            NULL,
    birth_invalid    bit            NULL,
    age_band         varchar(6)     NULL,
    idno             varchar(13)    NULL,
    idno_status      varchar(10)    NULL,
    member_type      nvarchar(40)   NULL,
    is_staff         bit            NULL,
    src_run_id       bigint         NOT NULL,
    clean_run_id     bigint         NOT NULL,"""
