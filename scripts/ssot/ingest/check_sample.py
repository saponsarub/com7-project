# -*- coding: utf-8 -*-
"""ตรวจผลโหลดทดสอบ (โหลดบางส่วน เช่น --max-batches 1) เทียบกับต้นทาง ช่วงคีย์เดียวกัน

    python scripts/ssot/ingest/check_sample.py --bu crm

ต่อตาราง: จำนวนแถว · คีย์ไม่ซ้ำ/ไม่ว่าง · ช่วงคีย์ · _ingest_time · ผลรวมคีย์ (ต้นทาง = ปลายทาง ในช่วงคีย์ที่โหลด)
         · จำนวนแถวที่ชื่อมีภาษาไทย (ภาษาไทยไม่เพี้ยน) · ยอดเงินรวม (ถ้ามี) · meta.load_state
พิมพ์เฉพาะตัวเลขสรุป ไม่พิมพ์ข้อมูลลูกค้า · log → _out/logs/check_sample_*.log
"""
import argparse
import json

from lib import is_mysql, key_of, load_schema, log, q, qm, src_connect, start_log, target_connect
from manifest import pick

THAI_COL = {"customer_master": "first_name", "members": "first_name"}
AMOUNT_COL = {"customers_order_ingestion": "total_with_discount"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bu", required=True)
    a = ap.parse_args()
    start_log(f"check_sample_{a.bu}")
    tc = target_connect(autocommit=True)
    out = []
    for t in pick(a.bu):
        st = tc.cursor().execute("SELECT mode, status, last_key, rows_loaded, batches FROM meta.load_state WHERE bu = ? AND tbl = ?",
                                 t.bu, t.name).fetchone()
        if not st:
            continue
        key = key_of(t, load_schema(t))
        k = key[0]
        raw = f"raw_{t.bu}.{q(t.name)}"
        c = tc.cursor()
        n, nd, nn, kmin, kmax, ksum, ti0, ti1, runs = c.execute(
            f"SELECT COUNT_BIG(*), COUNT(DISTINCT {q(k)}), SUM(CASE WHEN {q(k)} IS NULL THEN 1 ELSE 0 END), MIN({q(k)}), MAX({q(k)}), "
            f"SUM(CAST({q(k)} AS decimal(38,0))), MIN(_ingest_time), MAX(_ingest_time), COUNT(DISTINCT _run_id) FROM {raw}").fetchone()
        ncol = c.execute(f"SELECT COUNT(*) FROM sys.columns WHERE object_id = OBJECT_ID('raw_{t.bu}.{t.name}')").fetchone()[0]
        th_t = am_t = th_s = am_s = None
        if t.name in THAI_COL:
            # collation Thai_CI_AS ใช้ช่วง [ก-๙] ไม่ได้ → เทียบแบบ binary ด้วยรหัส Unicode U+0E01–U+0E5B
            th_t = c.execute(f"SELECT COUNT_BIG(*) FROM {raw} WHERE {q(THAI_COL[t.name])} COLLATE Latin1_General_BIN "
                             f"LIKE N'%[' + NCHAR(3585) + N'-' + NCHAR(3675) + N']%'").fetchone()[0]
        if t.name in AMOUNT_COL:
            am_t = float(c.execute(f"SELECT SUM(CAST({q(AMOUNT_COL[t.name])} AS decimal(38,4))) FROM {raw}").fetchone()[0] or 0)
        # ต้นทาง: ช่วงคีย์เดียวกัน
        sc = src_connect(t).cursor()
        if is_mysql(t):
            rng = f"FROM {qm(t.src)} WHERE {qm(k)} BETWEEN %s AND %s"
            sc.execute(f"SELECT COUNT(*), SUM({qm(k)}) {rng}", (kmin, kmax)); s_n, s_sum = sc.fetchone()
            if t.name in THAI_COL:
                sc.execute(f"SELECT SUM({qm(THAI_COL[t.name])} REGEXP '[ก-๙]') {rng}", (kmin, kmax)); th_s = sc.fetchone()[0]
            if t.name in AMOUNT_COL:
                sc.execute(f"SELECT SUM({qm(AMOUNT_COL[t.name])}) {rng}", (kmin, kmax)); am_s = float(sc.fetchone()[0] or 0)
            sc.execute("SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s", (t.database, t.src))
            s_col = sc.fetchone()[0]
        else:
            raise SystemExit("check_sample รองรับ CRM (MySQL) ก่อน")
        r = dict(table=t.fq, rows=int(n), source_rows_same_range=int(s_n), key_range=[kmin, kmax], key_distinct=int(nd), key_null=int(nn),
                 key_sum_match=int(ksum) == int(s_sum), columns_target=int(ncol), columns_source=int(s_col),
                 ingest_time=[str(ti0), str(ti1)], run_ids=int(runs), state=dict(zip(["mode", "status", "last_key", "rows", "batches"], st)))
        if th_t is not None:
            r["thai_name_rows"] = [int(th_s or 0), int(th_t)]
        if am_t is not None:
            r["amount_sum"] = [round(am_s, 2), round(am_t, 2)]
        ok = (n == s_n and nd == n and nn == 0 and r["key_sum_match"] and ncol == s_col + 2
              and (th_t is None or int(th_s or 0) == th_t) and (am_t is None or abs(am_s - am_t) < 0.01))
        r["ok"] = bool(ok)
        out.append(r)
        log(("✓" if ok else "✗"), json.dumps(r, ensure_ascii=False, default=str))
    log(f"{sum(r['ok'] for r in out)}/{len(out)} tables OK")


if __name__ == "__main__":
    main()
