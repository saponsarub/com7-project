# -*- coding: utf-8 -*-
"""
automations.py — กติกาเตือนอัตโนมัติ (เมนู Automations ในเว็บ Prefect)  ·  "เมื่อ X เกิด → Prefect ทำ Y เอง"

    python automations.py           สร้าง/อัปเดตกติกาทั้งหมดในหมวด 2 (รันซ้ำได้ ไม่ซ้อน)
    python automations.py --list    ดูกติกาที่มีอยู่ใน Prefect
    python automations.py --test    ทดสอบของจริงทั้งสาย: สร้างรอบ CRM ปลอม "alert-test" → สั่ง Crashed
                                    → กติกา ① ทำงาน → งาน alert-mail ส่งอีเมล [TEST] → ลบรอบปลอมทิ้ง
    python automations.py --off     ปิดทุกกติกา (ไม่ลบ) · --on เปิดกลับ

ทุกกติกาสั่ง "Run deployment: pipeline-alert/alert-mail" (flows.py) → อีเมลเตือนผ่าน Outlook ถึง CRM_MAIL
ต้องเปิด serve ใหม่หลังเพิ่ม alert-mail ครั้งแรก (ไม่งั้นไม่มีใครรันงานเตือน)
อีเมลผลปกติของ CRM ส่งจาก crm_flow เอง — ที่นี่คือกรณีที่ส่งเองไม่ได้: crash · ค้าง · ไม่เริ่ม · UFUND (ยังไม่มีอีเมลผล) ล้ม
"""
import argparse
import sys
import time

import httpx
from prefect.settings import PREFECT_API_AUTH_STRING, PREFECT_API_URL

# ════════════════════════════════════════════════════════════════════
# 1) ค่าที่ปรับได้
# ════════════════════════════════════════════════════════════════════
JOBS = ["crm-nightly", "ufund-nightly"]          # flow ที่เฝ้า (ชื่อ @flow ใน flows.py)
STUCK_MIN = 180                                  # รันนานเกินนี้ (นาที) = เตือนว่าค้าง · CRM ปกติ ~1 ชม.
LATE_MIN = 30                                    # เลยเวลาเริ่มเกินนี้ (นาที) แล้วยังไม่เริ่ม = เตือน
ALERT_DEPLOYMENT = ("pipeline-alert", "alert-mail")
PREFIX = "SSOT · "                               # ชื่อกติกาขึ้นต้นด้วยคำนี้ = ของไฟล์นี้ (สร้างใหม่ทับได้)

END = ["Completed", "Failed", "Crashed", "Cancelled"]


# ════════════════════════════════════════════════════════════════════
# 2) กติกา  ·  trigger = เมื่อไหร่ · kind = ชนิดอีเมลใน steps.ALERT
# ════════════════════════════════════════════════════════════════════
def rules(flow_ids: dict[str, str]) -> list[dict]:
    watch = lambda names: {"prefect.resource.role": "flow",                                    # noqa: E731
                           "prefect.resource.id": [f"prefect.flow.{flow_ids[n]}" for n in names]}
    run = {"prefect.resource.id": "prefect.flow-run.*"}
    ev = lambda states: [f"prefect.flow-run.{s}" for s in states]                              # noqa: E731
    return [
        dict(name="① CRM/UFUND crashed", kind="crashed", minutes=0,
             description="The run's process died part-way (PC restart, window closed, out of memory) — the result e-mail never went out.",
             trigger=dict(type="event", posture="Reactive", match=run, match_related=watch(JOBS),
                          expect=ev(["Crashed"]), for_each=["prefect.resource.id"], threshold=1, within=0)),
        dict(name=f"② CRM/UFUND still running after {STUCK_MIN // 60} h", kind="stuck", minutes=STUCK_MIN,
             description=f"Started but not finished within {STUCK_MIN} minutes — probably stuck on a database, the network or a lock.",
             trigger=dict(type="event", posture="Proactive", match=run, match_related=watch(JOBS),
                          after=ev(["Running"]), expect=ev(END), for_each=["prefect.resource.id"], threshold=1, within=STUCK_MIN * 60)),
        dict(name=f"③ CRM/UFUND did not start ({LATE_MIN} min late)", kind="late", minutes=LATE_MIN,
             description=f"Marked Late and still not started {LATE_MIN} minutes later — the scheduler window (serve) is probably closed.",
             trigger=dict(type="event", posture="Proactive", match=run, match_related=watch(JOBS),
                          after=ev(["Late"]), expect=ev(["Pending", "Running"] + END), for_each=["prefect.resource.id"],
                          threshold=1, within=LATE_MIN * 60)),
        dict(name="④ UFUND failed", kind="failed", minutes=0,
             description="UFUND finished with failed steps. (CRM sends its own result e-mail, so CRM is not watched here.)",
             trigger=dict(type="event", posture="Reactive", match=run, match_related=watch(["ufund-nightly"]),
                          expect=ev(["Failed"]), for_each=["prefect.resource.id"], threshold=1, within=0)),
    ]


