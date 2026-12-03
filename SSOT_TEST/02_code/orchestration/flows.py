# -*- coding: utf-8 -*-
"""
flows.py — งานทั้งหมดที่ Prefect คุม + ตารางเวลา   (เครื่องมืออยู่ใน steps.py ไม่ต้องแก้)

    python flows.py check      ลองระบบ: เช็กสถานะ CRM (อ่านอย่างเดียว)
    python flows.py crm        CRM 1 รอบ     [--from clean|silver|gold|mapping]
    python flows.py ufund      UFUND 1 รอบ   [--quick = ข้ามใบเสนอราคา]
    python flows.py serve      เปิดตัวรันตามเวลา (เปิดหน้าต่างค้างไว้)

เพิ่มงานใหม่:  ① เขียน @flow ในหมวด 2  ② ใส่เวลาในหมวด 3  ③ ปิดหน้าต่าง serve แล้วเปิดใหม่
"""
import argparse
import sys

# ── ฟังก์ชันของ Prefect ─────────────────────────────────────────────
#   @flow(name="...")                  ฟังก์ชันนี้ = งาน 1 ชุด · name = ชื่อในเว็บ · เรียกตรง ๆ = รัน 1 รอบ
#   @task(...)                         ฟังก์ชันนี้ = 1 ขั้น (กล่องแยกในเว็บ มีสถานะ + log) · ใช้ใน steps.py
#   task.with_options(retries=2, retry_delay_seconds=120)   ก๊อป task แล้วเปลี่ยนค่า เช่น ลองใหม่เมื่อล้ม
#   get_run_logger()                   เขียน log ขึ้นเว็บ  .info / .warning / .error
#   flow.to_deployment(name=, schedules=[...], parameters={...})
#                                      งาน + ตารางเวลา + ค่าที่ส่งเข้า flow ทุกรอบ (ไม่ใส่ schedules = กด Run ในเว็บเอง)
#   serve(d1, d2, ...)                 ลงทะเบียน deployment กับ server แล้วรอรันตามเวลา (ปิดหน้าต่าง = หยุด)
#   Cron(expr, timezone=)              ตารางเวลา (prefect.schedules) · ใช้ผ่าน cron() ข้างล่างแทน
from prefect import flow, get_run_logger, serve

# ── ฟังก์ชันของ steps.py (เครื่องมือเรา · ปกติไม่ต้องแก้) ───────────────
#   run(ชื่อ, สคริปต์, *arg, retries=0)  1 ขั้น ต้องผ่าน · ล้ม → ลองใหม่ตาม retries (ห่าง 2 นาที) → ยังล้ม = flow หยุด
#   try_run(ชื่อ, สคริปต์, *arg)          1 ขั้น ล้มได้ ทำต่อ · คืน True = ผ่าน / False = ล้ม
#   code(r"gold\run_gold.py")           → D:\SSOT_TEST\02_code\gold\run_gold.py
#   ufund("elt_ufund_app.py")           → D:\SSOT_TEST\migrate_oper_ufund\elt_ufund_app.py
#   cron("0 1 * * *")                   ตารางเวลา cron เป็นเวลาไทย ("นาที ชั่วโมง วันที่ เดือน วันในสัปดาห์")
#   with crm_lock() as got:             ล็อก pipeline:ssot บน 250 กันรันซ้อน · got=False = มีรอบอื่นรันอยู่ · ออกจาก with ปล่อยล็อกเอง
#   report_start() / report_send(งาน, สถานะ, หมายเหตุ, mail=CRM_MAIL)   อีเมลสรุปผล · mail={"via":"outlook",...} = ส่งผ่าน Outlook เครื่องนี้
#                                                      ไม่ส่ง mail= → Gmail (env MAIL_USER / MAIL_APP_PASSWORD · ผู้รับ PIPELINE_MAIL_TO)
#   alert_send(ชนิด, run_id, ...)       อีเมลเตือน (crashed · stuck · late · failed · test) · ถูกเรียกจาก alert_flow ข้างล่าง
from steps import LAST_FAIL, alert_send, code, crm_lock, cron, report_send, report_start, run, try_run, ufund


# ════════════════════════════════════════════════════════════════════
# 1) สคริปต์ที่ใช้
# ════════════════════════════════════════════════════════════════════

