# -*- coding: utf-8 -*-
"""
รอบกลางคืนของ SSOT ทุก BU — แต่ละ BU จบใน silver ก่อน แล้ว gold รวมเป็น customer_master ตารางเดียว

    python pipeline.py                     ทุก BU ทุกขั้น
    python pipeline.py --bu crm            เฉพาะ BU นั้น (+ gold + mapping)
    python pipeline.py --from gold         เริ่มจาก gold (ข้าม bronze / silver ทุก BU)
    python pipeline.py --skip-bronze       ไม่ดึงต้นทาง (ใช้ raw ที่มี)

  ┌ BU (ทำทีละ BU)                                         ┐
  │  bronze   02_code\\bronze\\<bu>\\nightly.py               │  CDC (แถวใหม่ + แถวที่แก้) ทุก BU
  │  clean    02_code\\silver\\<bu>\\run_clean.py             │  raw_<bu> → silver.<bu>_<ตาราง>
  │  silver   02_code\\silver\\<bu>\\run_silver.py            │  ซ้ำภายในตาราง → gold.customer_xref.silver_id
  └────────────────────────────────────────────────────────┘
     gold     02_code\\gold\\run_gold.py                       ซ้ำข้ามตาราง + ข้าม BU → master_id + gold.customer_master (ตารางเดียว)
     mapping  02_code\\gold\\build_mkt_map.py --apply          gold.mkt_crm_map ให้ทีม MKT

พังแล้วทำยังไง
  bronze พัง        → ทำ clean / silver ต่อด้วยข้อมูลที่มี (จบด้วย exit 1)
  clean/silver พัง  → ข้ามขั้นที่เหลือของ BU นั้น · BU อื่นทำต่อ · gold ใช้ silver ล่าสุดของ BU นั้น (จบด้วย exit 1)
  gold พัง          → หยุด (mapping ต้องใช้ผล gold)
กันรันซ้อน: ล็อก pipeline:ssot บน 250 (ชุดที่สองออกเอง) · ใช้ล็อกเดียวกับ silver\\crm\\pipeline.py
log ของแต่ละขั้นอยู่ใน logs\\ ของขั้นนั้น · สถานะ meta.load_history
"""
import argparse
import os
import subprocess
import sys
import time

CODE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, CODE)
BUS = ["crm", "gicore"]                                        # BU ใหม่: เพิ่มที่นี่ + bronze\<bu> + silver\<bu> + gold\run_gold.BUS
BU_STEPS = [("bronze", ["bronze", "{bu}", "nightly.py"]),
            ("clean", ["silver", "{bu}", "run_clean.py"]),
            ("silver", ["silver", "{bu}", "run_silver.py"])]
TAIL = [("gold", [os.path.join(CODE, "gold", "run_gold.py")]),
        ("mapping", [os.path.join(CODE, "gold", "build_mkt_map.py"), "--apply"])]
ORDER = ["bronze", "clean", "silver", "gold", "mapping"]


def pipeline_lock():
    """กันรันซ้อน · ล็อกระดับ session บน 250 (process ตาย = ล็อกหลุดเอง) · None = มีอีกชุดรันอยู่"""
    import pyodbc
    pyodbc.pooling = False
    from ssot.layer_common import target_connect
    tc = target_connect()
    rc = tc.cursor().execute("DECLARE @r int; EXEC @r = sp_getapplock @Resource = 'pipeline:ssot', @LockMode = 'Exclusive', "
                             "@LockOwner = 'Session', @LockTimeout = 0; SELECT @r").fetchone()[0]
    return tc if rc >= 0 else None


def run(name, cmd):
    t0 = time.time()
    print(f"\n===== {name} · {time.strftime('%Y-%m-%d %H:%M:%S')} =====", flush=True)
    rc = subprocess.call([sys.executable, *cmd], cwd=os.path.dirname(cmd[0]))
    print(f"===== {name}: {'✓' if rc == 0 else f'พัง (exit {rc})'} · {time.time() - t0:.0f}s", flush=True)
    return rc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bu", choices=BUS)
    ap.add_argument("--from", dest="start", choices=ORDER, default="bronze")
    ap.add_argument("--skip-bronze", action="store_true")
    o = ap.parse_args()
    lock = pipeline_lock()                                        # noqa: F841 — เปิดค้างไว้จนจบ
    if lock is None:
        print("มี pipeline อีกชุดรันอยู่ (ล็อก pipeline:ssot บน 250) → ไม่รันซ้อน", flush=True)
        sys.exit(0)
    first = ORDER.index(o.start)
    warn = 0
    for bu in ([o.bu] if o.bu else BUS):
        for step, parts in BU_STEPS:
            if ORDER.index(step) < first or (step == "bronze" and o.skip_bronze):
                continue
            rc = run(f"{bu} {step}", [os.path.join(CODE, *[p.format(bu=bu) for p in parts])])
            if rc != 0:
                warn = rc
                if step != "bronze":                              # clean/silver พัง → ข้ามขั้นที่เหลือของ BU นี้
                    break
    for step, cmd in TAIL:
        if ORDER.index(step) < first:
            continue
        rc = run(step, cmd)
        if rc != 0:
            sys.exit(rc)
    sys.exit(warn)


if __name__ == "__main__":
    main()
