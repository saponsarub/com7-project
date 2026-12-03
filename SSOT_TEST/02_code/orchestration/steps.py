# -*- coding: utf-8 -*-
"""
steps.py — เครื่องมือที่ flows.py ใช้ (ปกติไม่ต้องแก้ไฟล์นี้)

    run(ชื่อ, สคริปต์, *argument, retries=0)   รันสคริปต์ 1 ตัว · ล้ม → flow หยุด (ใส่ retries ให้ลองใหม่ได้)
    try_run(ชื่อ, สคริปต์, *argument)           รันสคริปต์ 1 ตัว · ล้ม → แค่เตือน คืน False แล้วทำต่อ
    code(path) / ufund(path)                    path เต็มของสคริปต์ใน 02_code / migrate_oper_ufund
    cron("0 1 * * *")                           ตารางเวลา (เวลาไทย)
    crm_lock()                                  ล็อก pipeline:ssot บน 250 กันรันซ้อน
"""
import importlib.util
import os
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

from prefect import get_run_logger, task
from prefect.schedules import Cron

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # D:\SSOT_TEST
RETRY_WAIT_SEC = 120                                                                 # ลองใหม่ห่างกัน 2 นาที


def code(path: str) -> str:
    """code(r"gold\\run_gold.py") → D:\\SSOT_TEST\\02_code\\gold\\run_gold.py"""
    return os.path.join(ROOT, "02_code", path)


def ufund(path: str) -> str:
    """ufund("elt_ufund_app.py") → D:\\SSOT_TEST\\migrate_oper_ufund\\elt_ufund_app.py"""
    return os.path.join(ROOT, "migrate_oper_ufund", path)


def cron(expr: str) -> Cron:
    """"นาที ชั่วโมง วันที่ เดือน วันในสัปดาห์" เวลาไทย · "0 1 * * *" = ตี 1 ทุกวัน"""
    return Cron(expr, timezone="Asia/Bangkok")