CRM_STEPS = {                                    # เรียงตามลำดับรัน · [สคริปต์, argument...]
    "bronze":  [code(r"bronze\crm\nightly.py")],
    "clean":   [code(r"silver\crm\run_clean.py")],
    "silver":  [code(r"silver\crm\run_silver.py")],
    "gold":    [code(r"gold\run_gold.py")],
    "mapping": [code(r"gold\build_mkt_map.py"), "--apply"],
}
CRM_CHECK = code(r"bronze\crm\step1_check.py")
# what each CRM step does — shown in the result e-mail (source → target · purpose)
CRM_STEP_INFO = {
    "bronze":  ("CRM database (MySQL)", "raw_crm on SSOT server 250",
                "Copies 7 CRM tables. First load in 50,000-row batches, then only new and changed rows (CDC); member_backup_register has no ID column, so it is reloaded in full."),
    "clean":   ("raw_crm (customer_master, members, member_auth)", "silver.crm_*",
                "Standardises names, phone numbers, ID numbers and dates — only rows that arrived since the last run."),
    "silver":  ("silver.v_crm_record", "gold.customer_xref (silver_id)",
                "Finds the same person repeated inside each CRM table and gives them one stable ID."),
    "gold":    ("silver views of every business unit", "gold.customer_xref + gold.customer_master",
                "Matches people across business units and rebuilds the customer master — one row per person."),
    "mapping": ("gold.customer_master + raw_crm.members", "gold.mkt_crm_map",
                "Refreshes the customer-code ↔ CRM-ID mapping table used by the marketing team."),
}
CRM_SUBTITLE = "SSOT nightly pipeline · CRM database → SSOT server 250 (raw → silver → gold)"
# result e-mail: sent through Outlook on this PC as the signed-in company account (no password stored)
# for now only to Sapon · later the team: add "MIS_AWS_Group@comseven.com" to "to"
CRM_MAIL = {"via": "outlook", "from": "Sapon.S@comseven.com", "to": ["Sapon.S@comseven.com"]}
CHECK_INFO = {"step1_check": ("CRM database + raw_crm on server 250", "(read only — nothing written)",
                              "Compares row counts and load state of every CRM table between source and SSOT.")}

UFUND_CLOSED    = ufund(r"collection\elt_collection_closed.py")
UFUND_APP       = ufund("elt_ufund_app.py")
UFUND_PORTFOLIO = ufund(r"portfolio\elt_ufund_portfolio.py")
UFUND_APP_STEPS = [                              # (ชื่อในเว็บ, --step)
    ("ใบสมัคร apps",     "apps"),
    ("ใบสมัคร track",    "track"),
    ("ใบสมัคร small",    "small"),
    ("ใบเสนอราคา quot",  "quot"),                # --quick ข้ามขั้นนี้
    ("build Ufund_App",  "build"),
]


# ════════════════════════════════════════════════════════════════════
# 2) งาน (flow)  ·  run = ต้องผ่าน  ·  try_run = ล้มได้ ทำต่อ
# ════════════════════════════════════════════════════════════════════

@flow(name="crm-check")
def check_flow(notify: bool = False):
    """ลองระบบ: สถานะ CRM แต่ละตาราง (อ่านอย่างเดียว) · notify=True = ส่งอีเมลผลด้วย (ใช้ทดสอบอีเมล)"""
    report_start()
    status = "failed"
    try:
        run("step1_check", CRM_CHECK, "--fast")
        status = "ok"
    finally:
        if notify:
            get_run_logger().info("e-mail: " + report_send("CRM check (test)", status, "Test of the result e-mail · read-only status check of the CRM tables.",
                                                          planned=["step1_check"], info=CHECK_INFO, mail=CRM_MAIL))


@flow(name="crm-nightly")
def crm_flow(start: str = "bronze", notify: bool = True):
    """CRM: bronze → clean → silver → gold → mapping · จบแล้วส่งอีเมลสรุปผล (notify)
    - bronze ล้มบางตาราง → ทำขั้นต่อไปด้วยข้อมูลที่มี แล้วแจ้งล้มตอนจบ
    - ขั้นอื่นล้ม → ลองใหม่ 2 ครั้ง ห่าง 2 นาที (เน็ตหลุด) → ยังล้ม = หยุด"""
    report_start()
    status, note, bronze_ok = "failed", "", True
    try:
        with crm_lock() as got:
            if not got:
                get_run_logger().warning("มี pipeline อีกชุดรันอยู่ (ล็อก pipeline:ssot) → ไม่รันซ้อน")
                status, note = "skipped", "Another run holds the pipeline:ssot lock (e.g. the old Task Scheduler job) — this run did nothing."
                return "locked"

            names = list(CRM_STEPS)
            for name in names[names.index(start):]:
                script, *args = CRM_STEPS[name]
                if name == "bronze":
                    bronze_ok = try_run(name, script, *args)
                else:
                    run(name, script, *args, retries=2)
        status = "ok" if bronze_ok else "partial"
        if not bronze_ok:
            note = "Bronze could not copy some tables. The later steps ran on the data available; the next run resumes where this one stopped."
    finally:
        if notify:                               # sent on success, partial, failure and skip alike — a silent night is the problem we had
            get_run_logger().info("e-mail: " + report_send("CRM", status, note, planned=list(CRM_STEPS), info=CRM_STEP_INFO,
                                                          subtitle=CRM_SUBTITLE, next_run="Every day 01:00 (UTC+7)", mail=CRM_MAIL))

    if not bronze_ok:
        raise RuntimeError("bronze ล้มบางตาราง (ขั้นอื่นทำครบแล้วด้วยข้อมูลที่มี) · ดู log ของขั้น bronze")
    return "done"


