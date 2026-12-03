# -*- coding: utf-8 -*-
"""
สัญญา UFUND (ITOS) + วันชำระล่าสุด → [Public-Zone].collection.closed บนเครื่อง 250
1 แถวต่อ 1 สัญญา (cont_code = primary key) · ทุกสถานะ (ACT / CLS / TEM)

วิธีใช้:
    python elt_collection_closed.py --mode full    โหลดใหม่ทั้งตาราง (ตารางพัก → ตรวจ → สลับชื่อ · ระหว่างโหลดตารางเดิมยังอ่านได้)
    python elt_collection_closed.py --mode cdc     เฉพาะแถวที่เปลี่ยนตั้งแต่รอบก่อน (ย้อน 1 วันกันตกหล่น) + ลบสัญญาที่หายจากต้นทาง
    python elt_collection_closed.py                = cdc · ถ้ายังไม่เคยโหลด / ไม่มีตาราง จะทำ full ให้เอง

CDC: แถวที่ R_CONTRACT.UPDATE_DATE / CREATE_DATE หรือ Installment.Ins_UpdateDate / Ins_CreateDate / Ins_LastPaidDate
     ตั้งแต่ (รอบก่อน − 1 วัน) → MERGE ตาม cont_code (อัปเดตเฉพาะแถวที่ค่าเปลี่ยนจริง)
     ใส่ Ins_LastPaidDate ในเงื่อนไขด้วย เพราะ Ins_UpdateDate ไม่ขยับทุกครั้งที่มีการชำระ (เช็ก 30 พ.ย. 2026: 9,653 แถว)
     ลบ: ดึง cont_code ทั้งหมด (คอลัมน์เดียว) มาเทียบ · ถ้าได้น้อยกว่า 90% ของตาราง ไม่ลบ (กันต้นทางตอบไม่ครบ)
data_date = วันที่ของข้อมูล (เวลาไทย) · หลัง cdc สำเร็จ ทุกแถว = วันนั้น (ทั้งตารางเป็นข้อมูล ณ วันนั้น)
เวลา: นาฬิกาเครื่อง ITOS เป็น UTC แต่คอลัมน์วันที่ในตารางเป็นเวลาไทย → ใช้ DATEADD(hour, 7, GETUTCDATE()) แทน GETDATE()

ต้นทาง: เครื่อง K2 (profile k2) ผ่าน linked server ILOAN_DATASOURCE อ่านอย่างเดียว · สถานะ meta.load_state / meta.load_history (bu = itos)
⚠ Cus_name = ชื่อ-นามสกุลลูกค้า (ข้อมูลส่วนบุคคล) · ถัง Public-Zone ผ่าน MCP ไม่ mask
"""
import argparse
import datetime as dt
import os
import socket
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE)]                       # migrate_oper_ufund (elt_ufund_app → 02_code)
sys.stdout.reconfigure(encoding="utf-8")

from elt_ufund_app import D, DB, RAW, copy, k2, oq  # noqa: E402
from ssot.layer_common import log, new_run_id, start_log, target_connect  # noqa: E402

SCHEMA = "collection"
TABLE = "closed"
TGT = f"{DB}.{SCHEMA}.[{TABLE}]"
LOAD = f"{DB}.{SCHEMA}.[{TABLE}_load]"
CHG = f"{RAW}.collection_closed_chg"                         # ตารางพักบนฐาน _db1_ (schema ของเรา)
KEYS = f"{RAW}.collection_closed_keys"
BU, TBL = "itos", "collection_closed"
OVERLAP = dt.timedelta(days=1)
NOW_TH = "DATEADD(hour, 7, GETUTCDATE())"                    # เวลาไทย (นาฬิกา ITOS เป็น UTC)

COLS = """
    data_date        date          NULL,
    cont_code        varchar(50)   COLLATE Thai_CS_AI NOT NULL,
    Cus_name         nvarchar(401) NULL,
    contract_date    date          NULL,
    status           varchar(50)   COLLATE Thai_CS_AI NULL,
    Ins_LastPaidDate datetime      NULL"""
NAMES = ["data_date", "cont_code", "Cus_name", "contract_date", "status", "Ins_LastPaidDate"]

SELECT = f"""select cast({NOW_TH} as date) as data_date,
       c.CONT_CODE as cont_code,
       concat(cast(c.FIRST_NAME as nvarchar(200)), N' ', cast(c.LAST_NAME as nvarchar(200))) as Cus_name,
       c.CONTRACT_DATE as contract_date,
       c.STATUS as status,
       i.Ins_LastPaidDate as Ins_LastPaidDate
from {D}[R_CONTRACT] c
left join {D}[CASH_RECEIVE_Installment] i on i.Ins_ContractCode = c.CONT_CODE"""


def changed_since(since):
    s = since.strftime("%Y-%m-%d %H:%M:%S")
    return (SELECT + f"""
where c.UPDATE_DATE >= '{s}' or c.CREATE_DATE >= '{s}'
   or i.Ins_UpdateDate >= '{s}' or i.Ins_CreateDate >= '{s}' or i.Ins_LastPaidDate >= '{s}'""")


