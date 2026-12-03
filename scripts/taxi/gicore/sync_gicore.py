# -*- coding: utf-8 -*-
"""
sync_gicore.py — ดึง "ตัวเลขสรุป" จาก GI Core (MySQL aion · อ่านอย่างเดียว) มาเก็บใน SQLite บนเครื่อง
ให้หน้า dashboard + ผู้ช่วย AI ใช้ — ไม่ยิง GI Core ทุกครั้งที่มีคนเปิดหน้า/ถามคำถาม

    python scripts/taxi/gicore/sync_gicore.py              ดึงใหม่ทั้งหมด (~1 นาที · 11 query · พักระหว่าง query)
    python scripts/taxi/gicore/sync_gicore.py --check      ดูว่าไฟล์ปลายทางมีอะไร ไม่ต่อ GI Core

ปลายทาง: env GI_AGG_DB (ค่าเริ่มต้น D:\\Taxi\\gicore\\gicore_agg.db)
ต่อ GI Core: profile evgi (env EVGI_USER / EVGI_PWD) ผ่าน scripts/evgi/_conn.py (session read-only · 30 วิ/query)

⚠️ เก็บเฉพาะยอดรวม (GROUP BY) — ไม่มีชื่อ · เบอร์ · เลขบัตร · ที่อยู่ · VIN · ทะเบียน ของใครเลย
   ข้อความอิสระที่พนักงานพิมพ์ (remark · detail · comment) ไม่ดึง · is_cancel ของ booking เป็นตัวเลือกจากรายการ (9 ค่า) จึงเก็บได้
เวลาทั้งหมดแปลงเป็นเวลาไทยแล้ว (GI Core เก็บ UTC)
"""
import os
import sqlite3
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]                       # scripts/
sys.path.insert(0, str(ROOT / "evgi"))
OUT = Path(os.environ.get("GI_AGG_DB", r"D:\Taxi\gicore\gicore_agg.db"))
TH = "+ INTERVAL 7 HOUR"

SERIES = """LEFT JOIN cars_colors cc ON cc.id_color = {col}
            LEFT JOIN cars_series s ON s.id_serie = cc.id_serie_2"""

