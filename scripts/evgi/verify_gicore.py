# -*- coding: utf-8 -*-
"""ตรวจความถูกต้องของฐาน GI Core (aion) — นับ/สรุปเท่านั้น ไม่ดึงค่า PII

    python scripts/evgi/verify_gicore.py   → _out/exact_counts.csv · _out/verify.json

1) นับแถวจริงทุกตาราง (ไม่ใช้ TABLE_ROWS ที่เป็นค่าประมาณ) · ทีละ 20 ตาราง/query
2) ความครบของความสัมพันธ์ (orphan) ตามเส้นทางลูกค้า → lead → testdrive → booking → ส่งมอบ / taxi
3) คุณภาพคีย์ลูกค้า: เลขบัตร checksum · มือถือ · อีเมล · วันเกิด · ค่าซ้ำ
"""
import json

import pandas as pd

from _conn import OUT, connect, q

# เลขบัตรไทย: หลักที่ 13 = (11 − Σ(หลัก i × (14 − i)) mod 11) mod 10
ID13 = "REGEXP_REPLACE({c},'[^0-9]','')"
CHECKSUM = ("(LENGTH({v}) = 13 AND CAST(SUBSTRING({v},13,1) AS UNSIGNED) = MOD(11 - MOD("
            + " + ".join(f"CAST(SUBSTRING({{v}},{i},1) AS UNSIGNED)*{14 - i}" for i in range(1, 13))
            + ", 11), 10))")
MOBILE = "REGEXP_LIKE(REGEXP_REPLACE({c},'[^0-9]',''), '^0[689][0-9]{{8}}$')"

