# -*- coding: utf-8 -*-
"""
สร้าง SQL "เลือกค่าที่ดีที่สุดของกลุ่ม" (survivorship) — รันบนเครื่อง 250 ทั้งหมด (set-based · ไม่ดึงข้อมูลลงเครื่องเรา)

ใช้กับ   gold.customer_master (กลุ่ม = master_id) · รหัสต้นทางหลัก crm_id / cuscode เติมด้วย gold_ids_sql() (ท้ายไฟล์)

กติกาเลือกค่า (ค่าในตารางต้นทางไม่ถูกแก้ · แค่เลือกตัวแทน)
  ชื่อ/คำนำหน้า  แถวที่มีชื่อ → เป็นบุคคล → ตารางที่น่าเชื่อกว่า (prio) → ชื่อไทยก่อนอังกฤษ → record ใหม่สุด
  เพศ            ค่าที่พบบ่อยสุดจากคอลัมน์เพศ · ไม่มี → เพศจากคำนำหน้า
  เบอร์          พบบ่อยสุด → ตารางที่น่าเชื่อกว่า → record ใหม่สุด
  อีเมล          อีเมลส่วนตัวก่อนอีเมลบริษัท → พบบ่อยสุด → ตารางที่น่าเชื่อกว่า
  วันเกิด        ไม่ใช่ 1 ม.ค. ก่อน → พบบ่อยสุด → ตารางที่น่าเชื่อกว่า (ค่าตามที่กรอก ไม่ clean)
  เลขบัตร        ค่าที่มี (ผ่าน checksum แล้วตั้งแต่ชั้น clean)
base_sql ต้องคืนคอลัมน์: <keys> · src_table · src_id · prio · record_type · title_std · title_gender · title_marital · first_name ·
  last_name · name_lang · gender_std · gender_conflict · phone · email · email_company · birth_date · birth_jan1 · age_band · idno
"""


# คอลัมน์ "ค่าที่ดีที่สุดของกลุ่ม" ของ gold.customer_master (ใช้ใน DDL)
ATTR_DDL = """    title_std        nvarchar(50)   NULL,
    title_gender     char(1)        NULL,
    title_marital    varchar(10)    NULL,
    first_name       nvarchar(400)  NULL,
    last_name        nvarchar(400)  NULL,
    name_lang        tinyint        NULL,
    gender           char(1)        NULL,       -- คอลัมน์เพศของระบบ ถ้าไม่มี ใช้เพศจากคำนำหน้า
    gender_conflict  bit            NULL,       -- ในกลุ่มมีแถวที่เพศขัดกับคำนำหน้า
    phone            varchar(20)    NULL,       -- เบอร์ที่พบบ่อยสุดในกลุ่ม
    email            nvarchar(400)  NULL,       -- อีเมลที่พบบ่อยสุด (อีเมลส่วนตัวก่อนอีเมลบริษัท)
    birth_date       date           NULL,       -- วันเกิดที่พบบ่อยสุด (ไม่ใช่ 1 ม.ค. ก่อน) · ตามที่กรอก
    birth_jan1       bit            NULL,
    age_band         varchar(6)     NULL,
    idno             varchar(13)    NULL,       -- เลขบัตร"""