# ชื่อตาราง SQLite · คำอธิบาย (ผู้ช่วย AI อ่านอันนี้) · คอลัมน์ (ชื่อ ชนิด คำอธิบาย) · SQL ฝั่ง GI Core
TABLES = [
    ("booking_daily", "การจองรถ (ซื้อรถทั่วไป Aion · ตาราง booking) รวมรายวันตามวันที่สร้างใบจอง",
     [("d", "TEXT", "วันที่จอง YYYY-MM-DD"), ("series", "TEXT", "รุ่นรถ"), ("model", "TEXT", "กลุ่มรุ่น"),
      ("branch_company", "TEXT", "รหัสบริษัท GI01-GI12 ของสาขาที่จอง ('-' = สาขายังไม่ผูกบริษัท · ส่วนใหญ่)"),
      ("branch_mode", "TEXT", "ประเภทจุดขาย Event / Shop / HQ / Normal"), ("branch_province", "TEXT", "จังหวัดของสาขา"),
      ("order_type", "TEXT", "normal = ลูกค้าทั่วไป · fleet = ขายองค์กร/ฝูงรถ"), ("payment", "TEXT", "ช่องทางจ่ายมัดจำ"),
      ("cust_channel", "TEXT", "ช่องทางที่ลูกค้ามา (customers.channel)"),
      ("n", "INTEGER", "จำนวนใบจอง"), ("cancelled", "INTEGER", "ในจำนวนนั้นยกเลิกแล้ว"), ("deposit", "REAL", "มัดจำรวม (บาท)")],
     f"""SELECT DATE(b.createdAt {TH}), COALESCE(s.name,'?'), COALESCE(m.name,'?'), COALESCE(co.id_company,'-'),
                COALESCE(l.mode,'-'), COALESCE(p.name_province_th,'-'), b.order_type, COALESCE(b.payment_gateway,'-'),
                COALESCE(cu.channel,'-'), COUNT(*), SUM(b.is_cancel IS NOT NULL), SUM(b.deposit)
         FROM booking b {SERIES.format(col='b.id_car_color')}
         LEFT JOIN cars_models m ON m.id_model = s.id_model_2
         LEFT JOIN locations l ON l.location_id = b.id_location_2
         LEFT JOIN company co ON co.company_id = l.id_company_2
         LEFT JOIN districts di ON di.id_district = l.id_district_2
         LEFT JOIN amphures a ON a.id_amphure = di.amphure_id_2
         LEFT JOIN provinces p ON p.id_province = a.province_id_2
         LEFT JOIN customers cu ON cu.id_customer = b.id_customer_2
         GROUP BY 1,2,3,4,5,6,7,8,9"""),

    ("booking_cancel_reason", "เหตุผลยกเลิกการจอง (ตัวเลือกจากระบบ) รายเดือน",
     [("ym", "TEXT", "เดือนที่จอง YYYY-MM"), ("reason", "TEXT", "เหตุผล"), ("n", "INTEGER", "จำนวน")],
     f"""SELECT DATE_FORMAT(createdAt {TH}, '%Y-%m'), is_cancel, COUNT(*) FROM booking
         WHERE is_cancel IS NOT NULL GROUP BY 1,2"""),

    ("booking_status_now", "สถานะการจับคู่รถของใบจอง ณ วันที่ดึง (booking.status_match · ใช้กับใบจองใหม่ ~ปี 2026 · ใบเก่าเป็น '(ไม่ระบุ)')",
     [("status", "TEXT", "a_wait_match → b_wait_approve → c_wait_create_c → d_create_c → f_wait_check_c → g_wait_approve_c → h_approve_c → h2_wait_gi / h3_gi_reject / h4_gi_pass → h5_sa_pass → h6_wait_delivery · ตก: e_reject i_reject_c j_cancel_c gg_gm_cancel"),
      ("n", "INTEGER", "จำนวนใบจอง"), ("cancelled", "INTEGER", "ที่ยกเลิกแล้ว")],
     """SELECT COALESCE(status_match,'(ไม่ระบุ)'), COUNT(*), SUM(is_cancel IS NOT NULL) FROM booking GROUP BY 1"""),

    ("contract_monthly", "สัญญาซื้อรถ (booking_contract) รวมรายเดือนตามวันที่ทำสัญญา",
     [("ym", "TEXT", "เดือน YYYY-MM"), ("mode", "TEXT", "cash = เงินสด · leasing = ไฟแนนซ์"), ("series", "TEXT", "รุ่นรถ"),
      ("finance_company", "TEXT", "บริษัทไฟแนนซ์ ('-' = เงินสด)"), ("shop_mode", "TEXT", "walkin / online"),
      ("order_type", "TEXT", "normal / fleet"), ("n", "INTEGER", "จำนวนสัญญา"), ("n_priced", "INTEGER", "สัญญาที่กรอกราคารถ > 0"),
      ("sum_price", "REAL", "ราคารถรวม (บาท)"), ("sum_down", "REAL", "เงินดาวน์รวม"), ("sum_discount", "REAL", "ส่วนลดรวม"),
      ("sum_months", "REAL", "จำนวนงวดรวม (หาร n เพื่อหาค่าเฉลี่ย)")],
     f"""SELECT DATE_FORMAT(bc.createdAt {TH}, '%Y-%m'), bc.mode, COALESCE(s.name,'?'),
                COALESCE(NULLIF(TRIM(bc.finance_company),''),'-'), bc.shop_mode, b.order_type,
                COUNT(*), SUM(bc.price_car > 0), SUM(bc.price_car), SUM(bc.down_payment), SUM(bc.discount_car), SUM(bc.borrow_month)
         FROM booking_contract bc JOIN booking b ON b.id_booking = bc.id_booking_2
         {SERIES.format(col='b.id_car_color')}
         GROUP BY 1,2,3,4,5,6"""),

    ("taxi_daily", "ใบสมัครแท็กซี่ EV7 (ตาราง taxi) รวมรายวันตามวันที่สมัคร · สถานะ = สถานะปัจจุบันของใบนั้น",
     [("d", "TEXT", "วันที่สมัคร YYYY-MM-DD"),
      ("status", "TEXT", "Wait (รอ) · pre_approve · Approve (อนุมัติ) · wait_match_car · wait_contract · check_slip_delivery · delivery (ส่งมอบรถแล้ว) · Rework · Reject · Not_interest"),
      ("channel", "TEXT", "ช่องทางเข้า เช่น Facebook - EV7 · เบอร์ท้ายรถ EV7 · Line OA - EV7"), ("source", "TEXT", "แหล่ง (Social - EV7 · Call in · Referal …)"),
      ("assessment", "TEXT", "ความสนใจที่ sales ประเมิน HOT / WARM / COOL / LOST"), ("is_taxi", "INTEGER", "1 = เป็นคนขับแท็กซี่อยู่แล้ว [อนุมาน]"),
      ("series", "TEXT", "รุ่นรถ (รุ่นจริงถ้ามี ไม่งั้นรุ่นที่สมัคร)"), ("old_taxi_type", "TEXT", "เชื้อเพลิงรถแท็กซี่เดิม"),
      ("type_contract", "TEXT", "long_contract / short_contract"), ("n", "INTEGER", "จำนวนใบสมัคร")],
     f"""SELECT DATE(t.createdAt {TH}), t.status, COALESCE(t.channel,'-'), COALESCE(t.source,'-'), COALESCE(t.assessment,'-'),
                t.is_taxi, COALESCE(s.name,'?'), COALESCE(t.old_taxi_type,'-'), COALESCE(t.type_contract,'-'), COUNT(*)
         FROM taxi t LEFT JOIN cars_series s ON s.id_serie = COALESCE(t.id_series_real, t.id_serie_2)
         GROUP BY 1,2,3,4,5,6,7,8,9"""),

    ("interest_daily", "ลูกค้าแสดงความสนใจรถ (ตาราง interesting = lead ขาเข้า) รายวัน",
     [("d", "TEXT", "วันที่ YYYY-MM-DD"), ("channel", "TEXT", "ช่องทาง Event / Walk in / Facebook …"),
      ("interest", "TEXT", "สนใจทดลองขับ / สนใจจองรถ"), ("series", "TEXT", "รุ่นที่สนใจ"), ("branch_mode", "TEXT", "Event / Shop / HQ"),
      ("n", "INTEGER", "จำนวน")],
     f"""SELECT DATE(i.createdAt {TH}), COALESCE(i.channel,'-'), COALESCE(i.interest,'-'), COALESCE(s.name,'?'), COALESCE(l.mode,'-'), COUNT(*)
         FROM interesting i {SERIES.format(col='i.id_color_2')}
         LEFT JOIN locations l ON l.location_id = i.id_location_2
         GROUP BY 1,2,3,4,5"""),

    ("testdrive_daily", "การทดลองขับ (testdrive) รายวันตามวันที่บันทึก",
     [("d", "TEXT", "วันที่ YYYY-MM-DD"), ("series", "TEXT", "รุ่น"), ("branch_mode", "TEXT", "Event / Shop / HQ"),
      ("cancelled", "INTEGER", "1 = ยกเลิก"), ("n", "INTEGER", "จำนวน")],
     f"""SELECT DATE(t.createdAt {TH}), COALESCE(s.name,'?'), COALESCE(l.mode,'-'), (t.is_cancel IS NOT NULL), COUNT(*)
         FROM testdrive t LEFT JOIN cars_series s ON s.id_serie = t.id_serie_2
         LEFT JOIN locations l ON l.location_id = t.id_location_2
         GROUP BY 1,2,3,4"""),

    ("lead_follow_monthly", "การติดตาม lead ของ sales (follow_lead) รายเดือน",
     [("ym", "TEXT", "เดือน YYYY-MM"), ("result", "TEXT", "ผลการติดตาม เช่น สนใจทดลองขับ · ลูกค้าไม่สนใจแล้ว · ติดต่อไม่ได้"),
      ("round", "INTEGER", "รอบที่ติดตาม"), ("n", "INTEGER", "จำนวนครั้ง")],
     f"""SELECT DATE_FORMAT(createdAt {TH}, '%Y-%m'), follow_title, `round`, COUNT(*) FROM follow_lead GROUP BY 1,2,3"""),

    ("stock_now", "สต็อกรถ (cars_colors_stock) ณ วันที่ดึง",
     [("series", "TEXT", "รุ่น"), ("color", "TEXT", "สีภายนอก"), ("status_car", "TEXT", "Available / Matched / Fleet / Unavailable / Delivered"),
      ("floor_plan", "TEXT", "cash / leasing"), ("warehouse", "TEXT", "รหัสคลัง"), ("n", "INTEGER", "จำนวนคัน")],
     f"""SELECT COALESCE(s.name,'?'), COALESCE(cc.out_side_thai, cc.out_side, '-'), st.status_car, st.floor_plan,
                COALESCE(st.warehouse_location,'-'), COUNT(*)
         FROM cars_colors_stock st {SERIES.format(col='st.id_color_2')}
         GROUP BY 1,2,3,4,5"""),

    ("customers_monthly", "ลูกค้าใหม่ (customers) รายเดือน ตามช่องทางและจังหวัด (จังหวัดมีแค่ ~1/3 ของลูกค้า)",
     [("ym", "TEXT", "เดือน YYYY-MM"), ("channel", "TEXT", "ช่องทาง"), ("province", "TEXT", "จังหวัด ('(ไม่ระบุ)' = ไม่ได้กรอกที่อยู่)"),
      ("region", "TEXT", "ภาค"), ("n", "INTEGER", "จำนวนลูกค้า")],
     f"""SELECT DATE_FORMAT(c.createdAt {TH}, '%Y-%m'), COALESCE(c.channel,'-'), COALESCE(p.name_province_th,'(ไม่ระบุ)'),
                COALESCE(g.name_geography,'-'), COUNT(*)
         FROM customers c LEFT JOIN districts di ON di.id_district = c.id_district_2
         LEFT JOIN amphures a ON a.id_amphure = di.amphure_id_2
         LEFT JOIN provinces p ON p.id_province = a.province_id_2
         LEFT JOIN geographies g ON g.id_geography = p.geography_id_2
         GROUP BY 1,2,3,4"""),

    ("car_series", "รุ่นรถทั้งหมด",
     [("series", "TEXT", "ชื่อรุ่น"), ("model", "TEXT", "กลุ่มรุ่น"), ("price", "REAL", "ราคาตั้ง (บาท)"), ("active", "INTEGER", "1 = ยังขาย")],
     """SELECT s.name, COALESCE(m.name,'?'), s.price, s.status FROM cars_series s LEFT JOIN cars_models m ON m.id_model = s.id_model_2"""),
]


