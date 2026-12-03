# -*- coding: utf-8 -*-
"""
โหลดพอร์ตสัญญา UFUND (ระบบ ITOS) ไปตาราง [Public-Zone].Operation.Ufund_Portfolio บนเครื่อง 250
1 แถวต่อ 1 สัญญา (contract_id) ใช้วิธีเดียวกับ ../elt_ufund_app.py

วิธีใช้:
    python elt_ufund_portfolio.py --step raw      ดึงตารางดิบทั้งหมด
    python elt_ufund_portfolio.py --step build    join บนเครื่อง 250 -> Ufund_Portfolio
    python elt_ufund_portfolio.py --step all      raw + build

ตรรกะทุกคอลัมน์เหมือน query เดิมของทีม (ufund_portfolio_original.sql)
- วันค้างชำระ / สถานะ OD คิด ณ วันที่ build (คอลัมน์ as_of_date)
- OUTER APPLY รายละเอียดงวดของ query เดิม ทำเป็นตารางสรุปต่อสัญญา (ufund_pf_detail) แล้ว LEFT JOIN ผลเท่ากัน
"""
import argparse
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE)]
sys.stdout.reconfigure(encoding="utf-8")

from elt_ufund_app import D, DB, RAW, SCHEMA, copy, k2  # noqa: E402
from ssot.layer_common import log, start_log, target_connect  # noqa: E402

TABLE = "Ufund_Portfolio"
LOAD = f"{DB}.{SCHEMA}.[{TABLE}_load]"

# ตารางดิบที่ดึงจาก ITOS: (ชื่อตารางบนเครื่อง 250, SQL)
RAW_SQL = [
    ("ufund_pf_contract", f"select c.CONTRACT_ID, c.CONT_CODE, c.APPLICATION_ID, c.STATUS, c.SUB_STATUS, c.CONTRACT_CLOSED_DATE from {D}[R_CONTRACT] c"),
    ("ufund_pf_asset", f"select a.CONTRACT_ID, a.ASSET_ID from {D}[R_CONT_ASSET] a"),
    ("ufund_pf_asset_other", f"select ao.ASSET_ID, ao.MODEL_ID from {D}[M_ASSET_OTHER] ao"),
    ("ufund_pf_model", f"select m.MODEL_ID, m.MODEL_NAME, m.BRAND_ID from {D}[M_MODEL] m"),
    ("ufund_pf_brand", f"select b.BRAND_ID, b.BRAND_CODE from {D}[M_BRAND] b"),
    ("ufund_pf_tcontract", f"select r.Contract_Id, r.Contract_InstallmentPerPeriod, r.Contract_TotalPeriod from {D}[CASH_RECEIVE_T_Contract] r"),
    ("ufund_pf_ins", f"select ri.Ins_ContractId, ri.Ins_InstallmentReceived, ri.Ins_PrincipalReceived, ri.Ins_InterestReceived, ri.Ins_VatReceived, "
                     f"ri.Ins_NextDueDate, ri.Ins_FirstDueDate, ri.Ins_EndPeriod, ri.Ins_PenaltyTotalAmount, ri.Ins_PenaltyTotalReceived "
                     f"from {D}[CASH_RECEIVE_Installment] ri"),
]

# สรุปรายละเอียดงวดต่อสัญญา (ส่วน SELECT ต่อด้วย FROM <ตาราง> d GROUP BY d.InsD_ContractId)
DETAIL_AGG = """    SELECT d.InsD_ContractId,
        SUM(CASE WHEN d.InsD_InstallmentBalance = 0 THEN 1 ELSE 0 END) AS PAID_INSTALLMENT,
        SUM(CASE WHEN d.InsD_InstallmentBalance > 0 THEN 1 ELSE 0 END) AS UNPAID_INSTALLMENT,
        SUM(d.InsD_LetterFee_Amount) AS Fee_Amount,
        SUM(d.InsD_LetterFee_Received) AS follow_up_amt,
        SUM(ISNULL(d.InsD_Principal, 0)) AS TOTAL_PRINCIPAL,
        SUM(ISNULL(d.InsD_Vat, 0)) AS TOTAL_VAT,
        SUM(ISNULL(d.InsD_Interest, 0)) AS TOTAL_INTEREST,
        SUM(ISNULL(d.InsD_Principal, 0) + ISNULL(d.InsD_Vat, 0) + ISNULL(d.InsD_Interest, 0)) AS TOTAL_DEBT,
        SUM(CASE WHEN d.InsD_InstallmentBalance > 0 THEN ISNULL(d.InsD_Principal, 0) ELSE 0 END) AS UNPAID_PRINCIPAL,
        SUM(CASE WHEN d.InsD_InstallmentBalance > 0 THEN ISNULL(d.InsD_Vat, 0) ELSE 0 END) AS UNPAID_VAT,
        SUM(CASE WHEN d.InsD_InstallmentBalance > 0 THEN ISNULL(d.InsD_Interest, 0) ELSE 0 END) AS UNPAID_INTEREST,
        SUM(CASE WHEN d.InsD_InstallmentBalance > 0 THEN ISNULL(d.InsD_Principal, 0) + ISNULL(d.InsD_Vat, 0) + ISNULL(d.InsD_Interest, 0) ELSE 0 END) AS UNPAID_TOTAL
"""
DETAIL_COLS = "d.InsD_ContractId, d.InsD_InstallmentBalance, d.InsD_LetterFee_Amount, d.InsD_LetterFee_Received, d.InsD_Principal, d.InsD_Vat, d.InsD_Interest"

