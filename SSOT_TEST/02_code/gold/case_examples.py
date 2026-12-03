# -*- coding: utf-8 -*-
"""
เก็บ "เคสตัวอย่าง" ทุกแบบ + ตัวเลขทุกชั้น ของ CRM (raw → clean → silver → gold → mkt_crm_map → .84) สำหรับสไลด์ทีม CRM (27 พ.ย. 2026)

    python case_examples.py        → gold\\_out\\crm_cases_<วันที่>.json (ใช้ทำสไลด์) + crm_cases_<วันที่>.xlsx (ให้ทีม CRM ตรวจ)

ข้อมูลส่วนบุคคลซ่อนตั้งแต่ใน SQL บนเครื่อง 250 (ไม่ดึงค่าเต็มลงเครื่องเรา)
  ชื่อ 2 ตัวแรก + xxx · เบอร์ 3 ตัวแรก + xxx + 2 ตัวท้าย · อีเมล 3 ตัวแรก + xxx@โดเมน · วันเกิด วัน/xx/ปี · เลขบัตร ตัวแรก + xxx + 2 ตัวท้าย
  (รูปแบบซ่อนคงที่ → ค่าที่เท่ากันยังเห็นว่าเท่ากัน) · src_id / crm_id อยู่ในไฟล์ xlsx ให้ทีม CRM ตามแถวจริงได้ · ห้าม commit ไฟล์ใน _out
"""
import json
import os
import sys
import time

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.stdout.reconfigure(encoding="utf-8")

from ssot.identity import RULE_REF  # noqa: E402
from ssot.layer_common import target_connect  # noqa: E402

OUT = os.path.join(HERE, "_out")
DAY = time.strftime("%Y%m%d")

# คอลัมน์แสดงผลของ record (ซ่อนแล้ว) — ใช้ร่วมทุกเคส
REC = """
    x.master_id, x.src_table, x.src_id, ISNULL(x.silver_rule, '-') AS silver_rule, ISNULL(x.match_rule, '-') AS match_rule,
    s.record_type, s.name_lang,
    ISNULL(s.title_std + ' ', '') + CASE WHEN s.first_name IS NULL THEN '' ELSE LEFT(s.first_name, 2) + 'xxx' END
        + CASE WHEN s.last_name IS NULL THEN '' ELSE ' ' + LEFT(s.last_name, 2) + 'xxx' END AS name_masked,
    CASE WHEN s.phone IS NULL THEN NULL ELSE LEFT(s.phone, 3) + 'xxx' + RIGHT(s.phone, 2) END AS phone_masked,
    CASE WHEN s.email IS NULL THEN NULL ELSE LEFT(s.email, 3) + 'xxx@' + SUBSTRING(s.email, CHARINDEX('@', s.email) + 1, 60) END AS email_masked,
    CASE WHEN s.birth_date IS NULL THEN NULL ELSE FORMAT(s.birth_date, 'dd') + '/xx/' + FORMAT(s.birth_date, 'yyyy') END AS birth_masked,
    CASE WHEN s.idno IS NULL THEN NULL ELSE LEFT(s.idno, 1) + 'xxxxxxxxxx' + RIGHT(s.idno, 2) END AS idno_masked,
    s.link_id, mb.member_id AS crm_id, NULLIF(LTRIM(RTRIM(mb.itec_cuscode)), '') AS cuscode,
    COALESCE(mb.created_at, cm.created_at) AS created_at, mb.store_id, mb.client
FROM gold.customer_xref x
JOIN silver.v_crm_record s ON s.src_table = x.src_table AND s.src_id = x.src_id
LEFT JOIN raw_crm.members mb ON x.src_table = 'members' AND mb.id = x.src_id
LEFT JOIN raw_crm.customer_master cm ON x.src_table = 'customer_master' AND cm.id = x.src_id
"""


def q(cur, sql, *p):
    cur.execute(sql, *p)
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]


def records(cur, where, *p, top=40):
    return q(cur, f"SELECT TOP {top} {REC} WHERE {where} ORDER BY x.master_id, x.src_table, x.src_id", *p)


