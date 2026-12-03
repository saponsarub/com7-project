# -*- coding: utf-8 -*-
"""
อัปเดตข้อมูล UFUND บนเครื่อง 250 ทั้ง 2 ตารางในคำสั่งเดียว
    [Public-Zone].Operation.Ufund_App        ใบสมัคร (elt_ufund_app.py)
    [Public-Zone].Operation.Ufund_Portfolio  สัญญา (portfolio/elt_ufund_portfolio.py)

วิธีใช้:
    python pipeline_ufund.py                ครบทุกขั้น                              ประมาณ 2 ชม. 15 นาที
    python pipeline_ufund.py --quick        ไม่ดึงใบเสนอราคาใหม่ (ใช้ชุดล่าสุดที่มี)   ประมาณ 50 นาที
    python pipeline_ufund.py --only app     เฉพาะ Ufund_App (--only portfolio = เฉพาะ Ufund_Portfolio)
    python pipeline_ufund.py --dry-run      แสดงขั้นตอนอย่างเดียว ไม่รันจริง
    python pipeline_ufund.py --no-mail      ไม่ส่งอีเมลสรุป

ขั้นตอน (เวลาโดยประมาณ):
    1. ใบสมัคร apps + track + small                 8 นาที
    2. ใบเสนอราคา quot (--quick จะข้าม)              81 นาที
    3. สร้าง Ufund_App                               20 วินาที
    4. Ufund_Portfolio ดึงข้อมูล + สร้างตาราง         42 นาที

หมายเหตุ:
- แต่ละตารางสร้างในตารางพักก่อน ตรวจผ่านแล้วค่อยสลับ ถ้าล้มกลางทาง ตารางเดิมยังใช้ได้
- ฝั่งใบสมัครล้ม จะไม่สร้าง Ufund_App แต่ยังทำ Portfolio ต่อ (สองตารางไม่เกี่ยวกัน)
- กันรันซ้อนด้วยไฟล์ _out/pipeline.lock (ถ้าเครื่องดับกลางทาง ให้ลบไฟล์นี้ก่อนรันใหม่)
- อีเมลสรุปมีแค่สถานะและตัวเลข ไม่มีข้อมูลลูกค้า (ส่งผ่าน Outlook บนเครื่องนี้)
"""
import argparse
import datetime as dt
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "_out")
sys.path[:0] = [os.path.join(os.path.dirname(HERE), "02_code")]
sys.stdout.reconfigure(encoding="utf-8")

from ssot.layer_common import log, start_log, target_connect  # noqa: E402

LOCK = os.path.join(OUT, "pipeline.lock")
MAIL = os.path.join(OUT, "mail_pipeline.txt")
APP = os.path.join(HERE, "elt_ufund_app.py")
PF = os.path.join(HERE, "portfolio", "elt_ufund_portfolio.py")
TB = "[Public-Zone].Operation"


def plan(args):
    """รายการขั้นที่จะรัน: [(กลุ่ม, ชื่อขั้น, คำสั่ง)]"""
    steps = []
    if args.only in ("all", "app"):
        for step in ("apps", "track", "small"):
            steps.append(("app", f"ใบสมัคร {step}", [APP, "--step", step]))
        if not args.quick:
            steps.append(("app", "ใบเสนอราคา quot", [APP, "--step", "quot"]))
        steps.append(("app", "build Ufund_App", [APP, "--step", "build"]))
    if args.only in ("all", "portfolio"):
        steps.append(("pf", "Ufund_Portfolio raw + build", [PF, "--step", "all"]))
    return steps