# คีย์ของแต่ละตารางที่ join (ต้องไม่ซ้ำ ไม่งั้นสัญญาจะเบิ้ล)
KEYS = {
    "ufund_pf_contract": "CONTRACT_ID",
    "ufund_pf_asset": "CONTRACT_ID",
    "ufund_pf_asset_other": "ASSET_ID",
    "ufund_pf_model": "MODEL_ID",
    "ufund_pf_brand": "BRAND_ID",
    "ufund_pf_tcontract": "Contract_Id",
    "ufund_pf_ins": "Ins_ContractId",
    "ufund_pf_detail": "InsD_ContractId",
}

BUILD = f"""
DECLARE @Today DATE = CAST(GETDATE() AS DATE);
SELECT
    c.CONT_CODE AS contract_no,
    c.CONTRACT_ID AS contract_id,
    c.APPLICATION_ID AS application_id,
    m.MODEL_NAME AS approve_model,
    b.BRAND_CODE AS approve_model_brand,
    CONCAT(c.STATUS, ' ', c.SUB_STATUS) AS contract_status_id,
    CASE
        WHEN c.SUB_STATUS = '208' THEN 'Write Off'
        WHEN c.STATUS = 'TEM' THEN 'Terminate'
        WHEN c.STATUS = 'CLS' THEN 'Close'
        WHEN c.STATUS = 'ACT' THEN
            CASE
                WHEN ri.Ins_NextDueDate IS NULL AND ISNULL(i.PAID_INSTALLMENT, 0) >= ri.Ins_EndPeriod THEN 'Current'
                WHEN nd.NextDueDate_Calc IS NULL THEN 'No Data'
                WHEN od.Days_Overdue < 30 THEN 'Current'
                WHEN od.Days_Overdue >= 180 THEN 'OD6'
                ELSE CONCAT('OD', FLOOR(od.Days_Overdue / 30.0))
            END
        ELSE CONCAT('Other (', c.STATUS, ')')
    END AS contract_status_desc,
    r.Contract_InstallmentPerPeriod AS installment_per_period,
    ISNULL(i.TOTAL_DEBT, 0) AS total_outstanding,
    ISNULL(i.TOTAL_PRINCIPAL, 0) AS total_principle,
    ISNULL(i.TOTAL_INTEREST, 0) AS total_interest,
    ISNULL(i.TOTAL_VAT, 0) AS total_vat,
    r.Contract_TotalPeriod AS total_number_of_period,
    ri.Ins_InstallmentReceived AS paid_outstanding,
    ri.Ins_PrincipalReceived AS paid_principle,
    ri.Ins_InterestReceived AS paid_interest,
    ri.Ins_VatReceived AS paid_vat,
    ISNULL(i.PAID_INSTALLMENT, 0) AS paid_number_of_period,
    ISNULL(i.UNPAID_TOTAL, 0) AS remaining_outstanding,
    ISNULL(i.UNPAID_PRINCIPAL, 0) AS remaining_principle,
    ISNULL(i.UNPAID_INTEREST, 0) AS remaining_interest,
    ISNULL(i.UNPAID_VAT, 0) AS remaining_vat,
    ISNULL(i.UNPAID_INSTALLMENT, 0) AS remaining_number_of_period,
    ri.Ins_NextDueDate AS period_due_date,
    ri.Ins_PenaltyTotalAmount AS cumulative_penalty_amt,
    ISNULL(i.Fee_Amount, 0) AS cumulative_follow_up_amt,
    ri.Ins_PenaltyTotalReceived AS cumulative_penalty_amt_actual,
    ISNULL(i.follow_up_amt, 0) AS cumulative_follow_up_amt_actual,
    c.CONTRACT_CLOSED_DATE AS contract_close_date,
    @Today AS as_of_date,
    SYSDATETIME() AS loaded_at
INTO {LOAD}
FROM {RAW}.ufund_pf_contract c
LEFT JOIN {RAW}.ufund_pf_asset a ON a.CONTRACT_ID = c.CONTRACT_ID
LEFT JOIN {RAW}.ufund_pf_asset_other ao ON ao.ASSET_ID = a.ASSET_ID
LEFT JOIN {RAW}.ufund_pf_model m ON m.MODEL_ID = ao.MODEL_ID
LEFT JOIN {RAW}.ufund_pf_brand b ON b.BRAND_ID = m.BRAND_ID
LEFT JOIN {RAW}.ufund_pf_tcontract r ON r.Contract_Id = c.CONTRACT_ID
LEFT JOIN {RAW}.ufund_pf_ins ri ON ri.Ins_ContractId = c.CONTRACT_ID
LEFT JOIN {RAW}.ufund_pf_detail i ON i.InsD_ContractId = c.CONTRACT_ID
CROSS APPLY (SELECT COALESCE(ri.Ins_NextDueDate,
        CASE WHEN ri.Ins_FirstDueDate IS NULL THEN NULL
             WHEN ISNULL(i.PAID_INSTALLMENT, 0) >= ri.Ins_EndPeriod THEN NULL
             ELSE DATEADD(MONTH, ISNULL(i.PAID_INSTALLMENT, 0), ri.Ins_FirstDueDate) END) AS NextDueDate_Calc) nd
CROSS APPLY (SELECT CASE WHEN ri.Ins_NextDueDate < @Today THEN DATEDIFF(DAY, ri.Ins_NextDueDate, @Today) ELSE 0 END AS Days_Overdue) od;
"""


