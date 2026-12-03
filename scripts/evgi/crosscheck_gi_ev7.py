# -*- coding: utf-8 -*-
"""เทียบลูกค้าแท็กซี่ระหว่าง GI Core (aion) กับฐาน EV7 Taxi — ด้วยเลขบัตร / มือถือที่ hash ในหน่วยความจำ
ไม่บันทึกและไม่แสดงค่าจริง · พิมพ์แค่จำนวน

    python scripts/evgi/crosscheck_gi_ev7.py
"""
import hashlib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import db  # noqa: E402
from _conn import connect, q  # noqa: E402


def h(v):
    return hashlib.sha256(v.encode()).hexdigest()


def thai_id(v):
    d = re.sub(r"\D", "", v or "")
    if len(d) != 13:
        return None
    ok = int(d[12]) == (11 - sum(int(d[i]) * (13 - i) for i in range(12)) % 11) % 10
    return h(d) if ok else None


def mobile(v):
    d = re.sub(r"\D", "", v or "")
    if d.startswith("66") and len(d) == 11:
        d = "0" + d[2:]
    return h(d) if re.fullmatch(r"0[689]\d{8}", d) else None


def main():
    gi = connect("aion")
    _, all_cus = q(gi, "SELECT IdentityCard, tel FROM customers")
    _, taxi_cus = q(gi, """SELECT c.IdentityCard, COALESCE(NULLIF(t.new_tel,''), c.tel), t.status
                           FROM taxi t LEFT JOIN customers c ON c.id_customer = t.id_cus_2""")
    gi.close()
    ev = db.connect("ev7", timeout=60)
    cur = ev.cursor()
    cur.execute("SELECT identitycard FROM dbo.EV7_CUSTOMER_OPERATION WITH (NOLOCK)")
    ev_ids = {x for x in (thai_id(r[0]) for r in cur.fetchall()) if x}
    cur.execute("SELECT CITIZEN_ID, PHONE FROM dbo.EV7_ContractInformation WITH (NOLOCK)")
    rows = cur.fetchall()
    ev.close()
    ev_ids |= {x for x in (thai_id(r[0]) for r in rows) if x}
    ev_tel = {x for x in (mobile(r[1]) for r in rows) if x}

    gi_ids = {x for x in (thai_id(r[0]) for r in all_cus) if x}
    gi_tel = {x for x in (mobile(r[1]) for r in all_cus) if x}
    tx_ids = {x for x in (thai_id(r[0]) for r in taxi_cus) if x}
    tx_tel = {x for x in (mobile(r[1]) for r in taxi_cus) if x}
    dl_ids = {x for x in (thai_id(r[0]) for r in taxi_cus if r[2] == "delivery") if x}
    dl_tel = {x for x in (mobile(r[1]) for r in taxi_cus if r[2] == "delivery") if x}

    print(f"EV7 DB  : valid IDs {len(ev_ids):,} · mobiles {len(ev_tel):,}")
    print(f"GI Core : customers valid IDs {len(gi_ids):,} · mobiles {len(gi_tel):,}")
    print(f"          taxi rows → IDs {len(tx_ids):,} · mobiles {len(tx_tel):,} · delivered → IDs {len(dl_ids):,} · mobiles {len(dl_tel):,}")
    print(f"\nEV7 IDs found in GI customers : {len(ev_ids & gi_ids):,} ({len(ev_ids & gi_ids) / max(len(ev_ids), 1):.0%})")
    print(f"EV7 IDs found in GI taxi rows : {len(ev_ids & tx_ids):,} · in delivered taxi {len(ev_ids & dl_ids):,}")
    print(f"EV7 mobiles found in GI taxi  : {len(ev_tel & tx_tel):,} of {len(ev_tel):,} · in delivered {len(ev_tel & dl_tel):,}")
    print(f"GI delivered taxi with ID found in EV7 : {len(dl_ids & ev_ids):,} of {len(dl_ids):,}")


if __name__ == "__main__":
    main()