def itos_now(kc):
    return kc.cursor().execute(oq(f"select {NOW_TH} as t")).fetchone()[0]


# ---------- สถานะ ----------

def get_watermark(tc):
    """watermark ของรอบล่าสุดที่สำเร็จ (รอบที่พังไม่แตะค่านี้)"""
    r = tc.cursor().execute("SELECT watermark FROM meta.load_state WHERE bu = ? AND tbl = ?", BU, TBL).fetchone()
    return dt.datetime.fromisoformat(r[0]) if r and r[0] else None


def save_state(tc, mode, status, run_id, rows, watermark=None):
    cur = tc.cursor()
    if cur.execute("SELECT 1 FROM meta.load_state WHERE bu = ? AND tbl = ?", BU, TBL).fetchone() is None:
        cur.execute("INSERT INTO meta.load_state (bu, tbl, mode, status, stage) VALUES (?, ?, ?, 'running', 'public')", BU, TBL, mode)
    sets, args = "mode = ?, status = ?, run_id = ?, rows_loaded = ?, updated_at = SYSDATETIME()", [mode, status, run_id, rows]
    if watermark is not None:
        sets += ", watermark = ?"
        args.append(watermark.isoformat(timespec="seconds"))
    if status == "done":
        sets += ", last_ok_at = SYSDATETIME()"
    cur.execute(f"UPDATE meta.load_state SET {sets} WHERE bu = ? AND tbl = ?", *args, BU, TBL)
    tc.commit()


def history(tc, run_id, mode, status, since=None, rows=0, watermark=None, error=None):
    cur = tc.cursor()
    if status == "running":
        cur.execute("INSERT INTO meta.load_history (run_id, bu, tbl, mode, status, since, host) VALUES (?, ?, ?, ?, 'running', ?, ?)",
                    run_id, BU, TBL, mode, since, socket.gethostname()[:64])
    else:
        cur.execute("UPDATE meta.load_history SET status = ?, ended_at = SYSDATETIME(), rows_loaded = ?, watermark = ?, error = ? "
                    "WHERE run_id = ? AND bu = ? AND tbl = ?",
                    status, rows, watermark.isoformat(timespec="seconds") if watermark else None,
                    (error or "")[:2000] or None, run_id, BU, TBL)
    tc.commit()


# ---------- โหลด ----------

def full(kc, tc):
    """โหลดทั้งตารางลง closed_load → เช็ก → สลับชื่อเป็น closed"""
    wm = itos_now(kc)
    cur = tc.cursor()
    cur.execute(f"IF NOT EXISTS (SELECT 1 FROM {DB}.sys.schemas WHERE name = '{SCHEMA}') "
                f"EXEC {DB}.sys.sp_executesql N'CREATE SCHEMA {SCHEMA}'")
    cur.execute(f"IF OBJECT_ID('{DB}.{SCHEMA}.{TABLE}_load') IS NOT NULL DROP TABLE {LOAD}")
    cur.execute(f"CREATE TABLE {LOAD} ({COLS},\n    CONSTRAINT [PK_{TABLE}_{int(time.time())}] PRIMARY KEY (cont_code))")
    tc.commit()
    count = lambda: kc.cursor().execute(oq(f"select count(*) as n from {D}[R_CONTRACT]")).fetchone()[0]
    before = count()
    n, sec = copy(kc, tc, SELECT, LOAD, create=False, say="full")
    after = count()                                           # ระหว่างโหลด (~2 นาที) มีสัญญาใหม่เข้ามาได้
    if not before <= n <= after:
        raise RuntimeError(f"จำนวนแถวไม่ตรง: โหลดได้ {n:,} · R_CONTRACT ก่อน {before:,} / หลัง {after:,} — ไม่สลับตาราง (ตารางเดิมยังอยู่)")
    src_n = f"{before:,}–{after:,}" if after != before else f"{before:,}"
    cur.execute(f"IF OBJECT_ID('{DB}.{SCHEMA}.{TABLE}') IS NOT NULL EXEC {DB}.sys.sp_rename N'{SCHEMA}.{TABLE}', N'{TABLE}_old'")
    cur.execute(f"EXEC {DB}.sys.sp_rename N'{SCHEMA}.{TABLE}_load', N'{TABLE}'")
    cur.execute(f"IF OBJECT_ID('{DB}.{SCHEMA}.{TABLE}_old') IS NOT NULL DROP TABLE {DB}.{SCHEMA}.[{TABLE}_old]")
    tc.commit()
    log(f"full: {n:,} แถว · {sec:.0f}s · R_CONTRACT {src_n}")
    return n, wm