# ชื่อบริษัทไฟแนนซ์: GI Core เปลี่ยนรูปแบบชื่อราว พ.ค. 2026 (เช่น "ทีทีบีไดรฟ์" → "ธนาคารทหารไทยธนชาต จำกัด (มหาชน)"
# · กสิกรแยกรายสาขา) → เทียบข้ามปีด้วยชื่อดิบไม่ได้ · คอลัมน์ finance = ชื่อมาตรฐาน (เรียงกฎจากเฉพาะไปกว้าง)
FINANCE_RULES = [
    (r"กรุงศรี", "กรุงศรี ออโต้"), (r"ทิสโก้|tisco", "ทิสโก้"), (r"กสิกร", "ลีสซิ่งกสิกรไทย"),
    (r"ทีทีบี|ทหารไทยธนชาต|ttb", "ทีทีบี (ทหารไทยธนชาต)"), (r"นิสสัน|nissan", "นิสสัน ลีสซิ่ง"),
    (r"ไอซีบีซี|icbc", "ลีสซิ่งไอซีบีซี"), (r"ไทยพาณิชย์|scb", "ไทยพาณิชย์"),
]


def finance_name(raw: str) -> str:
    import re
    s = (raw or "").strip()
    if s in ("", "-"):
        return "-"
    for pat, name in FINANCE_RULES:
        if re.search(pat, s, re.I):
            return name
    s = re.sub(r"\s*สาขา.*$", "", s)                       # ชื่อที่ยังไม่มีกฎ: ตัดคำนำหน้า/ท้ายที่ทำให้ชื่อเดียวกันไม่ตรงกัน
    s = re.sub(r"^(บริษัท|ธนาคาร)\s*|\s*จ[ำํ]กัด(\s*\(มหาชน\))?$", "", s)
    return s.strip() or raw