def load_detail(kc, tc):
    """สรุปรายละเอียดงวด (~12 ล้านแถว) ต่อสัญญา

    ลองให้ ITOS สรุปให้ก่อน (เพดาน 580 วินาที) ถ้าไม่ทัน ให้ดึงแถวดิบมาแล้วสรุปบนเครื่อง 250 แทน
    """
    try:
        sql = DETAIL_AGG + f" FROM {D}[CASH_RECEIVE_Installment_Detail] d GROUP BY d.InsD_ContractId"
        n, sec = copy(k2(580), tc, sql, f"{RAW}.ufund_pf_detail", create=True, say="ufund_pf_detail")
        log(f"raw ufund_pf_detail (สรุปบน ITOS): {n:,} สัญญา · {sec:.0f}s")
        return
    except Exception as e:
        log(f"group by บน ITOS ไม่ทัน ({type(e).__name__}) → อ่านไหลแถวดิบ แล้วสรุปบน 250")

    sql = f"select {DETAIL_COLS} from {D}[CASH_RECEIVE_Installment_Detail] d"
    n, sec = copy(kc, tc, sql, f"{RAW}.ufund_pf_detail_rows", create=True, say="detail_rows")
    log(f"raw ufund_pf_detail_rows: {n:,} แถว · {sec / 60:.1f} นาที")

    cur = tc.cursor()
    cur.execute(f"IF OBJECT_ID('{RAW}.ufund_pf_detail') IS NOT NULL DROP TABLE {RAW}.ufund_pf_detail")
    cur.execute(DETAIL_AGG + f" INTO {RAW}.ufund_pf_detail FROM {RAW}.ufund_pf_detail_rows d GROUP BY d.InsD_ContractId")
    tc.commit()
    contracts = cur.execute(f"SELECT COUNT_BIG(*) FROM {RAW}.ufund_pf_detail").fetchone()[0]
    log(f"สรุปบน 250 ✓ {contracts:,} สัญญา")


def step_raw(kc, tc):
    """ดึงตารางดิบทั้งหมดจาก ITOS"""
    t0 = time.time()
    for target, sql in RAW_SQL:
        say = target if target == "ufund_pf_asset_other" else ""
        n, sec = copy(kc, tc, sql, f"{RAW}.{target}", create=True, say=say)
        log(f"raw {target}: {n:,} แถว · {sec:.0f}s")
    load_detail(kc, tc)
    log(f"raw ✓ {time.time() - t0:.0f}s")