CHECKS = {
    "orphans": """
        SELECT 'interesting→customers' rel, COUNT(*) n, SUM(c.id_customer IS NULL) orphan FROM interesting i LEFT JOIN customers c ON c.id_customer = i.id_customer_2 UNION ALL
        SELECT 'lead→interesting', COUNT(*), SUM(i.id_in IS NULL) FROM `lead` l LEFT JOIN interesting i ON i.id_in = l.id_in_2 UNION ALL
        SELECT 'follow_lead→lead', COUNT(*), SUM(l.id_lead IS NULL) FROM follow_lead f LEFT JOIN `lead` l ON l.id_lead = f.id_lead_2 UNION ALL
        SELECT 'testdrive→customers', COUNT(*), SUM(c.id_customer IS NULL) FROM testdrive t LEFT JOIN customers c ON c.id_customer = t.id_customer_2 UNION ALL
        SELECT 'booking→customers', COUNT(*), SUM(c.id_customer IS NULL) FROM booking b LEFT JOIN customers c ON c.id_customer = b.id_customer_2 UNION ALL
        SELECT 'booking→cars_colors', COUNT(*), SUM(cc.id_color IS NULL) FROM booking b LEFT JOIN cars_colors cc ON cc.id_color = b.id_car_color UNION ALL
        SELECT 'booking_contract→booking', COUNT(*), SUM(b.id_booking IS NULL) FROM booking_contract x LEFT JOIN booking b ON b.id_booking = x.id_booking_2 UNION ALL
        SELECT 'booking_delivery→booking', COUNT(*), SUM(b.id_booking IS NULL) FROM booking_delivery x LEFT JOIN booking b ON b.id_booking = x.id_booking_2 UNION ALL
        SELECT 'taxi→customers (id_cus_2)', COUNT(*), SUM(c.id_customer IS NULL) FROM taxi x LEFT JOIN customers c ON c.id_customer = x.id_cus_2 UNION ALL
        SELECT 'taxi_guarantor→taxi', COUNT(*), SUM(t.id_taxi IS NULL) FROM taxi_guarantor g LEFT JOIN taxi t ON t.id_taxi = g.id_taxi_2 UNION ALL
        SELECT 'customers→districts', SUM(c.id_district_2 IS NOT NULL), SUM(c.id_district_2 IS NOT NULL AND d.id_district IS NULL) FROM customers c LEFT JOIN districts d ON d.id_district = c.id_district_2""",
    "cust_keys": f"""
        SELECT COUNT(*) n,
          SUM(LENGTH({ID13.format(c='IdentityCard')}) > 0) id_any,
          SUM(LENGTH({ID13.format(c='IdentityCard')}) = 13) id_13,
          SUM({CHECKSUM.format(v=ID13.format(c='IdentityCard'))}) id_checksum_ok,
          SUM({MOBILE.format(c='tel')}) mobile_ok,
          SUM(tel LIKE '%,%' OR tel LIKE '%/%') tel_multi,
          SUM(email LIKE '%_@_%._%') email_ok,
          SUM(email NOT LIKE '%@%') email_no_at,
          SUM(birthday IS NOT NULL AND (birthday < '1920-01-01' OR birthday > DATE_SUB(CURDATE(), INTERVAL 15 YEAR))) birthday_odd,
          SUM(createdAt > UTC_TIMESTAMP()) future_created,
          SUM(NULLIF(TRIM(company_name),'') IS NOT NULL) juristic_name
        FROM customers""",
    "dup_keys": f"""
        SELECT 'id_checksum_ok' k, COUNT(*) n_keys, SUM(c) n_rows, MAX(c) max_rows FROM
          (SELECT {ID13.format(c='IdentityCard')} v, COUNT(*) c FROM customers
           WHERE {CHECKSUM.format(v=ID13.format(c='IdentityCard'))} GROUP BY v HAVING c > 1) a UNION ALL
        SELECT 'mobile_ok', COUNT(*), SUM(c), MAX(c) FROM
          (SELECT REGEXP_REPLACE(tel,'[^0-9]','') v, COUNT(*) c FROM customers WHERE {MOBILE.format(c='tel')} GROUP BY v HAVING c > 1) b UNION ALL
        SELECT 'email_ok', COUNT(*), SUM(c), MAX(c) FROM
          (SELECT LOWER(TRIM(email)) v, COUNT(*) c FROM customers WHERE email LIKE '%_@_%._%' GROUP BY v HAVING c > 1) d UNION ALL
        SELECT 'mobile_used_by_5plus', COUNT(*), SUM(c), MAX(c) FROM
          (SELECT REGEXP_REPLACE(tel,'[^0-9]','') v, COUNT(*) c FROM customers WHERE {MOBILE.format(c='tel')} GROUP BY v HAVING c >= 5) e""",
    "guarantor_keys": f"""
        SELECT COUNT(*) n, SUM({CHECKSUM.format(v=ID13.format(c='IdentityCard'))}) id_checksum_ok, SUM({MOBILE.format(c='tel')}) mobile_ok
        FROM taxi_guarantor""",
    "org_code": "SELECT OrgCode, COUNT(*) n FROM `user` GROUP BY OrgCode",
    "booking_money": """
        SELECT COUNT(*) bookings, SUM(deposit) deposit_sum, MIN(deposit) dmin, MAX(deposit) dmax,
               SUM(deposit IS NULL OR deposit = 0) deposit_zero, SUM(pickup_date IS NOT NULL) has_pickup,
               SUM(payment_gateway IS NULL) no_gateway
        FROM booking""",
    "booking_contract": """
        SELECT mode, COUNT(*) n, ROUND(AVG(price_car)) avg_price, ROUND(AVG(down_payment)) avg_down,
               ROUND(AVG(NULLIF(borrow_month,0))) avg_months, COUNT(DISTINCT finance_company) n_finance
        FROM booking_contract GROUP BY mode""",
    "delivery": """
        SELECT 'booking_delivery' t, COUNT(*) n, MIN(createdAt) first, MAX(createdAt) last FROM booking_delivery UNION ALL
        SELECT 'car_delivery', COUNT(*), MIN(createdAt), MAX(createdAt) FROM car_delivery UNION ALL
        SELECT 'car_delivery (not cancelled)', SUM(is_cancel = 0 OR is_cancel IS NULL), NULL, NULL FROM car_delivery UNION ALL
        SELECT 'stock_serial (VIN)', COUNT(*), MIN(createdAt), MAX(createdAt) FROM stock_serial""",
    "taxi_kind": """
        SELECT SUM(is_grab = 1) grab, SUM(is_taxi = 1) is_taxi, SUM(vin_no IS NOT NULL AND vin_no <> '') has_vin,
               SUM(status = 'delivery') delivered, COUNT(*) n FROM taxi""",
    "gr_order": "SELECT status, car_type, COUNT(*) n FROM gr_car_order GROUP BY 1,2 ORDER BY n DESC",
}


def exact_counts(cn):
    _, rows = q(cn, "SELECT TABLE_NAME, TABLE_ROWS FROM information_schema.TABLES WHERE TABLE_SCHEMA='aion' ORDER BY TABLE_NAME")
    est = dict(rows)
    names = list(est)
    out = {}
    for i in range(0, len(names), 20):
        part = names[i:i + 20]
        sql = " UNION ALL ".join(f"SELECT '{t}', COUNT(*) FROM `{t}`" for t in part)
        _, r = q(cn, sql)
        out.update(dict(r))
    df = pd.DataFrame({"table": names, "rows": [out[t] for t in names], "est_rows": [est[t] or 0 for t in names]})
    df.to_csv(OUT / "exact_counts.csv", index=False, encoding="utf-8-sig")
    return df


def main():
    cn = connect("aion")
    df = exact_counts(cn)
    print(f"exact rows: {df.rows.sum():,} in {len(df)} tables · empty {int((df.rows == 0).sum())} · estimate total {df.est_rows.sum():,}")
    res = {}
    for name, sql in CHECKS.items():
        cols, rows = q(cn, sql)
        res[name] = [dict(zip(cols, [str(v) if v is not None else None for v in r])) for r in rows]
        print(f"\n== {name} ({q.last_sec:.1f}s)")
        for r in res[name]:
            print("  ", r)
    cn.close()
    (OUT / "verify.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
