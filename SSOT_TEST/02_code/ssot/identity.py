# -*- coding: utf-8 -*-
"""
เครื่องจับคู่คนซ้ำ (IDENTITY) — ใช้ทั้ง SILVER (ซ้ำภายในตารางเดียว) และ GOLD (ซ้ำข้ามตาราง/ข้าม BU)  · ไม่ต่อฐาน

  arrays      dict ของ numpy array 1 แถว = 1 record ต้นทาง (ดู KEY_COLS)
  match()     ตัดเบอร์/อีเมลกลาง → สร้างเส้นเชื่อมตามกฎ → connected components ครั้งเดียว → กลุ่ม + กฎที่ทำให้รวม
  stable_ids() ให้เลขกลุ่ม "คงที่ข้ามรอบ": คนเดิมได้เลขเดิม · กลุ่มรวมกัน → เก็บเลขเล็กสุด + จดว่าเลขเก่าไปไหน (merge)
               · กลุ่มแตก → ส่วนที่ใหญ่สุดเก็บเลขเดิม ที่เหลือได้เลขใหม่ (split)

กฎ (ชื่อ = ชื่อ+นามสกุล ไม่มีคำนำหน้า · ไม่มีช่องว่าง/จุด/ขีด · ตัวเล็ก)  ·  layer ตามมติ 4 ชั้น (L1 เลขบัตร → L2 ชื่อ → L3 เบอร์ → L4 อีเมล)
  R0  ลิงก์ของระบบต้นทาง (link_id) + หลักฐานตัวตน (ชื่อ · เลขบัตร · TH↔EN) · เบอร์/อีเมลอย่างเดียวไม่นับ · ตารางไม่มีช่องชื่อเชื่อลิงก์   L0
  R1  เลขบัตร 13 หลัก ผ่าน checksum               L1
  R2  ชื่อไทย + เบอร์       R4 ชื่ออังกฤษ + เบอร์    L3
  R3  ชื่อไทย + อีเมล       R5 ชื่ออังกฤษ + อีเมล    L4
  R6  ข้ามภาษา TH↔EN (เบอร์/อีเมลเดียวกัน + อักษรต้นชื่อ/นามสกุลเสียงตรงกัน + บนคีย์นั้นมีชื่อไทย 1 · อังกฤษ 1)   L3
  R7  ชื่อ + วันเกิด (ไม่นับ 1 ม.ค.)               L2
คำอธิบายรหัสกฎ (รวม BASE · NONE) อยู่ในตาราง gold.match_rule (RULE_REF ข้างล่าง · เขียนทุกรอบโดย run_gold / build_mkt_map)
ไม่ใช้เป็นคีย์: เบอร์/อีเมลที่มี ≥ 5 ชื่อ · อีเมลบริษัท (@comseven) ที่มี ≥ 2 ชื่อ · ชื่ออย่างเดียว (ไม่รวม → review)
"""
import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from ssot.cleanse import distinct_per_key, edges_by_key, mix, cross_lang_edges

RULES = {   # code: (ลำดับความแรง, layer, คำอธิบาย)
    "R0": (0, "L0", "ชี้ record เดียวกัน"),
    "R1": (1, "L1", "เลขบัตร"),
    "R2": (2, "L3", "ชื่อไทย+เบอร์"),
    "R4": (3, "L3", "ชื่ออังกฤษ+เบอร์"),
    "R3": (4, "L4", "ชื่อไทย+อีเมล"),
    "R5": (5, "L4", "ชื่ออังกฤษ+อีเมล"),
    "R6": (6, "L3", "ข้ามภาษา TH↔EN"),
    "R7": (7, "L2", "ชื่อ+วันเกิด"),
}
CODE_BY_RANK = {v[0]: k for k, v in RULES.items()}

