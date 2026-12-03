# -*- coding: utf-8 -*-
"""
รอบอัปเดตข้อมูล CRM ทั้งหมด (Task Scheduler "SSOT pipeline crm" เรียกไฟล์นี้ทุกคืน 01:00)

ขั้นตอน:
    bronze   02_code/bronze/crm/nightly.py      ดึงข้อมูลใหม่จาก CRM -> raw_crm
    clean    run_clean.py                       raw_crm -> silver.crm_<ตาราง>
    silver   run_silver.py                      หาคนซ้ำในตาราง -> silver_id
    gold     02_code/gold/run_gold.py           หาคนซ้ำข้ามตาราง -> gold.customer_master
    mapping  02_code/gold/build_mkt_map.py      gold.mkt_crm_map ให้ทีม MKT

วิธีใช้:
    python pipeline.py                  ครบทุกขั้น
    python pipeline.py --from clean     เริ่มจากขั้น clean (ข้าม bronze)
    python pipeline.py --from gold      เริ่มจากขั้น gold

ถ้า bronze ล้มบางตาราง: ทำขั้นต่อไปด้วยข้อมูลที่มี แล้วจบด้วย exit code 1
ถ้าขั้นอื่นล้ม: หยุดทันที เพราะขั้นต่อไปต้องใช้ผลของขั้นก่อน
log ของแต่ละขั้นอยู่ในโฟลเดอร์ logs ของขั้นนั้น
"""
import argparse
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CODE_DIR = os.path.dirname(os.path.dirname(HERE))  # 02_code

STEPS = [
    ("bronze", [os.path.join(CODE_DIR, "bronze", "crm", "nightly.py")]),
    ("clean", [os.path.join(HERE, "run_clean.py")]),
    ("silver", [os.path.join(HERE, "run_silver.py")]),
    ("gold", [os.path.join(CODE_DIR, "gold", "run_gold.py")]),
    ("mapping", [os.path.join(CODE_DIR, "gold", "build_mkt_map.py"), "--apply"]),
]
STEP_NAMES = [name for name, _ in STEPS]


def get_pipeline_lock():
    """ล็อกบนเครื่อง 250 กันรันสองชุดพร้อมกัน

    คืน connection ที่ต้องเปิดค้างไว้จนจบ (โปรแกรมปิด ล็อกหลุดเอง)
    คืน None ถ้ามีอีกชุดกำลังรันอยู่
    """
    sys.path.insert(0, CODE_DIR)
    import pyodbc
    pyodbc.pooling = False
    from ssot.layer_common import target_connect

    conn = target_connect()
    result = conn.cursor().execute(
        "DECLARE @r int; EXEC @r = sp_getapplock @Resource = 'pipeline:ssot', @LockMode = 'Exclusive', "
        "@LockOwner = 'Session', @LockTimeout = 0; SELECT @r"
    ).fetchone()[0]
    if result >= 0:
        return conn
    return None


def run_step(name, cmd):
    """รัน 1 ขั้นเป็นโปรแกรมแยก คืน exit code"""
    t0 = time.time()
    print(f"\n===== {name} · {time.strftime('%Y-%m-%d %H:%M:%S')} =====", flush=True)
    exit_code = subprocess.call([sys.executable, *cmd], cwd=os.path.dirname(cmd[0]))
    result = "สำเร็จ" if exit_code == 0 else f"ล้ม (exit {exit_code})"
    print(f"===== {name}: {result} · {time.time() - t0:.0f}s", flush=True)
    return exit_code


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--from", dest="start", choices=STEP_NAMES, default="bronze")
    args = parser.parse_args()

    lock = get_pipeline_lock()  # noqa: F841  ต้องเก็บไว้ในตัวแปรจนจบ ไม่งั้นล็อกหลุด
    if lock is None:
        print("มี pipeline อีกชุดรันอยู่ (ล็อก pipeline:ssot บน 250) → ไม่รันซ้อน", flush=True)
        sys.exit(0)

    first_step = STEP_NAMES.index(args.start)
    bronze_error = 0
    for name, cmd in STEPS[first_step:]:
        exit_code = run_step(name, cmd)
        if exit_code == 0:
            continue
        if name == "bronze":
            bronze_error = exit_code  # ดึงบางตารางไม่สำเร็จ ทำขั้นต่อไปด้วยข้อมูลที่มี
            continue
        sys.exit(exit_code)
    sys.exit(bronze_error)


if __name__ == "__main__":
    main()