def normalize(lite) -> int:
    """เพิ่ม/เติม contract_monthly.finance (ชื่อไฟแนนซ์มาตรฐาน) · คืนจำนวนชื่อดิบ"""
    cols = [r[1] for r in lite.execute("PRAGMA table_info(contract_monthly)")]
    if "finance" not in cols:
        lite.execute("ALTER TABLE contract_monthly ADD COLUMN finance TEXT")
        lite.execute("UPDATE table_doc SET columns = columns || ? WHERE name = 'contract_monthly'",
                     ("\nfinance (TEXT): ชื่อไฟแนนซ์มาตรฐาน — ใช้คอลัมน์นี้ (finance_company เป็นชื่อดิบ เปลี่ยนรูปแบบ พ.ค. 2026)",))
    raw = [r[0] for r in lite.execute("SELECT DISTINCT finance_company FROM contract_monthly")]
    lite.executemany("UPDATE contract_monthly SET finance = ? WHERE finance_company IS ?", [(finance_name(r), r) for r in raw])
    return len(raw)


def _cell(v):
    """Decimal → float · date → 'YYYY-MM-DD' (SQLite ไม่มีชนิดวันที่)"""
    if hasattr(v, "is_finite"):
        return float(v)
    if hasattr(v, "isoformat"):
        return v.isoformat()
    return v