def run(cmd):
    """รัน 1 ขั้นเป็นโปรแกรมแยก ส่งข้อความต่อเข้า log ของ pipeline
    คืน (สำเร็จหรือไม่, 8 บรรทัดสุดท้าย)"""
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1")
    proc = subprocess.Popen([sys.executable, "-u", *cmd], cwd=HERE, env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    last_lines = []
    for line in proc.stdout:
        line = line.rstrip()
        if not line:
            continue
        if line[:4].isdigit():
            log("   │ " + line[20:])  # ตัดเวลาที่ขั้นย่อยพิมพ์ไว้ออก (log ใส่ให้อยู่แล้ว)
        else:
            log("   │ " + line)
        last_lines = (last_lines + [line])[-8:]
    return proc.wait() == 0, last_lines


def summary():
    """ตัวเลขจากตารางจริงหลังรัน (ไม่มีข้อมูลลูกค้า)"""
    cur = target_connect().cursor()
    lines = []
    try:
        r = cur.execute(f"SELECT COUNT_BIG(*), COUNT_BIG(DISTINCT application_id), COUNT_BIG(product_series), "
                        f"COUNT_BIG(application_branch_name), MAX(loaded_at) FROM {TB}.Ufund_App").fetchone()
        lines.append(f"Ufund_App: {r[0]:,} ใบ (ไม่ซ้ำ {r[1]:,}) · มีรุ่น {r[2]:,} · มีชื่อสาขา {r[3]:,} · build {r[4]:%d/%m/%Y %H:%M}")
    except Exception as e:  # noqa: BLE001
        lines.append(f"Ufund_App: อ่านไม่ได้ ({str(e)[:120]})")
    try:
        r = cur.execute(f"SELECT COUNT_BIG(*), COUNT_BIG(DISTINCT contract_id), MAX(as_of_date), MAX(loaded_at), "
                        f"SUM(remaining_outstanding) FROM {TB}.Ufund_Portfolio").fetchone()
        remaining_m = float(r[4] or 0) / 1e6
        lines.append(f"Ufund_Portfolio: {r[0]:,} สัญญา (ไม่ซ้ำ {r[1]:,}) · ยอดคงเหลือ {remaining_m:,.0f} ล้านบาท"
                     f" · ณ {r[2]:%d/%m/%Y} · build {r[3]:%d/%m/%Y %H:%M}")
        status_counts = cur.execute(f"SELECT contract_status_desc, COUNT_BIG(*) FROM {TB}.Ufund_Portfolio "
                                    f"GROUP BY contract_status_desc ORDER BY 2 DESC").fetchall()
        lines.append("   สถานะ: " + " · ".join(f"{s} {n:,}" for s, n in status_counts))
    except Exception as e:  # noqa: BLE001
        lines.append(f"Ufund_Portfolio: อ่านไม่ได้ ({str(e)[:120]})")
    return lines


def mail(ok, results, numbers, logfile, started):
    """ส่งอีเมลสรุปผ่าน Outlook (send_mail.ps1)"""
    subject = "[UFUND] อัปเดตเสร็จ" if ok else "[UFUND] อัปเดตมีปัญหา ต้องดู"
    minutes = (time.time() - started) / 60
    body = [subject, f"รอบ {dt.datetime.fromtimestamp(started):%d/%m/%Y %H:%M} · ใช้เวลา {minutes:.0f} นาที", "", "== ขั้นตอน =="]
    for name, status, sec, last_lines in results:
        body.append(f"{status} {name} · {sec / 60:.1f} นาที")
        if status == "ล้ม":
            body += ["      " + line for line in last_lines[-4:]]
    body += ["", "== ตาราง (เครื่อง 192.168.43.250,18963 · ฐาน Public-Zone) =="] + numbers
    body += ["", f"log: {logfile}", "ส่งจาก pipeline_ufund.py · D:\\SSOT_TEST\\migrate_oper_ufund"]
    with open(MAIL, "w", encoding="utf-8") as f:
        f.write("\n".join(body) + "\n")

    result = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                             os.path.join(HERE, "send_mail.ps1"), "-MailFile", MAIL], capture_output=True, text=True)
    if result.returncode == 0:
        log("อีเมล: ส่งแล้ว")
    else:
        log(f"อีเมล: ส่งไม่ได้ ({(result.stderr or result.stdout).strip()[:150]})")


def main():
    parser = argparse.ArgumentParser(description="อัปเดต Ufund_App + Ufund_Portfolio บนเครื่อง 250")
    parser.add_argument("--only", choices=["all", "app", "portfolio"], default="all")
    parser.add_argument("--quick", action="store_true", help="ไม่ดึงใบเสนอราคาใหม่")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--no-mail", action="store_true")
    args = parser.parse_args()
    steps = plan(args)

    if args.dry_run:
        for i, (_, name, cmd) in enumerate(steps, 1):
            print(f"{i}. {name:<28} python {os.path.relpath(cmd[0], HERE)} {' '.join(cmd[1:])}")
        return

    os.makedirs(OUT, exist_ok=True)
    if os.path.exists(LOCK):
        raise SystemExit(f"มีรอบอื่นรันอยู่ (หรือค้างจากรอบก่อน): {LOCK} — ถ้าแน่ใจว่าไม่มีรอบไหนรัน ให้ลบไฟล์นี้แล้วรันใหม่")
    with open(LOCK, "w", encoding="utf-8") as f:
        f.write(f"pid {os.getpid()} · เริ่ม {dt.datetime.now():%Y-%m-%d %H:%M:%S}\n")

    logfile = start_log(OUT, "pipeline")
    started = time.time()
    results = []
    failed_groups = set()
    try:
        quick_note = " · quick (ข้ามใบเสนอราคา)" if args.quick else ""
        log(f"เริ่ม pipeline UFUND · {len(steps)} ขั้น · only={args.only}{quick_note}")

        for group, name, cmd in steps:
            if group in failed_groups:
                log(f"ข้าม {name} (ขั้นก่อนหน้าในกลุ่มเดียวกันล้ม ตารางเดิมยังอยู่)")
                results.append((name, "ข้าม", 0, []))
                continue
            log(f"เริ่ม {name}")
            t0 = time.time()
            ok, last_lines = run(cmd)
            sec = time.time() - t0
            status = "สำเร็จ" if ok else "ล้ม"
            log(f"{status} {name} · {sec / 60:.1f} นาที")
            results.append((name, status, sec, last_lines))
            if not ok:
                failed_groups.add(group)

        numbers = summary()
        for line in numbers:
            log(line)
        all_ok = not failed_groups
        result_text = "สำเร็จทุกขั้น" if all_ok else "มีขั้นล้ม"
        log(f"จบ pipeline · {result_text} · {(time.time() - started) / 60:.0f} นาที")
        if not args.no_mail:
            mail(all_ok, results, numbers, logfile, started)
    finally:
        os.remove(LOCK)

    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
