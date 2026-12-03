# -*- coding: utf-8 -*-
"""ขั้น 04 · ตรวจว่าข้อมูลเข้าจริงและครบ — รันต่อจาก 03 ทุกครั้ง (run_phase1a.py เรียกให้เอง)

    python 04_validate.py                  ทุกตารางที่โหลดเสร็จแล้ว
    python 04_validate.py --bu crm
    python 04_validate.py --bu crm --all-status   ตรวจแม้ยังโหลดไม่ครบ (ทดสอบ · rows_match ไม่ผ่านเป็นเรื่องปกติ)
    python 04_validate.py --no-source      ไม่นับต้นทางทั้งตาราง (ตารางใหญ่ นับนาน) · ยังเทียบรายวันอยู่
    python 04_validate.py --run-id 20261118000000   ใส่ผลลงแถวของรอบนั้น (ไม่ใส่ = รอบล่าสุดของแต่ละตาราง)
    ปกติไม่ต้องเรียกเอง — run_phase1a.py เรียกต่อจาก 03 ให้

ผล → meta.load_history แถวเดียวกับที่ 03 เขียน (checks_ok · checks_failed · checks = JSON ทุกเช็ก) + _out/validate_<วันที่>.json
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

# ── ⚙ ค่าที่ปรับได้ ─────────────────────────────────────────────────────────────────────
TOL = 0.001                          # rows_match ยอมให้ต่างกันได้ 0.1% (ต้นทางเพิ่มแถวระหว่างโหลด)
DAYS = 7                             # daily_* เทียบย้อนหลังกี่วัน


def daily_source(t, cur):
    """นับแถว + รวมยอดเงินรายวันจากต้นทาง (ช่วง DAYS วันล่าสุด ไม่รวมวันนี้)

    ใช้คอลัมน์ใน manifest recon=(คอลัมน์วันที่, คอลัมน์ยอดเงิน) · คืน {"2026-11-17": (จำนวนแถว, ยอดรวม), ...}
    """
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
    """แบบเดียวกับ daily_source แต่นับจากตาราง raw บนเครื่อง 250 → เอาไปเทียบกันทีละวัน"""
    d, a = t.recon
    since = date.today() - timedelta(days=DAYS)
    amt = f"SUM(CAST({q(a)} AS decimal(38,4)))" if a else "0"
    cur.execute(f"SELECT CAST({q(d)} AS date), COUNT_BIG(*), {amt} FROM raw_{t.bu}.{q(t.name)} "
                f"WHERE {q(d)} >= ? AND {q(d)} < ? GROUP BY CAST({q(d)} AS date)", since, date.today())
    return {str(r[0])[:10]: (int(r[1]), float(r[2] or 0)) for r in cur.fetchall()}


def main():
    """ตรวจทีละตาราง แล้วเขียนผลลง meta.load_history แถวของรอบนั้น + ไฟล์ _out/validate_<วันที่>.json

    ข้ามตารางที่ยังโหลดไม่ครบ (status ≠ done) ยกเว้นใส่ --all-status
    ทุกเช็กเก็บเป็น (ชื่อ, ผ่านไหม, ค่าต้นทาง, ค่าปลายทาง, คำอธิบาย) → JSON ในคอลัมน์ checks
    ไม่ exit 1 แม้มีเช็กไม่ผ่าน (ผลอยู่ใน load_history ให้ดูตอนเช้า)
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--bu"); ap.add_argument("--table")
    ap.add_argument("--no-source", action="store_true")
    ap.add_argument("--run-id", type=int, default=0, help="รอบที่จะใส่ผล (ไม่ใส่ = รอบล่าสุดของตาราง)")
    ap.add_argument("--all-status", action="store_true", help="ตรวจแม้ตารางยังโหลดไม่ครบ (ทดสอบ · rows_match จะไม่ผ่าน)")
    a = ap.parse_args()
    start_log("04_validate")
    tc = target_connect(autocommit=True)
    res = []
    for t in pick(a.bu, a.table):
        st = tc.cursor().execute("SELECT status, last_ok_at FROM meta.load_state WHERE bu = ? AND tbl = ?", t.bu, t.name).fetchone()
        if not st or (st[0] != "done" and not a.all_status):
            continue
        rid = a.run_id or tc.cursor().execute("SELECT MAX(run_id) FROM meta.load_history WHERE bu = ? AND tbl = ?",
                                              t.bu, t.name).fetchone()[0]
        key = key_of(t, load_schema(t))
        raw = f"raw_{t.bu}.{q(t.name)}"
        cur = tc.cursor()
        checks = []
        # ① loaded_recent: โหลดเสร็จล่าสุดไม่เกิน 26 ชม. (รอบกลางคืนไม่หลุด)
        if st[1] is None:
            checks.append(("loaded_recent", False, None, None, "ยังไม่เคยโหลดเสร็จ"))
        else:
            age = (datetime.now() - st[1]).total_seconds() / 3600
            checks.append(("loaded_recent", age <= 26, None, round(age), f"โหลดเสร็จล่าสุด {age:.0f} ชม. ก่อน"))
        # ② rows_match: จำนวนแถวปลายทาง ≈ ต้นทาง (เงื่อนไขกรองเดียวกัน)
        n_tgt = cur.execute(f"SELECT COUNT_BIG(*) FROM {raw}").fetchone()[0]
        if not a.no_source:
            t0 = time.time()
            sql, params = count_sql(t)
            sc = src_connect(t).cursor(); sc.execute(sql, params); n_src = sc.fetchone()[0]
            ok = abs(n_src - n_tgt) <= max(1, n_src * TOL)
            checks.append(("rows_match", ok, n_src, n_tgt, f"source {n_src:,} · target {n_tgt:,} · นับ {time.time() - t0:.0f}s"))
        # ③ key_unique / key_not_null: คีย์ไม่ซ้ำ ไม่ว่าง (ซ้ำ = คีย์ใน manifest ผิด)
        kl = ", ".join(q(k) for k in key)
        dup = cur.execute(f"SELECT COUNT_BIG(*) FROM (SELECT {kl} FROM {raw} GROUP BY {kl} HAVING COUNT(*) > 1) d").fetchone()[0]
        nul = cur.execute(f"SELECT COUNT_BIG(*) FROM {raw} WHERE " + " OR ".join(f"{q(k)} IS NULL" for k in key)).fetchone()[0]
        checks += [("key_unique", dup == 0, None, dup, f"{dup:,} คีย์ซ้ำ"), ("key_not_null", nul == 0, None, nul, f"{nul:,} แถวคีย์ว่าง")]
        # ④ fresh: เวลาแก้ไขล่าสุดใน raw ไม่เก่ากว่า 2 วัน (ต้นทางยังส่งข้อมูลใหม่มา)
        if t.watermark:
            wm = cur.execute(f"SELECT MAX({q(t.watermark)}) FROM {raw}").fetchone()[0]
            lag = (datetime.now() - wm).days if wm else None
            checks.append(("fresh", lag is not None and lag <= 2, None, lag, f"{t.watermark} ล่าสุด {wm}"))
        # ⑤ daily_<วันที่>: จำนวนแถว + ยอดเงินรายวัน 7 วันล่าสุด ต้นทาง = ปลายทาง
        if t.recon:
            s_d = daily_source(t, src_connect(t).cursor()); t_d = daily_target(t, cur)
            for day in sorted(set(s_d) | set(t_d)):
                (sn, sa), (tn, ta) = s_d.get(day, (0, 0.0)), t_d.get(day, (0, 0.0))
                ok = sn == tn and abs(sa - ta) < 0.01
                checks.append((f"daily_{day}", ok, sn, tn, f"แถว {sn:,}/{tn:,} · ยอด {sa:,.2f}/{ta:,.2f}"))
        js = [dict(check=n, ok=bool(ok), source=s, target=v, detail=d) for n, ok, s, v, d in checks]
        bad = [c["check"] for c in js if not c["ok"]]
        # เขียนผลลงแถวประวัติของรอบนั้น (แถวเดียวกับที่ 03 สร้าง)
        if rid:
            tc.cursor().execute("UPDATE meta.load_history SET checks_ok = ?, checks_failed = ?, checks = ? "
                                "WHERE run_id = ? AND bu = ? AND tbl = ?", len(js) - len(bad), len(bad),
                                json.dumps(js, ensure_ascii=False, default=str), rid, t.bu, t.name)
        res += [dict(table=t.fq, run_id=rid, **c) for c in js]
        log(f"{t.fq:38} {len(checks) - len(bad)}/{len(checks)} ผ่าน" + (f" · ✗ {', '.join(bad)}" if bad else ""))
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"validate_{time.strftime('%Y%m%d')}.json"
    p.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    bad = [r for r in res if not r["ok"]]
    log(f"{len(res)} checks · ไม่ผ่าน {len(bad)} → {p}")


if __name__ == "__main__":
    main()
