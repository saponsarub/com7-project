# -*- coding: utf-8 -*-
"""ขอค่าทุกตัวที่ใช้ต่อ MCP com7-mis-mcp ทีละขั้น — แต่ละช่วงพิมพ์ค่าที่ได้ และบอกว่ามาจากไหน

    python scripts/api_lab/c7mcp/c7mcp_get_values.py

ต้องมี env C7MCP_TOKEN (token ที่เจ้าของระบบให้) · ไม่แสดงข้อมูลลูกค้า (ขอแค่โครงสร้าง)
"""
import hashlib
import json
import os
import ssl
from pathlib import Path

import requests
import urllib3

HOST, PORT = "192.168.43.79", 8765                      # ① ที่อยู่ server — คุณให้มา (จากลิงก์หน้า admin)
BASE = f"https://{HOST}:{PORT}"
OUT = Path(__file__).parent / "_out"; OUT.mkdir(exist_ok=True)


def show(title, value):
    print(f"\n── {title}\n{value}")


# ① ที่อยู่ server: ยืนยันว่ามีจริง — หน้า admin ส่งต่อไปหน้า login
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
r = requests.get(BASE + "/admin/dashboard", allow_redirects=False, verify=False, timeout=15)
show("① server", f"{BASE} → {r.status_code} ส่งต่อไป {r.headers.get('location')}")

# ② endpoint /mcp: ส่งโดยไม่มี token → 401 แปลว่าช่องนี้มีอยู่ แค่ขอบัตรผ่าน
r = requests.post(BASE + "/mcp", json={}, verify=False, timeout=15)
show("② endpoint /mcp", f"{r.status_code} {r.text}")
MCP_URL = BASE + "/mcp"

# ③ cert: server ยื่นมาเองตอนต่อ HTTPS → เก็บลงไฟล์
pem = ssl.get_server_certificate((HOST, PORT))
cert_file = OUT / "c7mcp.pem"
cert_file.write_text(pem)
info = ssl._ssl._test_decode_cert(str(cert_file))
show("③ cert", f"{info['subject']} · ใช้กับ {[v for _, v in info['subjectAltName']]} · หมดอายุ {info['notAfter']} → {cert_file}")

# ④ fingerprint: คำนวณ SHA-256 จาก cert
fp = ":".join(f"{b:02X}" for b in hashlib.sha256(ssl.PEM_cert_to_DER_cert(pem)).digest())
show("④ fingerprint SHA-256", fp)

# ⑤ token: อ่านจาก env (เจ้าของระบบให้มา · ตั้ง env ด้วย PowerShell)
TOKEN = (os.environ.get("C7MCP_TOKEN") or "").strip()
assert TOKEN, "ไม่มี env C7MCP_TOKEN"
show("⑤ token", f"อ่านจาก env C7MCP_TOKEN · ยาว {len(TOKEN)} ตัว · ขึ้นต้น {TOKEN[:6]}…")

# ⑥ header: มาตรฐาน MCP แบบ HTTP
HEADERS = {"Authorization": f"Bearer {TOKEN}",
           "Content-Type": "application/json",
           "Accept": "application/json, text/event-stream"}
show("⑥ headers", json.dumps({k: (v[:13] + "…" if k == "Authorization" else v) for k, v in HEADERS.items()}, indent=1))

_id = 0


def rpc(method, params=None):
    """ส่ง JSON-RPC 1 ข้อความ → คืน result (⑦ id นับเพิ่มทีละ 1)"""
    global _id
    _id += 1
    body = {"jsonrpc": "2.0", "id": _id, "method": method, **({"params": params} if params is not None else {})}
    r = requests.post(MCP_URL, json=body, headers=HEADERS, verify=str(cert_file), timeout=60)   # เชื่อเฉพาะ cert ③
    r.raise_for_status()
    msg = r.json()
    if "error" in msg:
        raise RuntimeError(msg["error"])
    return msg["result"]


def call(tool, args=None):
    """เรียก tool → แปลงข้อความ JSON ใน content เป็น dict"""
    res = rpc("tools/call", {"name": tool, "arguments": args or {}})
    return json.loads(res["content"][0]["text"])


# ⑦ protocolVersion + clientInfo: เราเสนอใน initialize → server ตอบรับ
init = rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                          "clientInfo": {"name": "ssot-notebook", "version": "0.1"}})
requests.post(MCP_URL, json={"jsonrpc": "2.0", "method": "notifications/initialized"},
              headers=HEADERS, verify=str(cert_file), timeout=15)
show("⑦ initialize", f"protocolVersion {init['protocolVersion']} · server {init['serverInfo']}")

# ⑧ กติกา (ส่วนที่ 1): ข้อความ instructions จาก initialize
show("⑧ instructions", init.get("instructions", ""))

# ⑨ tools: รายการ tool + พารามิเตอร์
tools = rpc("tools/list")["tools"]
(OUT / "tools.json").write_text(json.dumps(tools, ensure_ascii=False, indent=1), encoding="utf-8")
show("⑨ tools", "\n".join(f"  {t['name']}({', '.join(k + ('*' if k in t['inputSchema'].get('required', []) else '') for k in t['inputSchema'].get('properties', {}))})"
                          for t in tools))

# ⑩ connection: ฐานที่ token นี้เห็น
conns = call("list_connections")["connections"]
show("⑩ connection", "\n".join(f"  {c['datasource']} · {c['title']}" for c in conns))
CONN = conns[0]["datasource"]

# ⑪ view: ตาราง/วิวที่เปิดให้
tables = call("list_tables", {"connection": CONN})["tables"]
show("⑪ tables", "\n".join(f"  {t['table']} · {t['type']} · large={t['large']}" for t in tables))

# ⑫ กติกา (ส่วนที่ 2): date_rule + คอลัมน์ PII จาก describe_table (sample_rows=0 → ไม่ดึงแถวข้อมูล)
d = call("describe_table", {"connection": CONN, "table": tables[0]["table"], "sample_rows": 0})
show("⑫ describe_table", f"{len(d['columns'])} คอลัมน์ · date_rule {d.get('date_rule')}\n"
                         f"  PII: {[c['name'] for c in d['columns'] if c.get('pii_suspected')]}")