def cdc(kc, tc, last_wm):
    wm = itos_now(kc)
    since = last_wm - OVERLAP
    cur = tc.cursor()
    cur.execute(f"IF OBJECT_ID('{CHG}') IS NOT NULL DROP TABLE {CHG}")
    cur.execute(f"CREATE TABLE {CHG} ({COLS})")
    tc.commit()
    n, sec = copy(kc, tc, changed_since(since), CHG, create=False)
    log(f"cdc: แถวที่เปลี่ยนตั้งแต่ {since:%Y-%m-%d %H:%M} = {n:,} · {sec:.0f}s")

    set_cols = [c for c in NAMES if c != "cont_code"]
    cmp = [c for c in set_cols if c != "data_date"]
    cur.execute(f"""
MERGE {TGT} AS t
USING (SELECT * FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY cont_code ORDER BY Ins_LastPaidDate DESC) AS rn FROM {CHG}) x WHERE rn = 1) AS s
   ON t.cont_code = s.cont_code
WHEN MATCHED AND EXISTS (SELECT {', '.join('s.' + c for c in cmp)} EXCEPT SELECT {', '.join('t.' + c for c in cmp)})
    THEN UPDATE SET {', '.join(f't.{c} = s.{c}' for c in set_cols)}
WHEN NOT MATCHED BY TARGET
    THEN INSERT ({', '.join(NAMES)}) VALUES ({', '.join('s.' + c for c in NAMES)})
OUTPUT $action;""")
    acts = [r[0] for r in cur.fetchall()]
    upd, ins = acts.count("UPDATE"), acts.count("INSERT")
    tc.commit()

    # ลบสัญญาที่ไม่มีแล้วที่ต้นทาง
    cur.execute(f"IF OBJECT_ID('{KEYS}') IS NOT NULL DROP TABLE {KEYS}")
    cur.execute(f"CREATE TABLE {KEYS} (cont_code varchar(50) COLLATE Thai_CS_AI NOT NULL)")
    tc.commit()
    nk, _ = copy(kc, tc, f"select c.CONT_CODE as cont_code from {D}[R_CONTRACT] c", KEYS, create=False)
    tgt_n = cur.execute(f"SELECT COUNT(*) FROM {TGT}").fetchone()[0]
    dele = 0
    if nk >= 0.9 * tgt_n:
        cur.execute(f"DELETE t FROM {TGT} t WHERE NOT EXISTS (SELECT 1 FROM {KEYS} k WHERE k.cont_code = t.cont_code)")
        dele = cur.rowcount
    else:
        log(f"⚠ ได้ cont_code จากต้นทาง {nk:,} < 90% ของตาราง {tgt_n:,} → ไม่ลบ")
    today = wm.date()
    cur.execute(f"UPDATE {TGT} SET data_date = ? WHERE data_date IS NULL OR data_date <> ?", today, today)
    tc.commit()
    total = cur.execute(f"SELECT COUNT(*) FROM {TGT}").fetchone()[0]
    for t in (CHG, KEYS):
        cur.execute(f"DROP TABLE {t}")
    tc.commit()
    log(f"cdc: อัปเดต {upd:,} · เพิ่ม {ins:,} · ลบ {dele:,} · ทั้งตาราง {total:,} · data_date = {today}")
    return upd + ins + dele, wm


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["full", "cdc"], default="cdc")
    o = ap.parse_args()
    start_log(HERE, f"collection_closed_{o.mode}")
    tc = target_connect()
    got = tc.cursor().execute("DECLARE @r int; EXEC @r = sp_getapplock @Resource = 'elt:collection_closed', @LockMode = 'Exclusive', "
                              "@LockOwner = 'Session', @LockTimeout = 0; SELECT @r").fetchone()[0]
    if got < 0:
        log("มีอีกชุดรันอยู่ (ล็อก elt:collection_closed) → ไม่รันซ้อน")
        return 0
    kc = k2(600)
    last_wm = get_watermark(tc)
    exists = tc.cursor().execute(f"SELECT OBJECT_ID('{DB}.{SCHEMA}.{TABLE}')").fetchone()[0] is not None
    mode = o.mode if (o.mode == "full" or (last_wm and exists)) else "full"
    if mode != o.mode:
        log("ยังไม่เคยโหลดสำเร็จ / ไม่มีตาราง → ทำ full")
    run_id = new_run_id()
    t0 = time.time()
    history(tc, run_id, mode, "running", since=None if mode == "full" else (last_wm - OVERLAP).isoformat(timespec="seconds"))
    save_state(tc, mode, "running", run_id, 0)
    try:
        rows, wm = full(kc, tc) if mode == "full" else cdc(kc, tc, last_wm)
    except Exception as e:
        tc.rollback()
        log(f"พัง: {e}")
        history(tc, run_id, mode, "failed", error=str(e))
        save_state(tc, mode, "failed", run_id, 0)
        return 1
    history(tc, run_id, mode, "done", rows=rows, watermark=wm)
    save_state(tc, mode, "done", run_id, rows, watermark=wm)
    log(f"เสร็จ ({mode}) · {time.time() - t0:.0f}s · watermark {wm:%Y-%m-%d %H:%M:%S} (เวลาไทย)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