# ตารางอธิบายรหัสกฎ → gold.match_rule (ผู้ใช้ขอ 27 พ.ย. 2026) · ใช้แปลรหัสใน customer_xref.silver_rule / match_rule และ mkt_crm_map.match_by
# (code, ลำดับแสดง, layer, ชื่อกฎ, หลักฐานที่ใช้)  · แก้คำอธิบายที่นี่ที่เดียว → run_gold / build_mkt_map เขียนลงตารางทุกรอบ
RULE_REF = [
    ("R0", 0, "L0", "ผูกบัญชีเดียวกัน + ชื่อ/เลขบัตรตรง",
     "ระบบต้นทางผูก record ไว้ด้วยกัน (เช่น CRM members → customer_master) และต้องมีหลักฐานอีก 1 อย่าง: ชื่อตรง · เลขบัตรตรง · "
     "ชื่อไทย↔อังกฤษเสียงต้นตรง · เบอร์/อีเมลตรงอย่างเดียวไม่นับ · ตารางที่ไม่มีช่องชื่อ (member_auth) เชื่อลิงก์"),
    ("R1", 1, "L1", "เลขบัตรประชาชน", "เลขบัตร 13 หลักตรงกัน และผ่าน checksum"),
    ("R2", 2, "L3", "ชื่อไทย + เบอร์", "ชื่อ-นามสกุลไทยตรงกัน (ไม่มีคำนำหน้า) และเบอร์มือถือตรงกัน"),
    ("R4", 3, "L3", "ชื่ออังกฤษ + เบอร์", "ชื่อ-นามสกุลอังกฤษตรงกัน และเบอร์มือถือตรงกัน"),
    ("R3", 4, "L4", "ชื่อไทย + อีเมล", "ชื่อ-นามสกุลไทยตรงกัน และอีเมลตรงกัน"),
    ("R5", 5, "L4", "ชื่ออังกฤษ + อีเมล", "ชื่อ-นามสกุลอังกฤษตรงกัน และอีเมลตรงกัน"),
    ("R6", 6, "L3", "ชื่อไทย↔อังกฤษ + เบอร์/อีเมล",
     "เบอร์หรืออีเมลเดียวกัน + อักษรต้นชื่อและนามสกุลเสียงตรงกัน + บนเบอร์/อีเมลนั้นมีชื่อไทย 1 ชื่อ อังกฤษ 1 ชื่อเท่านั้น"),
    ("R7", 7, "L2", "ชื่อ + วันเกิด", "ชื่อ-นามสกุลตรงกัน และวันเกิดตรงกัน (ไม่นับวันเกิด 1 ม.ค. ทุกปี รวมค่า default 1980-01-01)"),
    ("BASE", 8, "", "แถวตั้งต้นของกลุ่ม", "อยู่ในกลุ่มคนซ้ำ แต่ record นี้เป็นตัวตั้งต้น (record อื่นถูกรวมเข้ามาหา)"),
    ("NONE", 9, "", "ไม่ซ้ำ", "ไม่พบ record อื่นของคนเดียวกัน"),
]
RULE_REF_DDL = """
IF OBJECT_ID('gold.match_rule') IS NULL
CREATE TABLE gold.match_rule (
    code        varchar(4)     NOT NULL PRIMARY KEY,   -- R0–R7 · BASE · NONE
    sort_order  tinyint        NOT NULL,               -- ลำดับความแรงของกฎ (น้อย = เชื่อมากกว่า)
    layer       varchar(2)     NULL,                   -- L0 ลิงก์ · L1 เลขบัตร · L2 ชื่อ+วันเกิด · L3 เบอร์ · L4 อีเมล
    rule_name   nvarchar(60)   NOT NULL,               -- ชื่อกฎสั้น ๆ เช่น ชื่อไทย + เบอร์
    evidence    nvarchar(400)  NOT NULL,               -- หลักฐานที่ใช้ตัดสินว่าเป็นคนเดียวกัน
    updated_at  datetime2(0)   NOT NULL
)"""


def write_rule_ref(cur):
    """สร้าง (ถ้ายังไม่มี) + เขียน gold.match_rule ใหม่จาก RULE_REF · ไม่ commit (ผู้เรียก commit เอง)"""
    cur.execute(RULE_REF_DDL)
    cur.execute("DELETE FROM gold.match_rule")
    cur.executemany("INSERT INTO gold.match_rule (code, sort_order, layer, rule_name, evidence, updated_at) "
                    "VALUES (?, ?, NULLIF(?, ''), ?, ?, SYSDATETIME())", RULE_REF)
NONE = 255                                   # ไม่ได้รวมกับใคร (กลุ่มเดี่ยว)

# คอลัมน์ใน arrays: t (รหัสตาราง) · src_id · record_type (0 = บุคคล) · lang · init · name · phone · email · email_company
#                   birth (yyyymmdd ไม่นับ 1 ม.ค.) · idno · link (ชี้ src_id ของอีกตาราง) · old_id (เลขเดิมจากรอบก่อน · 0 = ไม่มี)
KEY_COLS = ["t", "src_id", "record_type", "lang", "init", "name", "phone", "email", "email_company", "birth", "idno", "link"]