def survivor_sql(target, keys, base_sql, run_id, extra_agg="", extra_cols=""):
    K = ", ".join(keys)
    P = f"PARTITION BY {', '.join('b.' + k for k in keys)}"
    on = lambda a: " AND ".join(f"{a}.{k} = g.{k}" for k in keys)
    return f"""
WITH b AS ({base_sql}),
g AS (SELECT {K}, MIN(record_type) AS record_type, COUNT(*) AS n_records{extra_agg},
             MAX(CAST(gender_conflict AS int)) AS gender_conflict, MAX(idno) AS idno
      FROM b GROUP BY {K}),
nm AS (SELECT {', '.join('b.' + k for k in keys)}, b.title_std, b.title_gender, b.title_marital, b.first_name, b.last_name, b.name_lang,
              ROW_NUMBER() OVER ({P} ORDER BY CASE WHEN b.first_name IS NULL THEN 1 ELSE 0 END, b.record_type, b.prio,
                                 CASE b.name_lang WHEN 1 THEN 0 WHEN 2 THEN 1 ELSE 2 END, b.src_id DESC) AS rn
       FROM b),
gd AS (SELECT {', '.join('b.' + k for k in keys)}, b.gender_std, ROW_NUMBER() OVER ({P} ORDER BY COUNT(*) DESC, MIN(b.prio)) AS rn
       FROM b WHERE b.gender_std IS NOT NULL GROUP BY {', '.join('b.' + k for k in keys)}, b.gender_std),
ph AS (SELECT {', '.join('b.' + k for k in keys)}, b.phone,
              ROW_NUMBER() OVER ({P} ORDER BY COUNT(*) DESC, MIN(b.prio), MAX(b.src_id) DESC) AS rn
       FROM b WHERE b.phone IS NOT NULL GROUP BY {', '.join('b.' + k for k in keys)}, b.phone),
em AS (SELECT {', '.join('b.' + k for k in keys)}, b.email,
              ROW_NUMBER() OVER ({P} ORDER BY MAX(CAST(b.email_company AS int)), COUNT(*) DESC, MIN(b.prio), MAX(b.src_id) DESC) AS rn
       FROM b WHERE b.email IS NOT NULL GROUP BY {', '.join('b.' + k for k in keys)}, b.email),
bd AS (SELECT {', '.join('b.' + k for k in keys)}, b.birth_date, MAX(CAST(b.birth_jan1 AS int)) AS birth_jan1, MAX(b.age_band) AS age_band,
              ROW_NUMBER() OVER ({P} ORDER BY MAX(CAST(b.birth_jan1 AS int)), COUNT(*) DESC, MIN(b.prio)) AS rn
       FROM b WHERE b.birth_date IS NOT NULL GROUP BY {', '.join('b.' + k for k in keys)}, b.birth_date)
INSERT INTO {target} ({K}, record_type, n_records{extra_cols}, title_std, title_gender, title_marital, first_name, last_name,
                      name_lang, gender, gender_conflict, phone, email, birth_date, birth_jan1, age_band, idno, run_id)
SELECT {', '.join('g.' + k for k in keys)}, g.record_type, g.n_records{''.join(', g.' + c.strip() for c in extra_cols.split(',') if c.strip())},
       nm.title_std, nm.title_gender, nm.title_marital, nm.first_name, nm.last_name, nm.name_lang,
       COALESCE(gd.gender_std, nm.title_gender), g.gender_conflict, ph.phone, em.email, bd.birth_date, bd.birth_jan1, bd.age_band,
       g.idno, {int(run_id)}
FROM g
LEFT JOIN nm ON {on('nm')} AND nm.rn = 1
LEFT JOIN gd ON {on('gd')} AND gd.rn = 1
LEFT JOIN ph ON {on('ph')} AND ph.rn = 1
LEFT JOIN em ON {on('em')} AND em.rn = 1
LEFT JOIN bd ON {on('bd')} AND bd.rn = 1
OPTION (MAXDOP 4)"""


REC_COLS = ("r.src_table, r.src_id, r.record_type, r.title_std, r.title_gender, r.title_marital, r.first_name, r.last_name, "
            "r.name_lang, r.gender_std, r.gender_conflict, r.phone, r.email, r.email_company, r.birth_date, r.birth_jan1, "
            "r.age_band, r.idno")


def gold_master_sql(run_id, parts):
    """gold.customer_master ตารางเดียวของทุก BU (1 แถว = 1 master_id)
    parts = [(src_bu, view silver.v_<bu>_record, {ตาราง: prio}), ...] · prio = ลำดับความน่าเชื่อถือข้าม BU (เลขน้อยเชื่อก่อน)"""
    sel = []
    for bu, view, prio in parts:
        pc = "CASE r.src_table " + " ".join(f"WHEN '{t}' THEN {p}" for t, p in prio.items()) + " ELSE 99 END"
        sel.append(f"SELECT g.master_id, g.src_bu, {REC_COLS}, {pc} AS prio FROM gold.customer_xref g "
                   f"JOIN {view} r ON g.src_bu = '{bu}' AND r.src_table = g.src_table AND r.src_id = g.src_id "
                   "WHERE g.master_id IS NOT NULL")
    base = "\n    UNION ALL\n    ".join(sel)
    agg = (", SUM(CASE WHEN src_bu = 'crm' AND src_table = 'customer_master' THEN 1 ELSE 0 END) AS n_customer_master"
           ", SUM(CASE WHEN src_bu = 'crm' AND src_table = 'members' THEN 1 ELSE 0 END) AS n_members"
           ", SUM(CASE WHEN src_bu = 'crm' AND src_table = 'member_auth' THEN 1 ELSE 0 END) AS n_member_auth"
           ", CONCAT_WS(',', MAX(CASE WHEN src_bu = 'crm' THEN 'crm' END), MAX(CASE WHEN src_bu = 'gicore' THEN 'gicore' END),"
           " MAX(CASE WHEN src_bu = 'k2' THEN 'k2' END), MAX(CASE WHEN src_bu = 'itos' THEN 'itos' END),"
           " MAX(CASE WHEN src_bu = 'itec' THEN 'itec' END), MAX(CASE WHEN src_bu = 'd365' THEN 'd365' END)) AS bu_list")
    return survivor_sql("gold.customer_master", ["master_id"], base, run_id, extra_agg=agg,
                        extra_cols=", n_customer_master, n_members, n_member_auth, bu_list")