def step_build(tc):
    """join บนเครื่อง 250 -> ตารางพัก -> ตรวจ -> เปลี่ยนชื่อเป็น Ufund_Portfolio"""
    t0 = time.time()
    cur = tc.cursor()
    cur.execute("SET LOCK_TIMEOUT 60000")

    for table, key in KEYS.items():
        dup = cur.execute(f"SELECT COUNT(*) FROM (SELECT [{key}] FROM {RAW}.{table} WHERE [{key}] IS NOT NULL "
                          f"GROUP BY [{key}] HAVING COUNT(*) > 1) x").fetchone()[0]
        if dup:
            raise SystemExit(f"{table}: คีย์ {key} ซ้ำ {dup:,} ค่า — หยุด ไม่สร้างตาราง")

    cur.execute(f"IF NOT EXISTS (SELECT 1 FROM {DB}.sys.schemas WHERE name = '{SCHEMA}') "
                f"EXEC {DB}.sys.sp_executesql N'CREATE SCHEMA {SCHEMA}'")
    cur.execute(f"IF OBJECT_ID('{DB}.{SCHEMA}.{TABLE}_load') IS NOT NULL DROP TABLE {LOAD}")
    cur.execute(BUILD)

    # ตรวจ: 1 แถวต่อสัญญา และจำนวนเท่ากับข้อมูลดิบ
    rows, unique_rows = cur.execute(f"SELECT COUNT_BIG(*), COUNT_BIG(DISTINCT contract_id) FROM {LOAD}").fetchone()
    raw_rows = cur.execute(f"SELECT COUNT_BIG(*) FROM {RAW}.ufund_pf_contract").fetchone()[0]
    if rows != unique_rows or rows != raw_rows:
        tc.rollback()
        raise SystemExit(f"ยอดไม่ตรง: ตาราง {rows:,} · ไม่ซ้ำ {unique_rows:,} · สัญญาดิบ {raw_rows:,} — ไม่สลับ")

    # ใส่ primary key แล้วสลับตารางพักเป็นตารางจริง
    id_type = cur.execute(f"SELECT TYPE_NAME(system_type_id) FROM {DB}.sys.columns "
                          f"WHERE object_id = OBJECT_ID('{DB}.{SCHEMA}.{TABLE}_load') AND name = 'contract_id'").fetchone()[0]
    cur.execute(f"ALTER TABLE {LOAD} ALTER COLUMN contract_id {id_type} NOT NULL")
    cur.execute(f"ALTER TABLE {LOAD} ADD CONSTRAINT [PK_{TABLE}_{int(time.time())}] PRIMARY KEY (contract_id)")
    cur.execute(f"IF OBJECT_ID('{DB}.{SCHEMA}.{TABLE}') IS NOT NULL EXEC {DB}.sys.sp_rename N'{SCHEMA}.{TABLE}', N'{TABLE}_old'")
    cur.execute(f"EXEC {DB}.sys.sp_rename N'{SCHEMA}.{TABLE}_load', N'{TABLE}'")
    cur.execute(f"IF OBJECT_ID('{DB}.{SCHEMA}.{TABLE}_old') IS NOT NULL DROP TABLE {DB}.{SCHEMA}.[{TABLE}_old]")
    tc.commit()

    status_counts = cur.execute(f"SELECT contract_status_desc, COUNT_BIG(*) FROM {DB}.{SCHEMA}.[{TABLE}] "
                                f"GROUP BY contract_status_desc ORDER BY 2 DESC").fetchall()
    log(f"build ✓ {DB}.{SCHEMA}.{TABLE}: {rows:,} สัญญา (ไม่ซ้ำ) · {time.time() - t0:.0f}s")
    log("   สถานะ: " + " · ".join(f"{status} {n:,}" for status, n in status_counts))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--step", required=True, choices=["raw", "build", "all"])
    args = parser.parse_args()

    start_log(os.path.join(os.path.dirname(HERE), "_out"), f"portfolio_{args.step}")
    tc = target_connect()
    if args.step in ("raw", "all"):
        step_raw(k2(0), tc)  # ไม่ตั้งเพดานเวลา เพราะตารางรายละเอียดงวดใหญ่
    if args.step in ("build", "all"):
        step_build(tc)


if __name__ == "__main__":
    main()
