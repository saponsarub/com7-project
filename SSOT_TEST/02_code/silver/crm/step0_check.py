# -*- coding: utf-8 -*-
"""
ดูสถานะ silver CRM (อ่านอย่างเดียว ไม่เขียนอะไร) — แบบเดียวกับ bronze\\crm\\step1_check.py · รันได้บ่อยเท่าที่อยากดู

    python step0_check.py            นับแถว raw ที่ยังไม่ clean ด้วย (สแกน raw ~ไม่ถึง 1–2 นาที)
    python step0_check.py --fast     ข้ามการนับแถวค้าง clean (เร็ว)

แสดง: ① clean: raw → silver.crm_<ตาราง> ครบกี่ %  ② silver_id: ซ้ำภายในตาราง (กี่คน · ซ้ำกี่แถว)
      ③ gold: master_id มีแล้วหรือยัง  ④ รอบล่าสุดของแต่ละขั้น (meta.load_history)  ⑤ รอบหน้าควรรันอะไร
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))          # 02_code
sys.path.insert(0, HERE)

import crm_config as C                                               # noqa: E402
from ssot.layer_common import get_state, target_connect              # noqa: E402

FAST = "--fast" in sys.argv


def nrows(cur, full_name):
    """จำนวนแถวจาก sys.dm_db_partition_stats (ทันที ไม่สแกน) · None = ยังไม่มีตาราง"""
    if cur.execute("SELECT OBJECT_ID(?)", full_name).fetchone()[0] is None:
        return None
    return cur.execute("SELECT SUM(row_count) FROM sys.dm_db_partition_stats "
                       "WHERE object_id = OBJECT_ID(?) AND index_id IN (0, 1)", full_name).fetchone()[0] or 0


def fmt(n):
    return "-" if n is None else f"{n:,}"


print("ต่อเครื่อง 250 ...", end=" ", flush=True)
tc = target_connect()
cur = tc.cursor()
print("ได้")

# ── ① clean ─────────────────────────────────────────────────────────
print(f"\n① clean: raw_crm → silver.crm_<ตาราง>{'' if not FAST else '  (--fast: ไม่นับแถวค้าง)'}\n")
print(f"{'ตาราง':18} {'raw':>13} {'silver':>13} {'%':>6} {'ค้าง clean':>11}  {'สถานะ':8} {'_run_id ล่าสุด':>15}  รอบหน้า")
pending_any = False
for t in C.SOURCES:
    raw, sil = nrows(cur, f"raw_crm.{t}"), nrows(cur, f"silver.{C.TARGET[t]}")
    st = get_state(tc, C.BU, t)
    last = st["last_run"] if st else 0
    pend = None
    if not FAST and raw is not None:
        pend = cur.execute(f"SELECT COUNT_BIG(*) FROM raw_crm.[{t}] WITH (NOLOCK) WHERE _run_id > ?", last).fetchone()[0]
        pending_any |= pend > 0
    if sil is None:
        nxt = "ยังไม่มีตาราง → python step1_create_tables.py --apply"
    elif st is None:
        nxt = "ยังไม่เคย clean → python run_clean.py"
    elif st["status"] != "done":
        nxt = f"รอบก่อน {st['status']} → python run_clean.py (ทำต่อจาก _run_id {last})"
    elif pend:
        nxt = "มีแถวใหม่จาก CDC → python run_clean.py"
    else:
        nxt = "ครบแล้ว" if pend == 0 else "ครบแล้ว (ถ้า CDC ไม่มีแถวใหม่)"
    pct = f"{sil / raw * 100:5.1f}" if raw and sil is not None else "-"
    print(f"{t:18} {fmt(raw):>13} {fmt(sil):>13} {pct:>6} {fmt(pend):>11}  {(st or {}).get('status', '-'):8} {str(last or '-'):>15}  {nxt}")

# ── ② silver_id · ③ master_id ───────────────────────────────────────
print("\n② ซ้ำภายในตาราง (silver_id) · ③ ซ้ำข้ามตาราง (master_id) — จาก gold.customer_xref\n")
if nrows(cur, "gold.customer_xref") is None:
    print("  ยังไม่มี gold.customer_xref → python ..\\..\\gold\\step1_create_tables.py --apply")
    xr = []
else:
    xr = cur.execute("SELECT src_table, COUNT_BIG(*), COUNT_BIG(silver_id), COUNT_BIG(DISTINCT silver_id), COUNT_BIG(master_id) "
                     "FROM gold.customer_xref WITH (NOLOCK) WHERE src_bu = 'crm' GROUP BY src_table").fetchall()
    xr = {r[0]: r[1:] for r in xr}
    print(f"{'ตาราง':18} {'silver':>13} {'มี silver_id':>13} {'%':>6} {'คน':>13} {'ซ้ำ (แถว)':>11} {'มี master_id':>13}  รอบหน้า")
    tot = [0, 0, 0, 0, 0]
    for t in C.SOURCES:
        sil = nrows(cur, f"silver.{C.TARGET[t]}") or 0
        n, n_sid, people, n_mid = xr.get(t, (0, 0, 0, 0))
        pct = f"{n_sid / sil * 100:5.1f}" if sil else "-"
        nxt = "ยังไม่มี silver_id → python run_silver.py" if n_sid == 0 else \
              ("มีแถว clean ที่ยังไม่มี silver_id → python run_silver.py" if n_sid < sil else "ครบแล้ว")
        print(f"{t:18} {sil:>13,} {n_sid:>13,} {pct:>6} {people:>13,} {n_sid - people:>11,} {n_mid:>13,}  {nxt}")
        for i, v in enumerate([sil, n_sid, people, n_sid - people, n_mid]):
            tot[i] += v
    print(f"{'รวม':18} {tot[0]:>13,} {tot[1]:>13,} {'':>6} {tot[2]:>13,} {tot[3]:>11,} {tot[4]:>13,}  (คน = นับแยกตาราง · คนเดียวกันข้ามตารางนับซ้ำ จนกว่าจะทำ gold)")
    if tot[1]:
        masters = cur.execute("SELECT COUNT_BIG(DISTINCT master_id) FROM gold.customer_xref WITH (NOLOCK) WHERE master_id IS NOT NULL").fetchone()[0]
        gm = nrows(cur, "gold.customer_master")
        if tot[4] == 0:
            print("\n③ gold: ยังไม่มี master_id → python ..\\..\\gold\\run_gold.py")
        else:
            print(f"\n③ gold: master_id {masters:,} คน (จาก {tot[4]:,} แถว · ซ้ำข้ามตาราง {tot[2] - masters:,}) · gold.customer_master {fmt(gm)} แถว"
                  + ("" if tot[4] == tot[1] else f" · ⚠ ยังไม่มี master_id {tot[1] - tot[4]:,} แถว → run_gold.py"))

# ── ④ รอบล่าสุด ─────────────────────────────────────────────────────
print("\n④ รอบล่าสุดของแต่ละขั้น (meta.load_history)\n")
print(f"{'ขั้น':12} {'ตาราง':18} {'สถานะ':9} {'เริ่ม':19} {'จบ':19} {'นาที':>6} {'แถว':>13}  error")
rows = cur.execute("""
    SELECT bu, tbl, status, started_at, ended_at, rows_loaded, error FROM (
      SELECT *, ROW_NUMBER() OVER (PARTITION BY bu, tbl ORDER BY started_at DESC) rn
      FROM meta.load_history WHERE bu IN (?, 'silver_crm', 'gold')) x
    WHERE rn = 1 ORDER BY CASE bu WHEN ? THEN 1 WHEN 'silver_crm' THEN 2 ELSE 3 END, tbl""", C.BU, C.BU).fetchall()
for bu, tbl, status, s, e, n, err in rows:
    mins = f"{(e - s).total_seconds() / 60:6.1f}" if s and e else "-"
    print(f"{bu:12} {tbl:18} {status:9} {str(s)[:19]:19} {str(e or 'กำลังรัน')[:19]:19} {mins:>6} {fmt(n):>13}  {(err or '')[:60]}")

running = [r for r in rows if r[2] == "running"]
print("\n⑤ " + ("⚠ มีขั้นที่สถานะ running — ถ้าไม่มี process รันอยู่จริง แปลว่าหลุดกลางทาง (รันขั้นนั้นใหม่ได้)" if running else
              "ไม่มีขั้นที่ค้าง running"))
print("   ทั้งสาย: python pipeline.py --from clean   (① → ② → ③ · task \"SSOT pipeline crm\" รันเองทุกวัน 01:00)")
