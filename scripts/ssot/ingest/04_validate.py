# -*- coding: utf-8 -*-
"""ขั้น 04 · ตรวจว่าข้อมูลเข้าจริงและครบ — รันต่อจาก 03 ทุกครั้ง (run_phase1a.py เรียกให้เอง)

    python scripts/ssot/ingest/04_validate.py                  ทุกตารางที่โหลดเสร็จแล้ว
    python scripts/ssot/ingest/04_validate.py --bu k2
    python scripts/ssot/ingest/04_validate.py --no-source      ไม่นับต้นทางทั้งตาราง (ตารางใหญ่ นับนาน) · ยังเทียบรายวันอยู่

เช็ก → meta.validate_result + _out/validate_<วันที่>.json
  loaded_recent  โหลดสำเร็จภายใน 26 ชม. (ไม่มีรอบไหนหลุด)
  rows_match     COUNT ปลายทาง = COUNT ต้นทาง (เงื่อนไขกรองเดียวกัน · ยอมต่าง 0.1% เพราะต้นทางเพิ่มแถวระหว่างโหลด)
  key_unique     ไม่มีคีย์ซ้ำ (ถ้าซ้ำ = คีย์ใน manifest ไม่ unique → keyset อาจข้ามแถว ต้องแก้คีย์)
  key_not_null   คีย์ไม่ว่าง
  fresh          ตารางที่มี watermark: ค่าล่าสุดใน raw ไม่เก่ากว่า 2 วัน (ต้นทางยังส่งข้อมูลใหม่มา)
  daily_<วันที่>  ตารางยอดขาย/สัญญา: จำนวนแถว + ยอดเงินรายวัน 7 วันล่าสุด (ไม่รวมวันนี้) ต้นทาง = ปลายทาง
"""
import argparse
import json
import time
from datetime import date, datetime, timedelta

from lib import OUT, count_sql, is_mysql, key_of, load_schema, log, q, qm, src_connect, start_log, target_connect
from manifest import pick

TOL = 0.001
DAYS = 7


def daily_source(t, cur):
    d, a = t.recon
    since = date.today() - timedelta(days=DAYS)
    if is_mysql(t):
        amt = f"SUM(x.{qm(a)})" if a else "0"
        sql = (f"SELECT DATE(x.{qm(d)}), COUNT(*), {amt} FROM {qm(t.src)} x WHERE x.{qm(d)} >= %s AND x.{qm(d)} < %s"
               + (f" AND ({t.where})" if t.where else "") + f" GROUP BY DATE(x.{qm(d)})")
    else:
        amt = f"SUM(CAST(x.{q(a)} AS decimal(38,4)))" if a else "0"
        sql = (f"SELECT CAST(x.{q(d)} AS date), COUNT_BIG(*), {amt} FROM {t.src} x{'' if t.linked else ' WITH (NOLOCK)'} "
               f"WHERE x.{q(d)} >= ? AND x.{q(d)} < ?" + (f" AND ({t.where})" if t.where else "") + f" GROUP BY CAST(x.{q(d)} AS date)")
    cur.execute(sql, (since, date.today()))
    return {str(r[0])[:10]: (int(r[1]), float(r[2] or 0)) for r in cur.fetchall()}


def daily_target(t, cur):
    d, a = t.recon
    since = date.today() - timedelta(days=DAYS)
    amt = f"SUM(CAST({q(a)} AS decimal(38,4)))" if a else "0"
    cur.execute(f"SELECT CAST({q(d)} AS date), COUNT_BIG(*), {amt} FROM raw_{t.bu}.{q(t.name)} "
                f"WHERE {q(d)} >= ? AND {q(d)} < ? GROUP BY CAST({q(d)} AS date)", since, date.today())
    return {str(r[0])[:10]: (int(r[1]), float(r[2] or 0)) for r in cur.fetchall()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bu"); ap.add_argument("--table")
    ap.add_argument("--no-source", action="store_true")
    a = ap.parse_args()
    start_log("04_validate")
    tc = target_connect(autocommit=True)
    res = []
    for t in pick(a.bu, a.table):
        st = tc.cursor().execute("SELECT status, updated_at FROM meta.load_state WHERE bu = ? AND tbl = ?", t.bu, t.name).fetchone()
        if not st or st[0] != "done":
            continue
        key = key_of(t, load_schema(t))
        raw = f"raw_{t.bu}.{q(t.name)}"
        cur = tc.cursor()
        checks = []
        age = (datetime.now() - st[1]).total_seconds() / 3600
        checks.append(("loaded_recent", age <= 26, None, round(age), f"โหลดล่าสุด {age:.0f} ชม. ก่อน"))
        n_tgt = cur.execute(f"SELECT COUNT_BIG(*) FROM {raw}").fetchone()[0]
        if not a.no_source:
            t0 = time.time()
            sql, params = count_sql(t)
            sc = src_connect(t).cursor(); sc.execute(sql, params); n_src = sc.fetchone()[0]
            ok = abs(n_src - n_tgt) <= max(1, n_src * TOL)
            checks.append(("rows_match", ok, n_src, n_tgt, f"source {n_src:,} · target {n_tgt:,} · นับ {time.time() - t0:.0f}s"))
        kl = ", ".join(q(k) for k in key)
        dup = cur.execute(f"SELECT COUNT_BIG(*) FROM (SELECT {kl} FROM {raw} GROUP BY {kl} HAVING COUNT(*) > 1) d").fetchone()[0]
        nul = cur.execute(f"SELECT COUNT_BIG(*) FROM {raw} WHERE " + " OR ".join(f"{q(k)} IS NULL" for k in key)).fetchone()[0]
        checks += [("key_unique", dup == 0, None, dup, f"{dup:,} คีย์ซ้ำ"), ("key_not_null", nul == 0, None, nul, f"{nul:,} แถวคีย์ว่าง")]
        if t.watermark:
            wm = cur.execute(f"SELECT MAX({q(t.watermark)}) FROM {raw}").fetchone()[0]
            lag = (datetime.now() - wm).days if wm else None
            checks.append(("fresh", lag is not None and lag <= 2, None, lag, f"{t.watermark} ล่าสุด {wm}"))
        if t.recon:
            s_d = daily_source(t, src_connect(t).cursor()); t_d = daily_target(t, cur)
            for day in sorted(set(s_d) | set(t_d)):
                (sn, sa), (tn, ta) = s_d.get(day, (0, 0.0)), t_d.get(day, (0, 0.0))
                ok = sn == tn and abs(sa - ta) < 0.01
                checks.append((f"daily_{day}", ok, sn, tn, f"แถว {sn:,}/{tn:,} · ยอด {sa:,.2f}/{ta:,.2f}"))
        for name, ok, s, v, d in checks:
            tc.cursor().execute("INSERT INTO meta.validate_result (bu, tbl, check_name, ok, source_val, target_val, detail) "
                                "VALUES (?, ?, ?, ?, ?, ?, ?)", t.bu, t.name, name, int(ok), s, v, d)
            res.append(dict(table=t.fq, check=name, ok=bool(ok), detail=d))
        bad = [n for n, ok, *_ in checks if not ok]
        log(f"{t.fq:38} {len(checks) - len(bad)}/{len(checks)} ผ่าน" + (f" · ✗ {', '.join(bad)}" if bad else ""))
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"validate_{time.strftime('%Y%m%d')}.json"
    p.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    bad = [r for r in res if not r["ok"]]
    log(f"{len(res)} checks · ไม่ผ่าน {len(bad)} → {p}")


if __name__ == "__main__":
    main()