# ── รหัสต้นทางหลักของคน (ผู้ใช้ขอ 27 พ.ย. 2026: ตาราง master ต้องมี crm id กับ cuscode) ─────────────────────────
# crm_id  = รหัสสมาชิก CRM (members.member_id) · cuscode = รหัสลูกค้า ITEC (members.itec_cuscode) · คนหนึ่งมีได้หลายตัว → เก็บตัวหลัก + จำนวน
# ตัวหลัก = เลือกแบบเดียวกับ gold.mkt_crm_map ทุกขั้น → mkt_crm_map.is_main = 1 ตรงกับ customer_master.cuscode เสมอ
#   1 cuscode ผูกหลาย crmid → crmid ที่อัปเดตล่าสุด (เท่ากัน → crmid น้อย) · cuscode นั้นนับให้คนของ crmid นั้น
#   คนหนึ่งมีหลาย cuscode → cuscode ที่อัปเดตล่าสุด (เท่ากัน → cuscode น้อย) · crm_id = crmid ของ cuscode นั้น
#   คนที่ไม่มี cuscode เลย → crm_id = สมาชิกที่อัปเดตล่าสุด · cuscode ว่าง
ID_COLS_DDL = """    crm_id           varchar(20)    NULL,       -- รหัสสมาชิก CRM หลัก (members.member_id) · ว่าง = ไม่ใช่สมาชิก
    cuscode          varchar(50)    NULL,       -- รหัสลูกค้า ITEC หลัก (members.itec_cuscode) · ตรงกับแถว is_main ของ gold.mkt_crm_map
    n_crm_id         int            NOT NULL CONSTRAINT df_customer_master_n_crm DEFAULT 0,   -- คนนี้มีกี่ crm_id
    n_cuscode        int            NOT NULL CONSTRAINT df_customer_master_n_cus DEFAULT 0    -- คนนี้มีกี่ cuscode (= mkt_crm_map.cuscode_count)"""

# ตารางที่สร้างไว้ก่อน 27 พ.ย. 2026 → เติมคอลัมน์ (รันซ้ำได้) · index อยู่ใน EXEC เพราะ batch เดียวกับ ALTER ยังไม่เห็นคอลัมน์ใหม่
ID_COLS_ALTER = """
IF COL_LENGTH('gold.customer_master', 'crm_id') IS NULL
    ALTER TABLE gold.customer_master ADD crm_id varchar(20) NULL, cuscode varchar(50) NULL,
        n_crm_id int NOT NULL CONSTRAINT df_customer_master_n_crm DEFAULT 0,
        n_cuscode int NOT NULL CONSTRAINT df_customer_master_n_cus DEFAULT 0;
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'ix_customer_master_crm_id' AND object_id = OBJECT_ID('gold.customer_master'))
    EXEC('CREATE INDEX ix_customer_master_crm_id ON gold.customer_master (crm_id) WHERE crm_id IS NOT NULL');
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'ix_customer_master_cuscode' AND object_id = OBJECT_ID('gold.customer_master'))
    EXEC('CREATE INDEX ix_customer_master_cuscode ON gold.customer_master (cuscode) WHERE cuscode IS NOT NULL');"""


def gold_ids_sql():
    """เติม crm_id · cuscode · n_crm_id · n_cuscode ใน gold.customer_master (รันหลัง INSERT ของ gold_master_sql)"""
    return """
WITH m AS (
    SELECT x.master_id, LTRIM(RTRIM(mb.member_id)) AS crm_id, NULLIF(LTRIM(RTRIM(mb.itec_cuscode)), '') AS cuscode, mb.updated_at
    FROM raw_crm.members mb
    JOIN gold.customer_xref x ON x.src_bu = 'crm' AND x.src_table = 'members' AND x.src_id = mb.id
    WHERE x.master_id IS NOT NULL AND NULLIF(LTRIM(RTRIM(mb.member_id)), '') IS NOT NULL
), c AS (                                       -- 1 cuscode → crmid ที่อัปเดตล่าสุด
    SELECT master_id, cuscode, crm_id, updated_at,
           ROW_NUMBER() OVER (PARTITION BY cuscode ORDER BY updated_at DESC, crm_id) AS rn_cus
    FROM m WHERE cuscode IS NOT NULL
), cm AS (                                      -- คน → cuscode ที่อัปเดตล่าสุด
    SELECT master_id, cuscode, crm_id, COUNT(*) OVER (PARTITION BY master_id) AS n_cus,
           ROW_NUMBER() OVER (PARTITION BY master_id ORDER BY updated_at DESC, cuscode) AS rn
    FROM c WHERE rn_cus = 1
), lm AS (                                      -- คน → สมาชิกที่อัปเดตล่าสุด (ใช้เมื่อไม่มี cuscode) + จำนวน crm_id
    SELECT master_id, crm_id, COUNT(*) OVER (PARTITION BY master_id) AS n_crm,
           ROW_NUMBER() OVER (PARTITION BY master_id ORDER BY updated_at DESC, crm_id) AS rn
    FROM m
)
UPDATE g SET crm_id = COALESCE(cm.crm_id, lm.crm_id), cuscode = cm.cuscode, n_crm_id = lm.n_crm, n_cuscode = ISNULL(cm.n_cus, 0)
FROM gold.customer_master g
JOIN lm ON lm.master_id = g.master_id AND lm.rn = 1
LEFT JOIN cm ON cm.master_id = g.master_id AND cm.rn = 1
OPTION (MAXDOP 4)"""