@flow(name="ufund-nightly")
def ufund_flow(quick: bool = False):
    """UFUND 3 ชุด ชุดไหนล้ม ชุดอื่นยังทำต่อ · ตารางเดิมใน Public-Zone ไม่หายถ้าล้ม"""
    failed = []

    # ชุด 1: ปิดสัญญา (เฉพาะที่เปลี่ยน)
    if not try_run("collection.closed cdc", UFUND_CLOSED, "--mode", "cdc"):
        failed.append("collection.closed cdc")

    # ชุด 2: ใบสมัคร → Ufund_App  (ขั้นไหนล้ม หยุดชุดนี้ ไม่ build ด้วยข้อมูลครึ่งเดียว)
    for label, step in UFUND_APP_STEPS:
        if quick and step == "quot":
            continue
        if not try_run(label, UFUND_APP, "--step", step):
            failed.append(label)
            break

    # ชุด 3: Ufund_Portfolio
    if not try_run("Ufund_Portfolio", UFUND_PORTFOLIO, "--step", "all"):
        failed.append("Ufund_Portfolio")

    if failed:                                   # English: this text is shown in the alert e-mail (automations.py)
        why = "\n".join(f"- {s}: {(LAST_FAIL.get(s) or '').strip().splitlines()[-1][-220:] if LAST_FAIL.get(s) else 'see its log'}"
                        for s in failed)
        raise RuntimeError(f"{len(failed)} step(s) failed:\n{why}")
    return "done"


@flow(name="pipeline-alert")
def alert_flow(kind: str = "test", run_id: str = "", run_name: str = "", minutes: int = 0):
    """อีเมลเตือน · Automations (automations.py) เรียกงานนี้เองเมื่อ CRM/UFUND crash · ค้าง · ไม่เริ่ม · UFUND ล้ม
    ไม่ต้องตั้งเวลา · ส่งถึงคนเดียวกับอีเมลผล CRM (CRM_MAIL)"""
    get_run_logger().info(f"alert {kind} for run {run_name or run_id or '-'} → e-mail: "
                          + alert_send(kind, run_id, run_name, minutes, mail=CRM_MAIL))


# ── แม่แบบงานใหม่ (ลบ # ออกแล้วแก้) ────────────────────────────────
# @flow(name="myjob-daily")
# def myjob_flow():
#     run("ขั้น 1", code(r"โฟลเดอร์\สคริปต์1.py"))
#     run("ขั้น 2", code(r"โฟลเดอร์\สคริปต์2.py"), "--mode", "x", retries=2)
#     try_run("ขั้น 3 (ล้มได้)", code(r"โฟลเดอร์\สคริปต์3.py"))


# ════════════════════════════════════════════════════════════════════
# 3) ตารางเวลา  ·  cron = "นาที ชั่วโมง วันที่ เดือน วันในสัปดาห์" (เวลาไทย)
# ════════════════════════════════════════════════════════════════════

def serve_all():
    """เปิดตัวรันตามเวลา · ต้องเปิดหน้าต่างนี้ค้างไว้ (ปิด = หยุดรันตามเวลา)"""
    serve(
        crm_flow.to_deployment(name="crm-0100",     schedules=[cron("0 1 * * *")]),   # ทุกวัน 01:00
        ufund_flow.to_deployment(name="ufund-0200", schedules=[cron("0 2 * * *")]),   # ทุกวัน 02:00
        check_flow.to_deployment(name="crm-check"),                                   # ไม่ตั้งเวลา · กด Run ในเว็บ
        ufund_flow.to_deployment(name="ufund-quick", parameters={"quick": True}),     # ไม่ตั้งเวลา · UFUND ข้ามใบเสนอราคา
        alert_flow.to_deployment(name="alert-mail"),                                  # ไม่ตั้งเวลา · Automations เรียกเอง (automations.py)
        # myjob_flow.to_deployment(name="myjob-0700", schedules=[cron("0 7 * * *")]),
    )


# ════════════════════════════════════════════════════════════════════
# คำสั่งจาก console
# ════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Prefect · CRM + UFUND")
    ap.add_argument("what", choices=["check", "crm", "ufund", "alert", "serve"])
    ap.add_argument("--kind", default="test", help="alert: test | crashed | stuck | late | failed")
    ap.add_argument("--from", dest="start", default="bronze", choices=list(CRM_STEPS))
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--mail", action="store_true", help="check: ส่งอีเมลผลด้วย (ทดสอบอีเมล)")
    ap.add_argument("--no-mail", action="store_true", help="crm: ไม่ส่งอีเมล")
    a = ap.parse_args()

    if a.what == "check":
        check_flow(notify=a.mail)
    elif a.what == "crm":
        crm_flow(start=a.start, notify=not a.no_mail)
    elif a.what == "ufund":
        ufund_flow(quick=a.quick)
    elif a.what == "alert":
        alert_flow(kind=a.kind)
    else:
        serve_all()