@task(name="run-script", task_run_name="{name}")
def _run_script(name: str, script: str, args: list[str], allow_fail: bool = False) -> int:
    """รันสคริปต์เป็นโปรแกรมแยก · ทุกบรรทัดที่พิมพ์ (รวม error) เข้า log ของ Prefect"""
    log = get_run_logger()
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1")
    proc = subprocess.Popen([sys.executable, "-u", script, *args], cwd=os.path.dirname(script), env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace")
    last_lines = []
    for line in proc.stdout:
        line = line.rstrip()
        if line:
            log.info(line)
            last_lines = (last_lines + [line])[-15:]
    exit_code = proc.wait()
    if exit_code == 0:
        return 0
    msg = f"{name} exited with code {exit_code} · last lines:\n" + "\n".join(last_lines)
    if allow_fail:
        log.warning(msg)
        LAST_FAIL[name] = msg                    # for the e-mail (try_run)
        return exit_code
    raise RuntimeError(msg)


REPORT: list[dict] = []          # one row per step of the current flow run → the e-mail (report_start / report_send)
LAST_FAIL: dict[str, str] = {}   # step name → its last output lines when it failed (try_run)


def _record(name: str, t0: float, ok: bool, detail: str = "") -> None:
    REPORT.append({"name": name, "ok": ok, "sec": time.time() - t0, "detail": detail})


def run(name: str, script: str, *args: str, retries: int = 0) -> None:
    """ต้องผ่าน · ล้ม → ลองใหม่ตาม retries → ยังล้ม → flow หยุด"""
    step = _run_script.with_options(retries=retries, retry_delay_seconds=RETRY_WAIT_SEC) if retries else _run_script
    t0 = time.time()
    try:
        step(name, script, list(args))
    except Exception as e:
        _record(name, t0, False, str(e) + (f"\n(retried {retries}×, {RETRY_WAIT_SEC // 60} min apart — still failing)" if retries else ""))
        raise
    _record(name, t0, True)


def try_run(name: str, script: str, *args: str) -> bool:
    """ล้มได้ · คืน True = ผ่าน / False = ล้ม (flow ทำต่อ)"""
    t0 = time.time()
    LAST_FAIL.pop(name, None)
    ok = _run_script(name, script, list(args), allow_fail=True) == 0
    _record(name, t0, ok, "" if ok else LAST_FAIL.get(name, "Failed — see this step's log in Prefect"))
    return ok


# ── e-mail the result of a flow run (Gmail SMTP · env MAIL_USER / MAIL_APP_PASSWORD · to PIPELINE_MAIL_TO or MAIL_TO) ──
# content = status and numbers only (step · ok/failed · minutes · the error lines of a failed step) — no customer data
def report_start() -> None:
    REPORT.clear()
    report_start.t0 = time.time()


# ── e-mail template: the COM7 look of the Google Sheet → S3 ingest report (scripts/lambda/googlesheet-to-s3) ──
GREEN, GREEN_DARK, GREEN_TINT = "#58B040", "#357C27", "#EEF7EA"
GRAY, GRAY_SOFT, INK = "#5F6670", "#8A9099", "#1A1D21"
AMBER_DARK, AMBER_TINT, RED, RED_TINT = "#B15E06", "#FFF6EA", "#B0261A", "#FDF3F2"
FONT = "-apple-system,'Segoe UI',Roboto,'Helvetica Neue',Arial,Tahoma,sans-serif"
TEAM, VERSION = "Data Management Team", "1.0.0"
LOGO = Path(__file__).parent / "assets" / "logocom7.png"
#          icon · word · colour · band tint
STATUS = {"ok": ("&#9989;", "Success", GREEN_DARK, GREEN_TINT), "partial": ("&#9888;&#65039;", "Partial success", AMBER_DARK, AMBER_TINT),
          "failed": ("&#10060;", "Failed", RED, RED_TINT), "skipped": ("&#9197;&#65039;", "Skipped", GRAY, "#F2F4F2")}
SUBJ_ICON = {"ok": "✅", "partial": "⚠️", "failed": "❌", "skipped": "⏭️"}


def _ui_base() -> tuple[str, bool]:
    """Prefect UI address for the e-mail link: this PC's office-network IP when the server is opened to the LAN
    (a login is set — see start_server.bat), else 127.0.0.1"""
    if not os.environ.get("PREFECT_SERVER_API_AUTH_STRING"):
        return "http://127.0.0.1:4200", False
    import socket
    try:
        ips = socket.gethostbyname_ex(socket.gethostname())[2]
    except OSError:
        ips = []
    ip = next((i for i in ips if i.startswith(("192.168.", "172."))), None)
    return (f"http://{ip}:4200", True) if ip else ("http://127.0.0.1:4200", False)


def report_html(job: str, status: str, note: str = "", planned: list[str] | None = None, info: dict | None = None, *,
                when=None, mins: float | None = None, run_name=None, run_id=None, prefix: str = "",
                subtitle: str = "SSOT nightly pipeline", next_run: str = "") -> tuple[str, str]:
    """subject + HTML body (English) from REPORT, in the COM7 report template
    planned = every step of the job → steps that never ran show as 'Not run' · info = {step: (source, target, what it does)}"""
    import html
    from datetime import datetime
    esc = html.escape
    icon, word, col, tint = STATUS[status]
    when = when or datetime.now()
    if mins is None:
        mins = (time.time() - getattr(report_start, "t0", time.time())) / 60
    info = info or {}
    done = {r["name"] for r in REPORT}
    rows_data = list(REPORT) + [{"name": n, "ok": None, "sec": 0, "detail": ""} for n in (planned or []) if n not in done]
    n_ok, n_bad = sum(1 for r in REPORT if r["ok"]), sum(1 for r in REPORT if r["ok"] is False)

    cell = f"padding:14px 14px;font-size:16px;line-height:1.45;color:{INK};vertical-align:top;"
    head = (f"padding:14px 14px;font-size:14px;font-weight:700;color:#ffffff;letter-spacing:.03em;"
            f"background:{GREEN_DARK};text-align:left;vertical-align:middle;")
    pill = lambda txt, c: (f'<span style="display:inline-block;padding:4px 12px;border-radius:14px;font-size:14px;font-weight:700;'   # noqa: E731
                           f'color:{c};border:1.5px solid {c};white-space:nowrap;">{txt}</span>')
    minutes = lambda r: f"{r['sec'] / 60:.1f} min" if r["ok"] is not None else "–"       # noqa: E731
    body_rows = []
    for i, r in enumerate(rows_data):
        src, dst, what = info.get(r["name"], ("", "", ""))
        bg = f"background:{RED_TINT};" if r["ok"] is False else ("background:#F4F7F4;" if i % 2 else "")
        res = pill("Passed", GREEN_DARK) if r["ok"] else pill("Failed", RED) if r["ok"] is False else pill("Not run", GRAY_SOFT)
        fade = "" if r["ok"] is not None else f"color:{GRAY_SOFT};"
        body_rows.append(
            "<tr>"
            f'<td style="{cell}{bg}white-space:nowrap;font-weight:700;color:{GREEN_DARK if r["ok"] is not None else GRAY_SOFT};font-size:17px;">{i + 1}. {esc(r["name"].capitalize())}</td>'
            f'<td style="{cell}{bg}{fade}">{esc(src)}<div style="color:{GRAY_SOFT};margin:2px 0;">&#8595;</div>{esc(dst)}</td>'
            f'<td style="{cell}{bg}{fade}color:{GRAY if r["ok"] is not None else GRAY_SOFT};">{esc(what)}</td>'
            f'<td style="{cell}{bg}text-align:center;">{res}</td>'
            f'<td style="{cell}{bg}text-align:right;white-space:nowrap;font-weight:700;">{minutes(r)}</td>'
            "</tr>")
        if r["detail"]:
            body_rows.append(f'<tr><td colspan="5" style="padding:0 14px 14px;{bg}"><pre style="margin:0;padding:12px 14px;background:#ffffff;'
                             f'border:1px solid #F0C9C5;border-radius:8px;white-space:pre-wrap;font-size:14px;line-height:1.5;color:#5b1c1f;">'
                             f'{esc(r["detail"][-1500:])}</pre></td></tr>')

    stat = ('<td width="25%" style="width:25%;text-align:center;border-left:{b};padding:0 8px;">'
            f'<div style="font-size:14px;color:{GRAY};font-weight:700;">' + '{label}</div>'
            '<div style="font-size:30px;font-weight:700;color:{c};margin-top:6px;">{v}</div></td>')
    sep = "1px solid #D6E6CE"
    stats = (stat.format(b="none", label="Result", c=col, v=f"{icon} {word}")
             + stat.format(b=sep, label="Steps passed", c=GREEN_DARK, v=f"{n_ok} / {len(rows_data)}")
             + stat.format(b=sep, label="Failed steps", c=RED if n_bad else GRAY_SOFT, v=f"{n_bad}")
             + stat.format(b=sep, label="Duration", c=INK, v=f"{mins:.0f} min"))

    meta = _meta
    base, lan = _ui_base()
    link = f"{base}/runs/flow-run/{run_id}" if run_id else f"{base}/runs"
    where = "login required · office network" if lan else "opens on the PC that runs Prefect"
    meta_rows = (meta("&#128336;", "Started", f"{when:%d %b %Y %H:%M} (UTC+7)" + (f" &#183; run {esc(str(run_name))}" if run_name else ""))
                 + (meta("&#128260;", "Next run", esc(next_run)) if next_run else "")
                 + meta("&#128737;&#65039;", "Rules", "Bronze: a failed table does not stop the others &#183; later steps retry twice, 2 min apart "
                        "&#183; one run at a time (lock pipeline:ssot) &#183; status and numbers only — no customer data in this e-mail")
                 + meta("&#128196;", "Full log", f'<a href="{link}" style="color:{GREEN_DARK};">{link}</a> ({where})'))
    note_html = (f'<tr><td style="padding:0 28px 22px;"><div style="padding:14px 16px;border-radius:10px;background:{tint};'
                 f'border-left:5px solid {col};font-size:16px;line-height:1.5;color:{INK};">{esc(note)}</div></td></tr>') if note else ""

    subject = f"{prefix}[Data Ingestion] {job} {SUBJ_ICON[status]} {word} · {when:%d %b %H:%M} · {mins:.0f} min"
    inner = (
        # stats band
        '<tr><td style="padding:0 28px 24px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"'
        f' style="background:{tint};border-radius:12px;"><tr><td style="padding:20px 20px;">'
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="table-layout:fixed;"><tr>'
        + stats + "</tr></table></td></tr></table></td></tr>"
        + note_html
        # steps
        + '<tr><td style="padding:0 28px 22px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"'
        ' style="border-collapse:separate;border-spacing:0;">'
        f'<tr><th style="{head}border-radius:10px 0 0 10px;">Task</th><th style="{head}">From &#8594; To</th><th style="{head}">What it does</th>'
        f'<th style="{head}text-align:center;">Result</th><th style="{head}text-align:right;border-radius:0 10px 10px 0;">Time</th></tr>'
        + "".join(body_rows) + "</table></td></tr>"
        + '<tr><td style="padding:6px 28px 16px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">'
        + meta_rows + "</table></td></tr>")
    return subject, _shell(job, subtitle, when, inner)


def _meta(ic: str, label: str, value: str) -> str:
    return (f'<tr><td style="padding:7px 0;width:30px;font-size:18px;vertical-align:top;">{ic}</td>'
            f'<td style="padding:7px 0;width:150px;color:{GRAY};font-size:15px;font-weight:700;vertical-align:top;">{label}</td>'
            f'<td style="padding:7px 0;color:{INK};font-size:15px;line-height:1.5;">{value}</td></tr>')


def _shell(job: str, subtitle: str, when, inner: str) -> str:
    """the COM7 frame around every e-mail: green bar · logo + title + date · {inner rows} · team footer"""
    import html
    esc = html.escape
    return (
        '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>'
        f'<body style="margin:0;padding:30px 16px;background:#E9EDEA;font-family:{FONT};">'
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"'
        ' style="max-width:980px;margin:0 auto;background:#ffffff;border-radius:14px;box-shadow:0 2px 14px rgba(0,0,0,.12);">'
        f'<tr><td style="height:7px;background:{GREEN};font-size:0;line-height:0;border-radius:14px 14px 0 0;">&nbsp;</td></tr>'
        # header: COM7 logo · title · date
        '<tr><td style="padding:26px 28px 22px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
        '<td style="vertical-align:middle;width:140px;padding-right:22px;border-right:2px solid #E3E8E3;">'
        '<img src="cid:logo" alt="COM7" width="130" style="display:block;border:0;height:auto;"></td>'
        '<td style="vertical-align:middle;padding-left:22px;">'
        f'<div style="font-size:28px;font-weight:700;color:{INK};line-height:1.25;">Data Ingestion &#8212; {esc(job)}</div>'
        f'<div style="font-size:17px;color:{GRAY};margin-top:6px;font-weight:600;">{esc(subtitle)}</div></td>'
        f'<td style="vertical-align:middle;text-align:right;white-space:nowrap;color:{GRAY};font-size:15px;line-height:1.7;font-weight:600;">'
        f'{when:%d %b %Y}<br>{when:%H:%M} (UTC+7)</td></tr></table></td></tr>'
        + inner
        + f'<tr><td style="padding:20px 28px;background:#F7F9F7;border-top:1px solid #E9ECE9;border-radius:0 0 14px 14px;">'
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
        f'<td style="font-size:15px;color:{GRAY};"><b style="color:{INK};font-size:16px;">{TEAM}</b>'
        f'<span style="color:{GRAY_SOFT};"> &#183; COM7</span><br>'
        f'<span style="font-size:14px;color:{GRAY_SOFT};">Automated message &#8212; please do not reply</span></td>'
        f'<td style="text-align:right;font-size:14px;color:{GRAY_SOFT};">SSOT server &#183; Bangkok<br>v{VERSION}</td>'
        "</tr></table></td></tr></table></body></html>")


def mail_send_outlook(subject: str, body: str, to: list[str], sender: str | None = None) -> str:
    """send through Outlook on this PC (the signed-in company account, no password stored) · COM7 logo inline (cid:logo)
    needs Outlook installed + the user logged in · returns 'sent' or why not (never raises)"""
    try:
        import win32com.client as win32
        ol = win32.Dispatch("Outlook.Application")
        m = ol.CreateItem(0)
        if sender:
            acc = next((a for a in ol.Session.Accounts if a.SmtpAddress.lower() == sender.lower()), None)
            if acc is None:
                return f"not sent: Outlook has no account {sender}"
            m._oleobj_.Invoke(*(64209, 0, 8, 0, acc))          # MailItem.SendUsingAccount
        m.To = "; ".join(to)
        m.Subject = subject
        if "cid:logo" in body and LOGO.exists():
            att = m.Attachments.Add(str(LOGO))
            att.PropertyAccessor.SetProperty("http://schemas.microsoft.com/mapi/proptag/0x3712001F", "logo")   # Content-ID
        m.HTMLBody = body
        m.Send()
        return "sent"
    except Exception as e:
        return f"not sent: {type(e).__name__}: {e}"


def mail_send(subject: str, body: str) -> str:
    """MAIL_VIA=outlook → Outlook on this PC as MAIL_FROM (company account) · otherwise Gmail SMTP
    recipients: PIPELINE_MAIL_TO or MAIL_TO · COM7 logo inline · returns 'sent' or why not (never raises)"""
    if (os.environ.get("MAIL_VIA") or "").lower() == "outlook":
        to = [x.strip() for x in (os.environ.get("PIPELINE_MAIL_TO") or os.environ.get("MAIL_TO") or "").split(",") if x.strip()]
        return mail_send_outlook(subject, body, to, os.environ.get("MAIL_FROM")) if to else "not sent: PIPELINE_MAIL_TO not set"
    import smtplib
    from email.mime.image import MIMEImage
    from email.mime.multipart import MIMEMultipart
    from email.mime.text import MIMEText
    user, pwd = os.environ.get("MAIL_USER"), (os.environ.get("MAIL_APP_PASSWORD") or "").replace(" ", "")
    to = [x.strip() for x in (os.environ.get("PIPELINE_MAIL_TO") or os.environ.get("MAIL_TO") or "").split(",") if x.strip()]
    if not (user and pwd and to):
        return "not sent: MAIL_USER / MAIL_APP_PASSWORD / MAIL_TO not set"
    msg = MIMEMultipart("related")
    msg.attach(MIMEText(body, "html", "utf-8"))
    if "cid:logo" in body and LOGO.exists():
        img = MIMEImage(LOGO.read_bytes(), _subtype="png")
        img.add_header("Content-ID", "<logo>")
        img.add_header("Content-Disposition", "inline", filename=LOGO.name)
        msg.attach(img)
    msg["Subject"], msg["From"], msg["To"] = subject, f"SSOT Data Ingestion <{user}>", ", ".join(to)
    host, port = (os.environ.get("MAIL_SMTP", "smtp.gmail.com:587").split(":") + ["587"])[:2]
    try:
        with smtplib.SMTP(host, int(port), timeout=60) as s:
            s.starttls()
            s.login(user, pwd)
            s.send_message(msg)
        return "sent"
    except Exception as e:
        return f"not sent: {type(e).__name__}: {e}"


def report_send(job: str, status: str, note: str = "", planned: list[str] | None = None, info: dict | None = None,
                subtitle: str = "SSOT nightly pipeline", next_run: str = "", mail: dict | None = None) -> str:
    """status: ok | partial | failed | skipped → one e-mail for this flow run
    mail = {"via": "outlook", "from": ..., "to": [...]} (set in flows.py) · None → env settings (Gmail SMTP by default)"""
    try:
        from prefect.runtime import flow_run
        run_name, run_id = flow_run.name, flow_run.id
    except Exception:
        run_name, run_id = None, None
    subject, body = report_html(job, status, note, planned, info, run_name=run_name, run_id=run_id, subtitle=subtitle, next_run=next_run)
    if mail and mail.get("via") == "outlook":
        return mail_send_outlook(subject, body, list(mail["to"]), mail.get("from"))
    return mail_send(subject, body)


# ── alert e-mail · sent by the pipeline-alert flow when a Prefect Automation fires (automations.py) ──
# covers what the result e-mail cannot: the run died before it could send one, never ended, or never started
#         kind: (word, headline, what it means, what to do, colour, tint) · {m} = the rule's minutes, {h} = hours
ALERT = {
    "crashed": ("Crashed", "The run stopped part-way and did not finish",
                "The Python process ended unexpectedly (PC restarted or went to sleep, window closed, out of memory). "
                "Because it ended abruptly, the normal result e-mail was not sent.",
                "Open the full log to see the last step that ran, then start the job again from that step "
                "(Prefect: Deployments → the job → Run → Custom run, or python flows.py crm --from <step>).", RED, RED_TINT),
    "stuck":   ("Still running", "The run has been going for more than {h} hours",
                "A normal night takes about an hour. A step may be waiting on a database, the network or a lock.",
                "Open the full log. If the newest line is old, cancel the run in Prefect and start it again.", AMBER_DARK, AMBER_TINT),
    "late":    ("Did not start", "The run has not started — {m} minutes past its scheduled time",
                "Nothing picked the run up: the Prefect scheduler window (flows.py serve) is most likely closed.",
                "On the Prefect PC run start_serve.bat. The waiting run starts by itself once the scheduler is back.", AMBER_DARK, AMBER_TINT),
    "failed":  ("Failed", "The run finished with failed steps",
                "One or more steps could not complete. Steps that passed have kept their data.",
                "Open the full log of the failed steps. Connection errors often clear by themselves — the job runs again at its next scheduled time.",
                RED, RED_TINT),
    "test":    ("Test", "Test of the pipeline alert",
                "Prefect Automations fired this alert on purpose to check that alerts reach you. Nothing is wrong.",
                "No action needed.", GRAY, "#F2F4F2"),
}
JOB_LABEL = {"crm-nightly": "CRM", "ufund-nightly": "UFUND"}


def alert_send(kind: str, run_id: str = "", run_name: str = "", minutes: int = 0, mail: dict | None = None) -> str:
    """one alert e-mail about another flow run (run_id) · details read back from Prefect · returns 'sent' or why not"""
    import html
    from datetime import datetime, timezone
    esc = html.escape
    word, headline, means, todo, col, tint = ALERT.get(kind, ALERT["test"])
    headline = headline.format(m=minutes, h=round(minutes / 60, 1) if minutes % 60 else minutes // 60)
    job, planned, started, state, message = "Pipeline", None, None, "", ""
    run_id = (run_id or "").replace("prefect.flow-run.", "").strip()
    if run_id:
        try:
            from prefect.client.orchestration import get_client
            with get_client(sync_client=True) as c:
                fr = c.read_flow_run(run_id)
                flow_name = c.read_flow(fr.flow_id).name
                job = JOB_LABEL.get(flow_name, flow_name)
                run_name = run_name or fr.name
                planned, started = fr.expected_start_time, fr.start_time
                state, message = (fr.state.name if fr.state else ""), ((fr.state.message or "") if fr.state else "")
        except Exception as e:                   # still send — the alert matters more than the details
            message = f"(could not read the run from Prefect: {type(e).__name__})"
    local = lambda t: t.astimezone(timezone.utc).astimezone().strftime("%d %b %Y %H:%M") + " (UTC+7)" if t else "–"   # noqa: E731
    test = kind == "test" or (run_name or "").startswith("alert-test")
    now = datetime.now()

    base, lan = _ui_base()
    link = f"{base}/runs/flow-run/{run_id}" if run_id else f"{base}/runs"
    where = "login required · office network" if lan else "opens on the PC that runs Prefect"
    meta = (_meta("&#128221;", "Run", esc(run_name or "–") + (f" &#183; state now: <b>{esc(state)}</b>" if state else ""))
            + _meta("&#128197;", "Scheduled", local(planned))
            + _meta("&#9654;&#65039;", "Started", local(started))
            + _meta("&#128196;", "Full log", f'<a href="{link}" style="color:{GREEN_DARK};">{link}</a> ({where})'))
    box = lambda title, text, c, t: (f'<tr><td style="padding:0 28px 16px;"><div style="padding:14px 16px;border-radius:10px;background:{t};'   # noqa: E731
                                     f'border-left:5px solid {c};font-size:16px;line-height:1.55;color:{INK};">'
                                     f'<div style="font-size:14px;font-weight:700;color:{c};margin-bottom:4px;">{title}</div>{text}</div></td></tr>')
    inner = (f'<tr><td style="padding:0 28px 20px;"><div style="padding:20px 22px;border-radius:12px;background:{tint};">'
             f'<div style="font-size:14px;font-weight:700;color:{GRAY};">Alert</div>'
             f'<div style="font-size:26px;font-weight:700;color:{col};margin-top:6px;">&#9888;&#65039; {esc(headline)}</div></div></td></tr>'
             + box("What it means", esc(means), col, "#ffffff")
             + box("What to do", esc(todo), GREEN_DARK, GREEN_TINT)
             + (f'<tr><td style="padding:0 28px 16px;"><pre style="margin:0;padding:12px 14px;background:#ffffff;border:1px solid #F0C9C5;'
                f'border-radius:8px;white-space:pre-wrap;font-size:14px;line-height:1.5;color:#5b1c1f;">{esc(message[-1500:])}</pre></td></tr>'
                if message else "")
             + '<tr><td style="padding:6px 28px 16px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">'
             + meta + "</table></td></tr>")
    subject = f"{'[TEST] ' if test else ''}[Data Ingestion] {job} ⚠️ ALERT: {word} · {now:%d %b %H:%M}"
    body = _shell(job, "Pipeline alert · sent by Prefect Automations", now, inner)
    if mail and mail.get("via") == "outlook":
        return mail_send_outlook(subject, body, list(mail["to"]), mail.get("from"))
    return mail_send(subject, body)


@contextmanager
def crm_lock():
    """with crm_lock() as got:  got=False = มีรอบอื่นรันอยู่ (ล็อกเดียวกับ silver/crm/pipeline.py)"""
    spec = importlib.util.spec_from_file_location("crm_pipeline", code(r"silver\crm\pipeline.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    lock = mod.get_pipeline_lock()
    if lock is None:
        yield False
        return
    try:
        yield True
    finally:
        lock.close()