def build(out: Path):
    import _conn
    tmp = out.with_suffix(".tmp")
    tmp.unlink(missing_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    lite = sqlite3.connect(tmp)
    lite.execute("CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT)")
    lite.execute("CREATE TABLE table_doc (name TEXT PRIMARY KEY, description TEXT, columns TEXT)")
    cn = _conn.connect(database="aion")
    t0 = time.time()
    try:
        for name, desc, cols, sql in TABLES:
            _, rows = _conn.q(cn, sql)
            lite.execute(f"CREATE TABLE {name} (" + ", ".join(f"{c} {t}" for c, t, _ in cols) + ")")
            lite.executemany(f"INSERT INTO {name} VALUES ({','.join('?' * len(cols))})",
                             [tuple(_cell(v) for v in r) for r in rows])
            lite.execute("INSERT INTO table_doc VALUES (?,?,?)", (name, desc, "\n".join(f"{c} ({t}): {d}" for c, t, d in cols)))
            print(f"  {name:<24} {len(rows):>7,} แถว  ({_conn.q.last_sec:.1f} วิ)")
    finally:
        cn.close()
    print(f"  finance ชื่อมาตรฐาน จาก {normalize(lite)} ชื่อดิบ")
    for c in ("d", "ym"):
        for name, _, cols, _ in TABLES:
            if any(x[0] == c for x in cols):
                lite.execute(f"CREATE INDEX ix_{name}_{c} ON {name}({c})")
    lite.executemany("INSERT INTO meta VALUES (?,?)", [
        ("synced_at", datetime.now().strftime("%Y-%m-%d %H:%M")), ("source", "GI Core (MySQL aion) · ยอดรวม ไม่มีข้อมูลส่วนบุคคล"),
        ("timezone", "เวลาไทย (แปลงจาก UTC แล้ว)"), ("seconds", f"{time.time() - t0:.0f}")])
    lite.commit()
    lite.close()
    os.replace(tmp, out)                     # สลับทีเดียว — หน้าเว็บไม่เห็นไฟล์ครึ่ง ๆ
    print(f"เสร็จ → {out}  ({time.time() - t0:.0f} วิ)")


def check(out: Path):
    if not out.exists():
        sys.exit(f"ยังไม่มี {out} — รัน sync ก่อน")
    lite = sqlite3.connect(f"file:{out}?mode=ro", uri=True)
    for k, v in lite.execute("SELECT key, value FROM meta"):
        print(f"{k}: {v}")
    for (name,) in lite.execute("SELECT name FROM table_doc"):
        print(f"  {name:<24} {lite.execute(f'SELECT COUNT(*) FROM {name}').fetchone()[0]:>7,} แถว")


def renormalize(out: Path):
    """ใช้กฎชื่อไฟแนนซ์ใหม่กับไฟล์ที่มีอยู่ (ไม่ต้องดึง GI Core ใหม่)"""
    lite = sqlite3.connect(out)
    n = normalize(lite)
    lite.commit()
    for raw, name in lite.execute("SELECT DISTINCT finance_company, finance FROM contract_monthly WHERE mode='leasing' ORDER BY 2"):
        print(f"  {name:<24} ← {raw}")
    lite.close()
    print(f"เสร็จ · {n} ชื่อดิบ")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    (check if "--check" in sys.argv else renormalize if "--normalize" in sys.argv else build)(OUT)
