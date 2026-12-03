# -*- coding: utf-8 -*-
"""เช็กเครื่องก่อนตั้งรอบ ingest (ใช้ได้ทั้ง notebook และเครื่อง 250) — อ่านอย่างเดียว ไม่เขียนอะไร

    python preflight.py              เช็ก CRM + ปลายทาง
    python preflight.py --bu crm k2  เช็กหลาย BU

ตรวจ: เวอร์ชัน Python · library · ODBC driver · env (บอกแค่ชื่อที่ขาด ไม่พิมพ์ค่า) · เปิด port ได้ไหม · login ได้ไหม · สิทธิ์เขียน schema ของเรา
"""
import argparse
import importlib
import socket
import sys
import time

ok_all = True


def check(name, fn):
    global ok_all
    t0 = time.time()
    try:
        msg = fn() or ""
        print(f"  ✓ {name:34} {msg}  ({time.time() - t0:.1f}s)")
    except Exception as e:
        ok_all = False
        print(f"  ✗ {name:34} {type(e).__name__}: {str(e)[:160]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bu", nargs="+", default=["crm"])
    a = ap.parse_args()

    print("[เครื่อง]")
    check("Python ≥ 3.10", lambda: (sys.version.split()[0] if sys.version_info >= (3, 10)
                                    else (_ for _ in ()).throw(RuntimeError(sys.version))))
    for lib in ("pyodbc", "pymysql", "cryptography"):
        check(f"library {lib}", lambda lib=lib: getattr(importlib.import_module(lib), "__version__", "") or
              getattr(importlib.import_module(lib), "version", ""))

    from lib import db, target_connect                       # noqa: E402  (ตั้ง path ให้ import db.py)
    from manifest import pick                                # noqa: E402

    def odbc():
        import pyodbc
        have = [d for d in pyodbc.drivers() if "SQL Server" in d]
        if db.DRIVER not in have:
            raise RuntimeError(f"ไม่มี '{db.DRIVER}' · ที่มี: {have} → ติดตั้ง ODBC Driver 18 หรือตั้ง env ODBC_DRIVER")
        return db.DRIVER
    check("ODBC driver", odbc)

    profiles = {"ssot_test"} | {t.profile for bu in a.bu for t in pick(bu)}
    print("\n[env · บอกแค่ชื่อ ไม่แสดงค่า]")
    for p in sorted(profiles):
        pr = db.PROFILES[p]
        check(f"{pr['user_env']} / {pr['pwd_env']}",
              lambda p=p, pr=pr: "ตั้งแล้ว" if db.ready(p) else (_ for _ in ()).throw(RuntimeError("ยังไม่ได้ตั้ง")))

    print("\n[เครือข่าย]")
    for p in sorted(profiles):
        pr = db.PROFILES[p]
        host, _, port = pr["server"].partition(",")
        host = host.split("\\")[0]
        port = int(port or pr.get("port") or 1433)
        check(f"{p} → {host}:{port}", lambda host=host, port=port: socket.create_connection((host, port), 10).close())

    print("\n[login]")
    for bu in a.bu:
        t = pick(bu)[0]

        def src(t=t):
            from lib import src_connect
            cn = src_connect(t, timeout=30)
            cur = cn.cursor(); cur.execute("SELECT 1"); cur.fetchall(); cn.close()
            return f"{t.profile} · {t.database or db.PROFILES[t.profile]['database']}"
        check(f"ต้นทาง {bu}", src)

    def tgt():
        cn = target_connect(autocommit=True); cur = cn.cursor()
        sch = [r[0] for r in cur.execute("SELECT name FROM sys.schemas WHERE name IN ('meta','stg') "
                                         "OR name LIKE 'raw[_]%' ORDER BY name").fetchall()]
        perm = cur.execute("SELECT HAS_PERMS_BY_NAME('meta', 'SCHEMA', 'INSERT')").fetchone()[0]
        cn.close()
        if not perm:
            raise RuntimeError(f"ไม่มีสิทธิ์ INSERT ใน meta · schema ที่มี {sch}")
        return f"schema {sch}"
    check("ปลายทาง 250 (_db1_)", tgt)

    print("\nพร้อมตั้งรอบ" if ok_all else "\nยังไม่พร้อม — แก้รายการ ✗ ก่อน")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