def _clear_shared(a, th=5):
    """เบอร์/อีเมลที่ ≥ th ชื่อ → ไม่ใช้เป็นคีย์ · อีเมลบริษัท ≥ 2 ชื่อ → ไม่ใช้ · คืนสถิติ"""
    person = a["record_type"] == 0
    dp = distinct_per_key(a["phone"], a["name"], person)
    de = distinct_per_key(a["email"], a["name"], person)
    comp = a["email_company"].astype(bool) & person
    phone_m = np.where(dp >= th, 0, a["phone"])
    email_m = np.where((de >= th) | (comp & (de >= 2)), 0, a["email"])
    stats = dict(shared_phone_rows=int((dp >= th).sum()), shared_email_rows=int((de >= th).sum()),
                 company_email_multi=int((comp & (de >= 2)).sum()))
    return phone_m, email_m, stats


def _link_edges(a):
    """R0: link_id ชี้ src_id ของ record อื่น (ข้ามตาราง) หรือ link_id เดียวกัน (ภายในตาราง)

    ลิงก์มาจากระบบต้นทาง (เช่น CRM ผูก members → customer_master เอง) → **ไม่เชื่อลิงก์อย่างเดียว** (แก้ 26 พ.ย. 2026)
    หลักฐานที่นับ = ตัวตน ไม่ใช่ช่องทางติดต่อ: ชื่อตรง · เลขบัตรตรง · ชื่อไทย↔อังกฤษเสียงต้นตรง
      เบอร์ / อีเมลตรงอย่างเดียว ไม่นับ (มติสไลด์ CRM: เบอร์/อีเมลต้องคู่กับชื่อ)
    ยกเว้น record จากตารางที่ไม่มีช่องชื่อ (noname = 1 · เช่น CRM member_auth = ข้อมูลยืนยันตัวตนของบัญชีเดียวกัน) → เชื่อลิงก์
      ชื่อขยะ / ชื่อว่างในตารางที่มีช่องชื่อ ไม่ได้ข้อยกเว้นนี้
    เหตุ: CRM ผูก members ชื่อต่างกันหลายคน (ถึง 128 ชื่อ) เข้า customer_master ตัวเดียว เพราะใช้อีเมล/เบอร์เดียวกัน"""
    n = len(a["src_id"])
    lk = a["link"]
    has_l = lk != 0
    has = np.flatnonzero(has_l)
    if len(has) == 0:
        return np.empty((0, 2), "i8")
    N, I = a["name"], a["idno"]
    NN = a.get("noname", np.zeros(n, "u1")).astype(bool)                 # ตารางไม่มีช่องชื่อ
    key = lk.astype("u8") * np.uint64(16) + a["t"].astype("u8")
    e_same = np.r_[edges_by_key(mix(key, N), has_l & (N != 0)),          # link เดียวกัน + ชื่อเดียวกัน
                   edges_by_key(mix(key, I), has_l & (I != 0)),          # link เดียวกัน + เลขบัตรเดียวกัน
                   edges_by_key(key, has_l & NN)]                        # ตารางไม่มีช่องชื่อ (ข้อมูลเสริมของบัญชีเดียวกัน)
    parent = a.get("link_t")                     # ตารางปลายทางของ link (gold) · None = ไม่ต่อข้ามตาราง
    if parent is None:
        return e_same
    node = a["t"].astype("i8") * 10**12 + a["src_id"].astype("i8")
    order = np.argsort(node)
    tgt = parent[has].astype("i8") * 10**12 + lk[has].astype("i8")
    pos = np.minimum(np.searchsorted(node[order], tgt), n - 1)
    found = node[order][pos] == tgt
    i, j = has[found], order[pos[found]]                                # i = record ที่มีลิงก์ · j = record ปลายทาง
    L, T = a["lang"], a["init"]
    ok = (NN[i]                                                          # ตารางไม่มีช่องชื่อ → เชื่อลิงก์
          | ((N[i] == N[j]) & (N[i] != 0))
          | ((I[i] == I[j]) & (I[i] != 0))
          | (np.isin(L[i], [1, 2]) & np.isin(L[j], [1, 2]) & (L[i] != L[j]) & (T[i] == T[j]) & (T[i] % 32 > 0) & (T[i] // 32 > 0)))
    return np.r_[e_same, np.c_[i[ok], j[ok]]]


def match(a, rules=("R0", "R1", "R2", "R3", "R4", "R5", "R6", "R7"), scope=None):
    """คืน (label ต่อแถว 0..K-1, rule_rank ต่อแถว (NONE = กลุ่มเดี่ยว), สถิติ)

    scope = array ต่อแถว (เช่น รหัสตาราง a["t"]) → รวมคนได้เฉพาะแถวที่ scope เท่ากัน (SILVER = ซ้ำภายในตาราง)
            แต่นับเบอร์/อีเมลกลาง (≥ 5 ชื่อ) และเงื่อนไข R6 จากข้อมูลทั้งชุดที่ส่งมา (ทั้ง BU)
            → silver ไม่หลวมกว่า gold · คนที่ silver รวมไว้ gold จะไม่แยก (แก้ 26 พ.ย. 2026 · เดิมแยกกัน 1,834 กลุ่ม)"""
    n = len(a["src_id"])
    person = a["record_type"] == 0
    P, E, st = _clear_shared(a)
    N, L, B = a["name"], a["lang"], a["birth"]
    th, en, anyn = person & (L == 1), person & (L == 2), person & (N != 0)
    a2 = dict(lang=L, init=a["init"], name=N)
    build = {
        "R0": lambda: _link_edges(a),
        "R1": lambda: edges_by_key(a["idno"], person & (a["idno"] != 0)),
        "R2": lambda: edges_by_key(mix(N, P), th & (P != 0)),
        "R3": lambda: edges_by_key(mix(N, E), th & (E != 0)),
        "R4": lambda: edges_by_key(mix(N, P), en & (P != 0)),
        "R5": lambda: edges_by_key(mix(N, E), en & (E != 0)),
        "R6": lambda: np.r_[cross_lang_edges(a2, P, person), cross_lang_edges(a2, E, person)],
        "R7": lambda: edges_by_key(mix(N, B), anyn & (B != 0) & (L != 3)),
    }
    rule_rank = np.full(n, NONE, "u1")
    edges = []
    for code in sorted(rules, key=lambda c: RULES[c][0]):
        e = build[code]()
        if len(e):
            e = e[e[:, 0] != e[:, 1]]
            if scope is not None:
                e = e[scope[e[:, 0]] == scope[e[:, 1]]]
            r = RULES[code][0]
            for col in (0, 1):                                  # กฎที่แรงที่สุดที่แตะแถวนั้น
                np.minimum.at(rule_rank, e[:, col], r)
            edges.append(e)
        st[f"edges_{code}"] = int(len(e))
    EE = np.concatenate(edges) if edges else np.empty((0, 2), "i8")
    g = coo_matrix((np.ones(len(EE), "i1"), (EE[:, 0], EE[:, 1])), shape=(n, n))
    k, lab = connected_components(g, directed=False)
    st.update(records=n, persons=int(person.sum()), groups=int(k))
    for code in rules:
        st[f"rows_{code}"] = int((rule_rank == RULES[code][0]).sum())
    return lab, rule_rank, st


def stable_ids(lab, old_id, next_id):
    """เลขกลุ่มคงที่ข้ามรอบ
    lab    กลุ่มรอบนี้ (0..K-1) · old_id เลขเดิมของแต่ละแถว (0 = แถวใหม่) · next_id เลขถัดไปที่ยังไม่เคยใช้
    คืน (new_id ต่อแถว, ตาราง merge/split: old_id → new_id · reason, next_id ใหม่)"""
    k = int(lab.max()) + 1 if len(lab) else 0
    has = old_id != 0
    cand = (pd.DataFrame({"c": lab[has], "o": old_id[has]}).groupby(["o", "c"]).size().rename("n").reset_index()
            .sort_values(["o", "n", "c"], ascending=[True, False, True]))
    win = cand.drop_duplicates("o")                                  # เลขเดิมแต่ละเลข → กลุ่มที่มีแถวของมันมากสุด
    keep = win.groupby("c").o.min()                                  # กลุ่มที่ได้หลายเลขเดิม → เก็บเลขเล็กสุด
    ids = np.zeros(k, "i8")
    ids[keep.index.to_numpy()] = keep.to_numpy()
    fresh = np.flatnonzero(ids == 0)
    ids[fresh] = np.arange(next_id, next_id + len(fresh))
    new = ids[lab]
    merged = win[win.o.to_numpy() != ids[win.c.to_numpy()]].assign(reason="merge")
    split = cand.merge(win[["o", "c"]], on=["o", "c"], how="left", indicator=True)
    split = split[split._merge == "left_only"].assign(reason="split")
    log = pd.concat([merged, split])
    log = pd.DataFrame({"old_id": log.o.to_numpy(), "new_id": ids[log.c.to_numpy()], "rows": log.n.to_numpy(),
                        "reason": log.reason.to_numpy()})
    return new, log, next_id + len(fresh)


def rule_codes(rule_rank):
    """rank → รหัสกฎ ('R2' …) · None = กลุ่มเดี่ยว"""
    m = np.array([CODE_BY_RANK.get(i) for i in range(256)], dtype=object)
    return m[rule_rank]


def layer_codes(rule_rank):
    m = np.array([RULES[CODE_BY_RANK[i]][1] if i in CODE_BY_RANK else None for i in range(256)], dtype=object)
    return m[rule_rank]