def main():
    t0 = time.time()
    tc = target_connect()
    cur = tc.cursor()
    out = {"as_of": time.strftime("%Y-%m-%d %H:%M"), "stages": {}, "cases": []}

    # ── ตัวเลขแต่ละชั้น ───────────────────────────────────────────────────────────────
    out["stages"]["raw"] = q(cur, """SELECT t.name AS tbl, SUM(p.rows) AS n FROM sys.tables t JOIN sys.partitions p ON p.object_id = t.object_id AND p.index_id IN (0, 1)
                                     WHERE SCHEMA_NAME(t.schema_id) = 'raw_crm' GROUP BY t.name ORDER BY t.name""")
    out["stages"]["load_state"] = q(cur, "SELECT * FROM meta.load_state WHERE bu = 'crm'")
    out["stages"]["clean"] = q(cur, """
        SELECT src_table, COUNT_BIG(*) AS records,
               SUM(CASE WHEN record_type = 0 THEN 1 ELSE 0 END) AS person,
               SUM(CASE WHEN record_type <> 0 THEN 1 ELSE 0 END) AS not_person,
               SUM(CASE WHEN title_std IS NOT NULL THEN 1 ELSE 0 END) AS has_title,
               SUM(CASE WHEN phone IS NOT NULL THEN 1 ELSE 0 END) AS phone_ok,
               SUM(CASE WHEN email IS NOT NULL THEN 1 ELSE 0 END) AS email_ok,
               SUM(CASE WHEN birth_date IS NOT NULL THEN 1 ELSE 0 END) AS birth,
               SUM(CASE WHEN birth_jan1 = 1 THEN 1 ELSE 0 END) AS birth_jan1,
               SUM(CASE WHEN birth_date = '1980-01-01' THEN 1 ELSE 0 END) AS birth_1980,
               SUM(CASE WHEN idno IS NOT NULL THEN 1 ELSE 0 END) AS idno_ok,
               SUM(CASE WHEN gender_conflict = 1 THEN 1 ELSE 0 END) AS gender_conflict
        FROM silver.v_crm_record GROUP BY src_table""")
    out["stages"]["record_type"] = q(cur, "SELECT src_table, record_type, ISNULL(junk_reason, '') AS junk_reason, COUNT_BIG(*) AS n FROM silver.v_crm_record "
                                          "GROUP BY src_table, record_type, junk_reason ORDER BY src_table, record_type, n DESC")
    out["stages"]["silver"] = q(cur, """SELECT src_table, COUNT_BIG(*) AS records, COUNT_BIG(DISTINCT silver_id) AS unique_in_table,
                                               SUM(CASE WHEN silver_rule IS NOT NULL THEN 1 ELSE 0 END) AS merged_rows
                                        FROM gold.customer_xref WHERE src_bu = 'crm' GROUP BY src_table""")
    out["stages"]["silver_rules"] = q(cur, "SELECT src_table, silver_rule AS rule_code, COUNT_BIG(*) AS n FROM gold.customer_xref "
                                           "WHERE silver_rule IS NOT NULL GROUP BY src_table, silver_rule")
    out["stages"]["gold"] = q(cur, """SELECT COUNT_BIG(*) AS masters, SUM(CAST(n_records AS bigint)) AS records,
                                             SUM(CASE WHEN record_type = 0 THEN 1 ELSE 0 END) AS persons,
                                             COUNT_BIG(crm_id) AS with_crm_id, COUNT_BIG(cuscode) AS with_cuscode,
                                             SUM(CASE WHEN n_records > 1 THEN 1 ELSE 0 END) AS merged_masters,
                                             MAX(n_records) AS max_records
                                      FROM gold.customer_master""")[0]
    out["stages"]["gold_rules"] = q(cur, "SELECT match_rule AS rule_code, COUNT_BIG(*) AS n FROM gold.customer_xref WHERE match_rule IS NOT NULL GROUP BY match_rule")
    out["stages"]["gold_overlap"] = q(cur, """
        SELECT CONCAT_WS(' + ', CASE WHEN n_customer_master > 0 THEN 'customer_master' END, CASE WHEN n_members > 0 THEN 'members' END,
                         CASE WHEN n_member_auth > 0 THEN 'member_auth' END) AS tables, COUNT_BIG(*) AS masters
        FROM gold.customer_master GROUP BY CONCAT_WS(' + ', CASE WHEN n_customer_master > 0 THEN 'customer_master' END,
                         CASE WHEN n_members > 0 THEN 'members' END, CASE WHEN n_member_auth > 0 THEN 'member_auth' END) ORDER BY masters DESC""")
    out["stages"]["gold_history"] = q(cur, "SELECT TOP 1 run_id, started_at, ended_at, checks FROM meta.load_history WHERE bu = 'gold' AND status = 'done' ORDER BY run_id DESC")[0]
    out["stages"]["age_band"] = q(cur, "SELECT ISNULL(age_band, '') AS age_band, COUNT_BIG(*) AS n FROM gold.customer_master GROUP BY age_band")
    out["stages"]["mkt_map"] = q(cur, """SELECT COUNT_BIG(*) AS cuscodes, COUNT_BIG(DISTINCT unique_customer_id) AS persons, SUM(CAST(is_main AS int)) AS main_rows,
                                                SUM(CASE WHEN cuscode_count > 1 THEN 1 ELSE 0 END) AS in_dup_group, SUM(CAST(cuscode_shared AS int)) AS cuscode_shared,
                                                MAX(cuscode_count) AS max_cuscodes, MAX(updated_at) AS updated_at FROM gold.mkt_crm_map""")[0]
    out["stages"]["mkt_match_by"] = q(cur, "SELECT m.match_by, r.rule_name, COUNT_BIG(*) AS n FROM gold.mkt_crm_map m LEFT JOIN gold.match_rule r ON r.code = m.match_by "
                                           "GROUP BY m.match_by, r.rule_name ORDER BY n DESC")
    out["stages"]["cuscode_dist"] = q(cur, "SELECT cuscode_count, COUNT_BIG(*) AS persons FROM gold.mkt_crm_map WHERE is_main = 1 GROUP BY cuscode_count ORDER BY cuscode_count")
    print(f"ตัวเลขทุกชั้น ✓ {time.time() - t0:.0f}s")

    # ── เคสตัวอย่างต่อกฎ: กลุ่มเล็ก (2–3 record) ที่รวมด้วยกฎนั้นกฎเดียว ───────────────────────
    cur.execute("""IF OBJECT_ID('tempdb..#g') IS NOT NULL DROP TABLE #g;
        SELECT master_id, COUNT(*) AS n, MIN(match_rule) AS mn, MAX(match_rule) AS mx, MIN(silver_rule) AS smn, MAX(silver_rule) AS smx,
               COUNT(DISTINCT src_table) AS ntab
        INTO #g FROM gold.customer_xref GROUP BY master_id HAVING COUNT(*) BETWEEN 2 AND 3""")
    for code, _rank, layer, name, evidence in RULE_REF:
        if code in ("BASE", "NONE"):
            continue
        # gold (ข้ามตาราง) ก่อน · ไม่มี → silver (ในตาราง)
        m = cur.execute("SELECT TOP 1 master_id FROM #g WHERE mn = ? AND mx = ? AND ntab > 1 ORDER BY CHECKSUM(master_id * 7919)", code, code).fetchall()
        level = "gold (ข้ามตาราง)"
        if not m:
            m = cur.execute("SELECT TOP 1 master_id FROM #g WHERE smn = ? AND smx = ? AND ntab = 1 ORDER BY CHECKSUM(master_id * 7919)", code, code).fetchall()
            level = "silver (ในตารางเดียวกัน)"
        if not m:                                   # กฎที่ใช้น้อย (เช่น R1) → กลุ่มขนาดไหนก็ได้ที่มีกฎนี้
            m = cur.execute("SELECT TOP 1 master_id FROM gold.customer_xref WHERE match_rule = ? OR silver_rule = ? ORDER BY master_id", code, code).fetchall()
            level = "gold / silver (กลุ่มใหญ่)"
        if not m:
            print(f"  {code}: ไม่พบตัวอย่าง")
            continue
        mid = m[0][0]
        out["cases"].append(dict(key=f"rule_{code}", group="rule", code=code, title=f"{code} · {name}", level=level, layer=layer,
                                 why=evidence, master_id=mid, records=records(cur, "x.master_id = ?", mid)))
        print(f"  {code}: master {mid} ({level})")

    # ── เคสพิเศษ ─────────────────────────────────────────────────────────────────────
    # S1 ระบบสร้างสมาชิกซ้ำวินาทีเดียวกัน (38422 · 13 crm_id)
    out["cases"].append(dict(
        key="sys_dup", group="special", code="R0", title="ระบบ CRM สร้างสมาชิกซ้ำในวินาทีเดียวกัน", master_id=38422,
        why="13 สมาชิก ชื่อ-เบอร์เดียวกัน · customer_master_id เดียวกัน · สร้างเวลาเดียวกันถึงวินาที สาขาเดียวกัน → รวมเป็น 1 คน (ถูกต้อง)",
        stats=q(cur, """SELECT COUNT(*) AS bursts, MAX(n) AS largest, SUM(n) AS rows_total FROM (SELECT COUNT(*) AS n FROM raw_crm.members
                        GROUP BY created_at, first_name, last_name, phone HAVING COUNT(*) >= 5) z""")[0],
        records=records(cur, "x.master_id = 38422 AND x.src_table = 'members'")))
    print("  sys_dup ✓")

    # S2 CRM ผูกคนชื่อต่างกันเข้า customer_master เดียวเพราะอีเมลเดียวกัน → แก้ R0 แล้วแยก (ใช้ customer_master ที่ผูกหลายชื่อที่สุด)
    if True:
        top = q(cur, """SELECT TOP 1 m.customer_master_id, COUNT(*) AS members_linked, COUNT(DISTINCT s.name_key) AS names
                        FROM raw_crm.members m JOIN silver.v_crm_record s ON s.src_table = 'members' AND s.src_id = m.id
                        WHERE m.customer_master_id IS NOT NULL GROUP BY m.customer_master_id ORDER BY COUNT(DISTINCT s.name_key) DESC""")[0]
        cmid = top["customer_master_id"]
        linked = q(cur, """SELECT COUNT(*) AS members_linked, COUNT(DISTINCT s.name_key) AS names, COUNT(DISTINCT x.master_id) AS masters_now
                           FROM raw_crm.members m JOIN gold.customer_xref x ON x.src_table = 'members' AND x.src_id = m.id
                           JOIN silver.v_crm_record s ON s.src_table = 'members' AND s.src_id = m.id WHERE m.customer_master_id = ?""", cmid)[0]
        many = q(cur, """SELECT COUNT(*) AS customer_masters FROM (SELECT m.customer_master_id FROM raw_crm.members m
                         JOIN silver.v_crm_record s ON s.src_table = 'members' AND s.src_id = m.id WHERE m.customer_master_id IS NOT NULL
                         GROUP BY m.customer_master_id HAVING COUNT(DISTINCT s.name_key) >= 5) z""")[0]
        out["cases"].append(dict(
            key="link_email", group="special", code="R0 (แก้แล้ว)", title="CRM ผูกคนต่างชื่อเข้า customer_master เดียว (อีเมลเดียวกัน)",
            master_id=None, customer_master_id=cmid,
            why="ลิงก์ของ CRM อย่างเดียวไม่พอ ต้องชื่อหรือเลขบัตรตรงด้วย · ก่อนแก้ (26 พ.ย.) สมาชิกทุกคนที่ชี้ customer_master เดียวกันถูกรวมเป็นคนเดียว → ตอนนี้แยกตามชื่อแล้ว",
            stats=dict(linked, worst_link_names=top["names"], worst_link_members=top["members_linked"], links_with_5plus_names=many["customer_masters"]),
            records=records(cur, "x.src_table = 'members' AND x.src_id IN (SELECT id FROM raw_crm.members WHERE customer_master_id = ?)", cmid, top=15)))
        print("  link_email ✓")

    # S3 ชื่อ+วันเกิดเดียวกัน 20 บัญชี คนละเบอร์ สมัครรัวในวันเดียว (163220)
    out["cases"].append(dict(
        key="farming", group="special", code="R7", title="1 คน 20 บัญชี (ชื่อ + วันเกิดเดียวกัน · คนละเบอร์ / อีเมล)", master_id=163220,
        why="รวมด้วย R7 ชื่อ + วันเกิด (ถูกตามกฎ) · แต่ 20 เบอร์ 20 อีเมล สมัครผ่าน portal สาขาเดียวใน 14 ชม. → น่าจะเปิดบัญชีรับโปร ควรให้ทีม CRM ตรวจ",
        stats=q(cur, """SELECT COUNT(*) AS persons FROM (SELECT x.master_id FROM gold.customer_xref x JOIN silver.v_crm_record s
                        ON s.src_table = x.src_table AND s.src_id = x.src_id WHERE x.src_table = 'members'
                        GROUP BY x.master_id HAVING COUNT(DISTINCT s.phone) >= 5) z""")[0],
        records=records(cur, "x.master_id = 163220 AND x.src_table = 'members'", top=20)))
    print("  farming ✓")

    # S4 วันเกิด default 1980-01-01
    out["cases"].append(dict(
        key="dob_1980", group="special", code="-", title="วันเกิด 1 ม.ค. 1980 = ค่า default ของระบบ",
        why="ไม่ใช้เป็นคีย์ R7 (เหมือน 1 ม.ค. ทุกปี) และไม่คิดช่วงอายุ · เก็บค่าตามที่กรอก",
        stats=dict(q(cur, "SELECT COUNT_BIG(*) AS raw_customer_master FROM raw_crm.customer_master WHERE CAST(birth_date AS date) = '1980-01-01'")[0],
                   **q(cur, "SELECT COUNT_BIG(*) AS masters FROM gold.customer_master WHERE birth_date = '1980-01-01'")[0],
                   next_top=q(cur, "SELECT TOP 1 COUNT_BIG(*) AS n FROM raw_crm.customer_master WHERE CAST(birth_date AS date) <> '1980-01-01' "
                                   "AND birth_date IS NOT NULL GROUP BY CAST(birth_date AS date) ORDER BY 1 DESC")[0]["n"])))
    print("  dob_1980 ✓")

    # S5 เบอร์ / อีเมลที่ใช้ร่วม ≥ 5 ชื่อ → ไม่ใช้เป็นคีย์
    sp = cur.execute("""SELECT TOP 1 phone FROM silver.v_crm_record WHERE phone IS NOT NULL AND name_key IS NOT NULL
                        GROUP BY phone HAVING COUNT(DISTINCT name_key) >= 5 ORDER BY COUNT(DISTINCT name_key) DESC""").fetchall()
    shared = q(cur, """SELECT (SELECT COUNT(*) FROM (SELECT phone FROM silver.v_crm_record WHERE phone IS NOT NULL AND name_key IS NOT NULL
                               GROUP BY phone HAVING COUNT(DISTINCT name_key) >= 5) a) AS shared_phones,
                              (SELECT COUNT(*) FROM (SELECT email FROM silver.v_crm_record WHERE email IS NOT NULL AND name_key IS NOT NULL
                               GROUP BY email HAVING COUNT(DISTINCT name_key) >= 5) b) AS shared_emails""")[0]
    if sp:
        ph = sp[0][0]
        st = q(cur, """SELECT COUNT(*) AS records, COUNT(DISTINCT s.name_key) AS names, COUNT(DISTINCT x.master_id) AS masters
                       FROM silver.v_crm_record s JOIN gold.customer_xref x ON x.src_table = s.src_table AND x.src_id = s.src_id WHERE s.phone = ?""", ph)[0]
        out["cases"].append(dict(
            key="shared_contact", group="special", code="ไม่ใช้คีย์", title="เบอร์ / อีเมลกลาง (ใช้ร่วม ≥ 5 ชื่อ)",
            why="เบอร์ร้าน / เบอร์พนักงานกรอกแทนลูกค้า → ไม่ใช้เป็นคีย์ ไม่งั้นรวมคนแปลกหน้าเป็นคนเดียว",
            stats=dict(shared, **st), records=records(cur, "s.phone = ?", ph, top=12)))
        print("  shared_contact ✓")

    # S6 cuscode เดียวผูก 2 crm_id
    cs = cur.execute("SELECT TOP 1 cuscode FROM gold.mkt_crm_map WHERE cuscode_shared = 1 ORDER BY CHECKSUM(cuscode)").fetchall()
    same = q(cur, """SELECT COUNT(*) AS cuscodes, SUM(CASE WHEN nm = 1 THEN 1 ELSE 0 END) AS same_person FROM (
                       SELECT LTRIM(RTRIM(mb.itec_cuscode)) AS c, COUNT(DISTINCT x.master_id) AS nm FROM raw_crm.members mb
                       JOIN gold.customer_xref x ON x.src_table = 'members' AND x.src_id = mb.id
                       WHERE NULLIF(LTRIM(RTRIM(mb.itec_cuscode)), '') IS NOT NULL GROUP BY LTRIM(RTRIM(mb.itec_cuscode)) HAVING COUNT(*) > 1) z""")[0]
    if cs:
        out["cases"].append(dict(
            key="cuscode_shared", group="special", code="-", title="1 cuscode ผูก 2 crm_id",
            why="ใน mapping ใช้ crm_id ที่อัปเดตล่าสุด และติดธง cuscode_shared = 1 · ต้องตรวจกับ CRM.dbo.crmid บน .84 อีกรอบ",
            stats=same, records=records(cur, "x.src_table = 'members' AND x.src_id IN (SELECT id FROM raw_crm.members WHERE LTRIM(RTRIM(itec_cuscode)) = ?)",
                                         cs[0][0], top=4)))
        print("  cuscode_shared ✓")

    # S7 ชื่อเขียนต่างกัน (คำนำหน้า / ช่องว่าง / จุด) แต่คนเดียวกัน — ใช้ 163220 (customer_master)
    out["cases"].append(dict(
        key="name_variants", group="special", code="clean", title="ชื่อเขียนต่างกันแต่เป็นชื่อเดียว",
        why="ตัดคำนำหน้า (นาย / คุณ / Mr) ช่องว่าง จุด ขีด ก่อนเทียบ (name_key) · คำนำหน้าเก็บแยกไว้ใช้ดูเพศ / สถานะสมรส",
        records=q(cur, f"""SELECT TOP 8 ISNULL(s.title_raw, '-') AS title_raw, ISNULL(s.title_std, '-') AS title_std,
                               LEFT(s.first_name, 2) + 'xxx (' + CAST(LEN(s.first_name) AS varchar) + ')' AS first_len,
                               LEFT(s.last_name, 2) + 'xxx (' + CAST(LEN(s.last_name) AS varchar) + ')' AS last_len, COUNT(*) AS n
                           FROM gold.customer_xref x JOIN silver.v_crm_record s ON s.src_table = x.src_table AND s.src_id = x.src_id
                           WHERE x.master_id = 163220 AND s.first_name IS NOT NULL GROUP BY s.title_raw, s.title_std, s.first_name, s.last_name ORDER BY n DESC""")))
    print("  name_variants ✓")

    os.makedirs(OUT, exist_ok=True)
    js = os.path.join(OUT, f"crm_cases_{DAY}.json")
    with open(js, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=str)
    xl = os.path.join(OUT, f"crm_cases_{DAY}.xlsx")
    with pd.ExcelWriter(xl) as w:
        pd.DataFrame([dict(key=c["key"], title=c["title"], code=c["code"], master_id=c.get("master_id"), why=c["why"],
                           stats=json.dumps(c.get("stats"), ensure_ascii=False, default=str) if c.get("stats") else "")
                      for c in out["cases"]]).to_excel(w, sheet_name="cases", index=False)
        for c in out["cases"]:
            pd.DataFrame(c.get("records", [])).to_excel(w, sheet_name=c["key"][:31], index=False)
    print(f"เขียน {js}\n      {xl} · {len(out['cases'])} เคส · {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
