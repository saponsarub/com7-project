# -*- coding: utf-8 -*-
"""สำรวจฐาน EV GI (aion) แบบเบา — นับ/สรุปเท่านั้น ไม่ดึงค่า PII ออกมา · ห้ามแตะ user.password / totp_secret

    python scripts/evgi/explore_evgi.py        → พิมพ์ผล + เก็บ _out/profile.json
"""
import json

from _conn import OUT, connect, q

Q = {
    # ── ช่วงเวลาของข้อมูล + ปริมาณ ──
    "span": """
        SELECT 'customers' t, COUNT(*) n, MIN(createdAt) first, MAX(createdAt) last FROM customers UNION ALL
        SELECT 'interesting', COUNT(*), MIN(createdAt), MAX(createdAt) FROM interesting UNION ALL
        SELECT 'lead', COUNT(*), MIN(createdAt), MAX(createdAt) FROM `lead` UNION ALL
        SELECT 'follow_lead', COUNT(*), MIN(createdAt), MAX(createdAt) FROM follow_lead UNION ALL
        SELECT 'testdrive', COUNT(*), MIN(createdAt), MAX(createdAt) FROM testdrive UNION ALL
        SELECT 'booking', COUNT(*), MIN(createdAt), MAX(createdAt) FROM booking UNION ALL
        SELECT 'taxi', COUNT(*), MIN(createdAt), MAX(createdAt) FROM taxi UNION ALL
        SELECT 'locations', COUNT(*), MIN(createdAt), MAX(createdAt) FROM locations UNION ALL
        SELECT 'user', COUNT(*), MIN(createdAt), MAX(createdAt) FROM `user`""",
    # ── รายเดือน (12 เดือนล่าสุด) ──
    "monthly": """
        SELECT DATE_FORMAT(createdAt,'%Y-%m') m,
               SUM(src='customers') customers, SUM(src='interesting') interesting, SUM(src='testdrive') testdrive,
               SUM(src='booking') booking, SUM(src='taxi') taxi
        FROM (SELECT createdAt, 'customers' src FROM customers UNION ALL SELECT createdAt, 'interesting' FROM interesting
              UNION ALL SELECT createdAt, 'testdrive' FROM testdrive UNION ALL SELECT createdAt, 'booking' FROM booking
              UNION ALL SELECT createdAt, 'taxi' FROM taxi) x
        WHERE createdAt >= DATE_SUB(CURDATE(), INTERVAL 12 MONTH)
        GROUP BY m ORDER BY m""",
    # ── ลูกค้า: ความครบ / รูปแบบ / ซ้ำ (นับอย่างเดียว) ──
    "cust_fill": """
        SELECT COUNT(*) n,
          SUM(NULLIF(TRIM(fisrt_name),'') IS NOT NULL) first_name, SUM(NULLIF(TRIM(last_name),'') IS NOT NULL) last_name,
          SUM(NULLIF(TRIM(tel),'') IS NOT NULL) tel, SUM(NULLIF(TRIM(email),'') IS NOT NULL) email,
          SUM(NULLIF(TRIM(IdentityCard),'') IS NOT NULL) id_card, SUM(NULLIF(TRIM(passport),'') IS NOT NULL) passport,
          SUM(NULLIF(TRIM(company_name),'') IS NOT NULL) company, SUM(birthday IS NOT NULL) birthday,
          SUM(NULLIF(TRIM(line_id),'') IS NOT NULL) line_id, SUM(id_district_2 IS NOT NULL) district,
          SUM(NULLIF(TRIM(address),'') IS NOT NULL) address,
          SUM(REGEXP_LIKE(REGEXP_REPLACE(IdentityCard,'[^0-9]',''), '^[0-9]{13}$')) id_card_13digit,
          SUM(REGEXP_LIKE(REGEXP_REPLACE(tel,'[^0-9]',''), '^0[0-9]{8,9}$')) tel_th_format
        FROM customers""",
    "cust_dup": """
        SELECT 'id_card' k, COUNT(*) n_keys, SUM(c) rows_in_groups, MAX(c) max_per_key FROM
          (SELECT REGEXP_REPLACE(IdentityCard,'[^0-9]','') v, COUNT(*) c FROM customers
           WHERE REGEXP_LIKE(REGEXP_REPLACE(IdentityCard,'[^0-9]',''), '^[0-9]{13}$') GROUP BY v HAVING c > 1) a
        UNION ALL
        SELECT 'tel', COUNT(*), SUM(c), MAX(c) FROM
          (SELECT REGEXP_REPLACE(tel,'[^0-9]','') v, COUNT(*) c FROM customers
           WHERE REGEXP_LIKE(REGEXP_REPLACE(tel,'[^0-9]',''), '^0[0-9]{8,9}$') GROUP BY v HAVING c > 1) b""",
    "cust_channel": "SELECT COALESCE(NULLIF(channel,''),'(ว่าง)') channel, COUNT(*) n FROM customers GROUP BY 1 ORDER BY n DESC LIMIT 15",
    # ── ช่องทาง / สถานะ ──
    "interest_channel": "SELECT COALESCE(NULLIF(channel,''),'(ว่าง)') channel, COUNT(*) n FROM interesting GROUP BY 1 ORDER BY n DESC LIMIT 15",
    "lead_status": "SELECT status, COUNT(*) n FROM `lead` GROUP BY status ORDER BY n DESC",
    "testdrive_cancel": "SELECT COALESCE(is_cancel,'(null)') is_cancel, COUNT(*) n FROM testdrive GROUP BY 1",
    "booking_status": """SELECT COALESCE(is_cancel,'(null)') is_cancel, COALESCE(status_match,'(null)') status_match,
                                COALESCE(order_type,'(null)') order_type, COUNT(*) n, SUM(si_no IS NOT NULL AND si_no<>'') with_si
                         FROM booking GROUP BY 1,2,3 ORDER BY n DESC LIMIT 20""",
    "booking_series": """SELECT s.name series, COUNT(*) n FROM booking b
                         JOIN cars_colors cc ON cc.id_color = b.id_car_color
                         JOIN cars_series s ON s.id_serie = cc.id_serie_2
                         GROUP BY s.name ORDER BY n DESC""",
    "taxi_status": "SELECT status, COUNT(*) n FROM taxi GROUP BY status ORDER BY n DESC",
    "taxi_source": "SELECT COALESCE(NULLIF(channel,''),'(ว่าง)') channel, COUNT(*) n FROM taxi GROUP BY 1 ORDER BY n DESC LIMIT 10",
    # ── master ──
    "series": "SELECT id_serie, name, price, status FROM cars_series ORDER BY id_serie",
    "locations": """SELECT COALESCE(type_location,'(null)') type_location, mode, is_ev, status, COUNT(*) n
                    FROM locations GROUP BY 1,2,3,4 ORDER BY n DESC""",
    "company": "SELECT * FROM company",
    "user_role": "SELECT role, OrgCode, status, COUNT(*) n FROM `user` GROUP BY 1,2,3 ORDER BY n DESC LIMIT 20",
    # ── ความสัมพันธ์ลูกค้า → กิจกรรม ──
    "cust_funnel": """
        SELECT COUNT(*) customers,
          SUM(EXISTS(SELECT 1 FROM interesting i WHERE i.id_customer_2 = c.id_customer)) has_interest,
          SUM(EXISTS(SELECT 1 FROM testdrive t WHERE t.id_customer_2 = c.id_customer)) has_testdrive,
          SUM(EXISTS(SELECT 1 FROM booking b WHERE b.id_customer_2 = c.id_customer)) has_booking,
          SUM(EXISTS(SELECT 1 FROM taxi x WHERE x.id_cus_2 = c.id_customer)) has_taxi
        FROM customers c""",
}


def main():
    cn = connect("aion")
    out = {}
    for name, sql in Q.items():
        try:
            cols, rows = q(cn, sql)
            out[name] = {"columns": cols, "rows": [[str(v) if v is not None else None for v in r] for r in rows], "sec": round(q.last_sec, 2)}
            print(f"\n== {name} ({q.last_sec:.1f}s · {len(rows)} rows)")
            print("  " + " | ".join(cols))
            for r in rows[:25]:
                print("  " + " | ".join("" if v is None else str(v) for v in r))
        except Exception as e:
            out[name] = {"error": str(e)[:300]}
            print(f"\n== {name} ERROR {str(e)[:200]}")
    cn.close()
    (OUT / "profile.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