# ════════════════════════════════════════════════════════════════════
# 3) ส่งเข้า Prefect (REST API · ไม่ต้องแก้)
# ════════════════════════════════════════════════════════════════════
def api() -> httpx.Client:
    auth = PREFECT_API_AUTH_STRING.value()
    return httpx.Client(base_url=PREFECT_API_URL.value().rstrip("/") + "/", timeout=30,
                        auth=tuple(auth.split(":", 1)) if auth else None)


def ids(c: httpx.Client) -> tuple[dict[str, str], str]:
    flows = {f["name"]: f["id"] for f in c.post("flows/filter", json={}).raise_for_status().json()}
    missing = [n for n in JOBS if n not in flows]
    if missing:
        sys.exit(f"ยังไม่มี flow {missing} ใน Prefect — เปิด serve ก่อน")
    r = c.get(f"deployments/name/{ALERT_DEPLOYMENT[0]}/{ALERT_DEPLOYMENT[1]}")
    if r.status_code == 404:
        sys.exit("ยังไม่มี deployment pipeline-alert/alert-mail — ปิดหน้าต่าง serve แล้วเปิดใหม่ (start_serve.bat) ก่อน")
    return flows, r.raise_for_status().json()["id"]


def mine(c: httpx.Client) -> list[dict]:
    return [a for a in c.post("automations/filter", json={}).raise_for_status().json() if a["name"].startswith(PREFIX)]


def apply(c: httpx.Client) -> None:
    flows, dep = ids(c)
    for a in mine(c):                            # replace ours · never touches automations made by hand in the web
        c.delete(f"automations/{a['id']}").raise_for_status()
    jinja = lambda t: {"__prefect_kind": "jinja", "template": t}                                # noqa: E731
    for r in rules(flows):
        body = dict(name=PREFIX + r["name"], description=r["description"], enabled=True, trigger=r["trigger"],
                    actions=[dict(type="run-deployment", source="selected", deployment_id=dep, job_variables=None,
                                  parameters={"kind": r["kind"], "minutes": r["minutes"],
                                              "run_id": jinja("{{ flow_run.id }}"), "run_name": jinja("{{ flow_run.name }}")})],
                    actions_on_trigger=[], actions_on_resolve=[])
        res = c.post("automations/", json=body)
        if res.status_code >= 300:
            sys.exit(f"สร้าง '{r['name']}' ไม่ได้: {res.status_code} {res.text[:400]}")
        print("✓", body["name"])


def show(c: httpx.Client) -> None:
    for a in c.post("automations/filter", json={}).raise_for_status().json():
        print(("ON " if a["enabled"] else "off"), "·", a["name"], "·", a["description"][:90])


def toggle(c: httpx.Client, on: bool) -> None:
    for a in mine(c):
        c.patch(f"automations/{a['id']}", json={"enabled": on}).raise_for_status()
        print(("ON " if on else "off"), a["name"])


def test(c: httpx.Client) -> None:
    """fake CRM run 'alert-test' → Running → Crashed → rule ① → alert-mail run → [TEST] e-mail · the fake run is deleted"""
    flows, dep = ids(c)
    fr = c.post("flow_runs/", json={"flow_id": flows["crm-nightly"], "name": "alert-test",
                                    "state": {"type": "RUNNING", "name": "Running"}}).raise_for_status().json()
    print("fake run", fr["id"])
    time.sleep(3)
    c.post(f"flow_runs/{fr['id']}/set_state", json={"state": {"type": "CRASHED", "name": "Crashed",
                                                               "message": "alert-test: simulated crash (nothing really ran)"},
                                                     "force": True}).raise_for_status()
    print("set Crashed · waiting for the alert run …")
    since = time.time()
    found = None
    while time.time() - since < 180:
        time.sleep(5)
        runs = c.post("flow_runs/filter", json={"deployments": {"id": {"any_": [dep]}}, "sort": "START_TIME_DESC", "limit": 5}).json()
        found = next((r for r in runs if (r.get("parameters") or {}).get("run_id") == fr["id"]), None)
        if found and found["state_type"] in ("COMPLETED", "FAILED", "CRASHED"):
            break
    c.delete(f"flow_runs/{fr['id']}")
    if not found:
        sys.exit("ไม่มีรอบ alert-mail เกิดขึ้นใน 3 นาที — กติกา ① ไม่ทำงาน (ดูเมนู Automations / Event Feed)")
    print("alert run", found["name"], "→", found["state_name"], "(ถ้า Scheduled ค้าง = serve ยังไม่ได้เปิดใหม่)")
    logs = c.post("logs/filter", json={"logs": {"flow_run_id": {"any_": [found["id"]]}}, "limit": 50}).json()
    for line in logs:
        if "e-mail" in line["message"]:
            print(line["message"])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Prefect Automations ของ SSOT")
    g = ap.add_mutually_exclusive_group()
    for f in ("--list", "--test", "--off", "--on"):
        g.add_argument(f, action="store_true")
    a = ap.parse_args()
    with api() as c:
        if a.list:
            show(c)
        elif a.test:
            test(c)
        elif a.off or a.on:
            toggle(c, a.on)
        else:
            apply(c)
            show(c)
