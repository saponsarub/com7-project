# -*- coding: utf-8 -*-
"""
Data dictionary ฉบับแก้ไข · จาก "ufund portfilio table design.xlsx" (ทีม UFUND) → Ufund_Data_Dictionary.xlsx
คง 8 คอลัมน์เดิมไว้ทุกแถว แล้วเพิ่มสิ่งที่ทำได้จริงบน 250 (ตาราง · ชนิดจริง · มีค่ากี่แถว · ที่มาใน ITOS · สถานะ · หมายเหตุ)
+ แถวใหม่สำหรับคอลัมน์ที่มีในตารางแต่ไม่อยู่ใน design + sheet สรุป

    python make_data_dictionary.py        (อ่านจำนวนแถวจาก _out\\dict_profile.json · สร้างใหม่ด้วยการ profile ตาราง)
ไม่แก้ไฟล์ต้นฉบับใน Downloads
"""
import json
import os
import shutil

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = r"C:\Users\Sapon.S\Downloads\ufund portfilio table design.xlsx"
OUT = os.path.join(HERE, "Ufund_Data_Dictionary.xlsx")
PROFILE = os.path.join(HERE, "_out", "dict_profile.json")

APP, PF = "Operation.Ufund_App", "Operation.Ufund_Portfolio"
OK, PART, EMPTY, MASK, NOTLOADED, NOTEXIST = "มีข้อมูล", "มีบางส่วน", "ว่างที่ต้นทาง", "ซ่อน ('xx')", "ไม่อยู่ใน query", "ไม่มีใน ITOS"

# field_name ใน design → (ตาราง, คอลัมน์บน 250, ที่มาใน ITOS, สถานะ, หมายเหตุ)
MAP = {
    "extract_date": ([PF, APP], ["as_of_date", "loaded_at"], "วันที่ build บน 250", OK,
                     "Portfolio: as_of_date = วันที่คำนวณสถานะ OD / อายุหนี้ · ทั้งสองตาราง: loaded_at = เวลา build · ตอนนี้โหลดครั้งเดียว (ยังไม่ตั้งรายเดือน)"),
    "application_id": ([APP, PF], ["application_id", "application_id"], "R_APPLICATION.APPLICATION_ID", OK,
                       "PK ของ Ufund_App · ใน Ufund_Portfolio ใช้ join กลับมาที่ใบสมัคร"),
    "application_no": ([APP], ["application_no"], "R_APPLICATION.APP_CODE", OK, ""),
    "product_id": ([APP], ["product_id"], "R_APPLICATION.LOAN_PRODUCT_ID + '-' + LOAN_TYPE_ID", OK, "เป็นข้อความ เช่น 1-2 (ตาม query ทีม)"),
    "product_name": ([], [], "–", NOTLOADED, "นอกขอบเขต query ทีม · ถ้าต้องการ: ชื่อจาก HP_COMMON_MASTER กลุ่ม LoanProduct / LoanType (ทุกใบเป็น HP6 / HP)"),
    "application_date": ([APP], ["application_date"], "R_APPLICATION.DOCUMENT_DATE", OK, ""),
    "application_branch_id": ([APP], ["application_branch_id"], "R_APPLICATION.COMP_BRANCH_CODE", OK,
                              "ค่านี้คือ BRANCH_ID ของ CM_M_COMPANY_BRANCH ไม่ใช่รหัสสาขา (ตรวจ 26 พ.ย. 2026)"),
    "application_branch_name": ([APP], ["application_branch_name"], "CM_M_COMPANY_BRANCH.COMPANY_BRANCH_NAME (THA) join ด้วย BRANCH_ID", OK,
                                "[แก้ 6] query เดิม join ด้วยรหัสสาขา → ชื่อว่าง 747k ใบ + 505k ใบได้ชื่อผิดสาขา · 57 ใบ BRANCH_ID ไม่มีใน master"),
    "applicant_prefix": ([APP], ["applicant_prefix"], "HP_COMMON_MASTER (CustomerTitle) ← R_APPLICATION.TITLE", OK, ""),
    "applicant_name": ([APP], ["applicant_name"], "R_APPLICATION.FIRST_NAME", MASK, "ข้อมูลส่วนตัว · ใส่ 'xx' ตาม query ทีม (Public-Zone)"),
    "applicant_surname": ([APP], ["applicant_surname"], "R_APPLICATION.LAST_NAME", MASK, "ข้อมูลส่วนตัว · ใส่ 'xx'"),
    "applicant_citizen_id": ([APP], ["applicant_citizen_id"], "M_CUST_CUSTOMER.ID_CARD_NO", MASK, "ข้อมูลส่วนตัว · ใส่ 'xx'"),
    "applicant_mobile_no": ([APP], ["applicant_mobile_no"], "M_CUST_PHONE_NO.NUMBER (P02 มือถือ · active)", MASK,
                            "ข้อมูลส่วนตัว · ใส่ 'xx' · ถ้าจะเปิดใช้ ต้องเอามือถือล่าสุดเบอร์เดียว [แก้ 1] ไม่งั้นเบิ้ล"),
    "applicant_address_regis": ([APP], ["applicant_address_regis"], "M_CUST_ADDRESS (AD02)", MASK, "ข้อมูลส่วนตัว · ใส่ 'xxx'"),
    "applicant_address_current": ([APP], ["applicant_address_current"], "M_CUST_ADDRESS (AD01)", MASK, "ข้อมูลส่วนตัว · ใส่ 'xxx'"),
    "applicant_address_delivery": ([APP], ["applicant_address_delivery"], "M_CUST_ADDRESS (AD04)", MASK, "ข้อมูลส่วนตัว · ใส่ 'xxx'"),
    "applicant_monthly_income": ([], [], "M_CUST_OCCUPATION (SALARY + OVERTIME + OTHER_INCOME)", NOTLOADED, "query ทีม comment ไว้ (นอกขอบเขต) · มีใน ITOS 1 แถวต่อลูกค้า · ข้อมูลการเงินส่วนบุคคล ถ้าจะเพิ่มควรตกลงเรื่อง PDPA ก่อน"),
    "applicant_monthly_expense": ([], [], "M_CUST_OCCUPATION (HOUSE / CAR / CREDIT_CARD / OTHER / NCB)", NOTLOADED, "query ทีม comment ไว้ (นอกขอบเขต) · ข้อมูลการเงินส่วนบุคคล ถ้าจะเพิ่มควรตกลงเรื่อง PDPA ก่อน"),
    "credit_score": ([APP], ["credit_score"], "R_APPLICATION.SCORING_TOTAL", NOTEXIST,
                     "ว่างทั้งตารางที่ ITOS · R_APP_SCORING / R_CONT_SCORING มี 0 แถว → ไม่มีคะแนน EGG ใน ITOS (ต้องหาจากระบบอื่น)"),
    "guarantor_prefix": ([APP], ["guarantor_prefix"], "–", MASK, "ใส่ 'xx' ตาม query ทีม · ITOS ไม่มีข้อมูลผู้ค้ำ (สำรวจ ก.ย. 2026)"),
    "guarantor_name": ([APP], ["guarantor_name"], "–", MASK, "ใส่ 'xx' · ITOS ไม่มีข้อมูลผู้ค้ำ"),
    "guarantor_surname": ([APP], ["guarantor_surname"], "–", MASK, "ใส่ 'xx' · ITOS ไม่มีข้อมูลผู้ค้ำ"),
    "guarantor_citizen_id": ([APP], ["guarantor_citizen_id"], "–", MASK, "ใส่ 'xx' · ITOS ไม่มีข้อมูลผู้ค้ำ"),
    "guarantor_address_regis": ([APP], ["guarantor_address_regis"], "–", MASK, "ใส่ 'xx' · ITOS ไม่มีข้อมูลผู้ค้ำ"),
    "guarantor_address_current": ([APP], ["guarantor_address_current"], "–", MASK, "ใส่ 'xx' · ITOS ไม่มีข้อมูลผู้ค้ำ"),
    "guarantor_address_delivery": ([APP], ["guarantor_address_delivery"], "–", MASK, "ใส่ 'xx' · ITOS ไม่มีข้อมูลผู้ค้ำ"),
    "application_status_id": ([APP], ["application_status_id"], "R_APPLICATION.STATUS", OK,
                              "รหัสตัวอักษร: R ไม่อนุมัติ · O เสร็จสมบูรณ์ · C1 ยกเลิกใบคำขอ · C2 ยกเลิกหลังอนุมัติ · AW รอเปิดสัญญา · AE อยู่ระหว่างบันทึก · W รอพิจารณา (HP_COMMON_MASTER AppStatus)"),
    "application_status_description": ([APP], ["application_status_description"], "HP_COMMON_MASTER (AppSubStatus) ← R_APPLICATION.SUB_STATUS", PART,
                                       "เป็นคำอธิบายของ sub status · สถานะ O (515k ใบ) ไม่มี sub status → ว่าง · ถ้าต้องการคำอธิบายระดับสถานะ ใช้ AppStatus แทนได้"),
    "approve_date": ([APP], ["approve_date"], "R_APPLICATION.APPROVE_CREATEDATE", EMPTY,
                     "ว่างทั้งตารางที่ ITOS · ทางเลือก: R_APP_APPROVEL ที่ CA_STATUS_CODE = DV มี CREATE_DATE 571,899 ใบ (น่าจะเป็นอนุมัติ — รอทีมยืนยัน)"),
    "reject_date": ([APP], ["reject_date"], "R_APPLICATION_TRACK max(CREATE_DATE) สถานะ R", OK, "มีเฉพาะใบที่ถูกปฏิเสธ"),
    "cancle_date": ([APP], ["cancle_date"], "R_APPLICATION_TRACK max(CREATE_DATE) สถานะ C1 / C2", OK, "มีเฉพาะใบที่ถูกยกเลิก"),
    "approve_reason": ([APP], ["approve_reason"], "R_APPLICATION.APPROVE_REASON_DESC + APPROVE_REMARK", EMPTY,
                       "ว่างทั้งตารางที่ ITOS · R_APP_APPROVEL.MEMO ของ DV ก็ว่างเกือบทั้งหมด"),
    "reject_reason": ([APP], ["reject_reason"], "R_APPLICATION.ANALYST_REASON_DESC + APPROVE_REASON_DESC", EMPTY,
                      "ว่างทั้งตารางที่ ITOS · R_APP_APPROVEL.MEMO ของ RJ ก็ว่างเกือบทั้งหมด · query ทีมใช้ APPROVE_REASON_DESC ในเหตุผลปฏิเสธ น่าจะผิดคอลัมน์"),
    "cancle_reason": ([APP], ["cancle_reason"], "R_APPLICATION.CANCEL_CODE + CANCEL_REMARK", OK,
                      "มีเฉพาะใบที่ยกเลิก · CANCEL_CODE ว่างทั้งตาราง จึงเป็นข้อความจาก CANCEL_REMARK · [แก้ 5] ใช้ concat ไม่ให้ NULL ทั้งค่า"),
    "application_model": ([APP], ["application_model"], "M_Model.NAME_THA ← INTERFACE_QUOTATIONS.PRODUCT_SERIES (active ล่าสุด)", OK,
                          "[แก้ 2][แก้ 3] · 98,371 ใบไม่มีใบเสนอราคา active → ว่าง"),
    "application_model_brand": ([APP], ["application_model_brand"], "M_Model.BRAND_CODE", OK, "เช่น Apple · OPPO · Vivo · XIAOMI"),
    "approve_model": ([PF], ["approve_model"], "M_MODEL.MODEL_NAME ← M_ASSET_OTHER ← R_CONT_ASSET", OK, "เครื่องที่อนุมัติจริงตามสัญญา"),
    "approve_model_brand": ([PF], ["approve_model_brand"], "M_BRAND.BRAND_CODE ← M_MODEL.BRAND_ID", OK, ""),
    "contract_id": ([PF], ["contract_id"], "R_CONTRACT.CONTRACT_ID", OK, "PK ของ Ufund_Portfolio"),
    "contract_no": ([PF], ["contract_no"], "R_CONTRACT.CONT_CODE", OK, ""),
    "contract_status_id": ([PF], ["contract_status_id"], "R_CONTRACT.STATUS + ' ' + SUB_STATUS", OK, "เป็นข้อความ เช่น ACT 201 (ไม่ใช่ int ตาม design)"),
    "contract_status_desc": ([PF], ["contract_status_desc"], "คำนวณ (query ทีม)", OK,
                             "Write Off (sub 208) · Terminate · Close · ACT → Current / OD1–OD6 (วันค้าง ÷ 30 · ≥ 180 = OD6) / No Data · ไม่มี debtsale (ITOS ไม่มีรหัสขายหนี้) · ภาพ ณ as_of_date"),
    "installment_per_period": ([PF], ["installment_per_period"], "CASH_RECEIVE_T_Contract.Contract_InstallmentPerPeriod", OK, ""),
    "total_outstanding": ([PF], ["total_outstanding"], "Σ CASH_RECEIVE_Installment_Detail (Principal + Vat + Interest)", OK, ""),
    "total_principle": ([PF], ["total_principle"], "Σ Installment_Detail.InsD_Principal", OK, ""),
    "total_interest": ([PF], ["total_interest"], "Σ Installment_Detail.InsD_Interest", OK, ""),
    "total_vat": ([PF], ["total_vat"], "Σ Installment_Detail.InsD_Vat", OK, ""),
    "total_number_of_period": ([PF], ["total_number_of_period"], "CASH_RECEIVE_T_Contract.Contract_TotalPeriod", OK, ""),
    "paid_outstanding": ([PF], ["paid_outstanding"], "CASH_RECEIVE_Installment.Ins_InstallmentReceived", OK, ""),
    "paid_principle": ([PF], ["paid_principle"], "CASH_RECEIVE_Installment.Ins_PrincipalReceived", OK, ""),
    "paid_interest": ([PF], ["paid_interest"], "CASH_RECEIVE_Installment.Ins_InterestReceived", OK, ""),
    "paid_vat": ([PF], ["paid_vat"], "CASH_RECEIVE_Installment.Ins_VatReceived", OK, ""),
    "paid_number_of_period": ([PF], ["paid_number_of_period"], "นับงวดใน Installment_Detail ที่ InsD_InstallmentBalance = 0", OK, ""),
    "remaining_outstanding": ([PF], ["remaining_outstanding"], "Σ Installment_Detail งวดที่ Balance > 0 (Principal + Vat + Interest)", OK, ""),
    "remaining_principle": ([PF], ["remaining_principle"], "Σ Installment_Detail.InsD_Principal งวดที่ Balance > 0", OK, ""),
    "remaining_interest": ([PF], ["remaining_interest"], "Σ Installment_Detail.InsD_Interest งวดที่ Balance > 0", OK, ""),
    "remaining_vat": ([PF], ["remaining_vat"], "Σ Installment_Detail.InsD_Vat งวดที่ Balance > 0", OK, ""),
    "remaining_number_of_period": ([PF], ["remaining_number_of_period"], "นับงวดใน Installment_Detail ที่ Balance > 0", OK, ""),
    "period_due_date": ([PF], ["period_due_date"], "CASH_RECEIVE_Installment.Ins_NextDueDate", OK,
                        "วันครบกำหนดงวดถัดไป (ไม่ใช่ทุกงวด) · ว่างเมื่อปิด / ไม่มีงวดค้าง"),
    "cumulative_penalty_amt": ([PF], ["cumulative_penalty_amt"], "CASH_RECEIVE_Installment.Ins_PenaltyTotalAmount", OK, ""),
    "cumulative_follow_up_amt": ([PF], ["cumulative_follow_up_amt"], "Σ Installment_Detail.InsD_LetterFee_Amount", OK, "ค่าติดตาม = ค่าจดหมายทวงถาม (LetterFee)"),
    "cumulative_penalty_amt_actual": ([PF], ["cumulative_penalty_amt_actual"], "CASH_RECEIVE_Installment.Ins_PenaltyTotalReceived", OK, ""),
    "cumulative_follow_up_amt_actual": ([PF], ["cumulative_follow_up_amt_actual"], "Σ Installment_Detail.InsD_LetterFee_Received", OK, ""),
    "contract_close_date": ([PF], ["contract_close_date"], "R_CONTRACT.CONTRACT_CLOSED_DATE", OK, "มีเฉพาะสัญญาที่ปิด · ชนิด datetime2 (มีเวลา)"),
    "writeoff_date": ([], [], "CASH_RECEIVE_T_Contract.Contract_WriteOff_Date", NOTLOADED, "query ทีม comment ไว้ (นอกขอบเขต) · บรรทัดเดิมอ้าง c.Contract_WriteOff_Date (R_CONTRACT ไม่มีคอลัมน์นี้) · ตัวจริงอยู่ CASH_RECEIVE_T_Contract"),
    "debtsale_date": ([], [], "–", NOTEXIST, "ITOS ไม่มีรหัส / วันที่ขายหนี้ (สำรวจ 26 พ.ย. 2026)"),
}

EXTRA = [  # คอลัมน์ที่มีในตารางแต่ไม่อยู่ใน design
    ("app_in", "application_sub_status_id", "nvarchar", "รหัส sub status ของใบสมัคร", APP, "R_APPLICATION.SUB_STATUS", PART, "ใช้คู่กับ application_status_id · สถานะ O ไม่มี sub status"),
    ("app_in", "product_series", "nvarchar", "รหัสรุ่นสินค้า (บาร์โค้ด) ในใบเสนอราคา", APP, "INTERFACE_QUOTATIONS.PRODUCT_SERIES (active ล่าสุด)", OK, "ใช้หา application_model / brand"),
]


def typ(c):
    name, t, ln, prec, scale = c[0], c[1], c[2], c[3], c[4]
    if t in ("nvarchar", "nchar"):
        return f"{t}({'max' if ln == -1 else ln // 2})"
    if t in ("varchar", "char"):
        return f"{t}({ln})"
    if t == "decimal":
        return f"decimal({prec},{scale})"
    return t


def main():
    prof = json.load(open(PROFILE, encoding="utf-8"))
    cols = {f"Operation.{t}": {c[0]: c for c in v["cols"]} for t, v in prof.items()}
    totals = {f"Operation.{t}": v["total"] for t, v in prof.items()}

    shutil.copyfile(SRC, OUT)
    wb = openpyxl.load_workbook(OUT)
    ws = wb.active
    ws.title = "data_dict"
    head_fill = PatternFill("solid", fgColor="CFE2F3")
    new_fill = PatternFill("solid", fgColor="FFF2CC")              # หัวคอลัมน์ที่เพิ่ม
    thin = Side(style="thin")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    font, bold = Font(name="Arial"), Font(name="Arial", bold=True)
    wrap = Alignment(wrap_text=True, vertical="top")
    st_fill = {OK: "D9EAD3", PART: "FFF2CC", EMPTY: "F4CCCC", NOTEXIST: "F4CCCC", MASK: "EFEFEF", NOTLOADED: "FCE5CD"}

    new_heads = ["table_on_250", "column_on_250", "type_on_250", "filled_rows", "total_rows", "filled_%", "source_itos", "status", "note_26_nov_2026"]
    for i, h in enumerate(new_heads):
        c = ws.cell(row=1, column=9 + i, value=h)
        c.font, c.fill, c.border, c.alignment = bold, new_fill, border, wrap
    for i in range(1, 9):
        ws.cell(row=1, column=i).font = bold

    def fill_row(r, tables, colnames, src, status, note):
        tcell = "\n".join(f"[Public-Zone].{t}" for t in tables) or "–"
        ccell = "\n".join(colnames) or "–"
        types, filled, total = [], [], []
        for t, cn in zip(tables, colnames):
            c = cols.get(t, {}).get(cn)
            if c:
                types.append(typ(c))
                filled.append(c[5])
                total.append(totals[t])
        vals = [tcell, ccell, "\n".join(types) or "–",
                filled[0] if len(filled) == 1 else ("\n".join(f"{x:,}" for x in filled) if filled else None),
                total[0] if len(total) == 1 else ("\n".join(f"{x:,}" for x in total) if total else None),
                None, src, status, note]
        for i, v in enumerate(vals):
            c = ws.cell(row=r, column=9 + i, value=v)
            c.font, c.border, c.alignment = font, border, wrap
        if len(filled) == 1:                                           # % เป็นสูตร (ตามคู่มือ: ไม่ hardcode ผลคำนวณ)
            ws.cell(row=r, column=14, value=f"=IF(M{r}=0,0,L{r}/M{r})").number_format = "0.0%"
        ws.cell(row=r, column=12).number_format = "#,##0"
        ws.cell(row=r, column=13).number_format = "#,##0"
        ws.cell(row=r, column=16).fill = PatternFill("solid", fgColor=st_fill.get(status, "FFFFFF"))

    last = 1
    for r in range(2, ws.max_row + 1):
        f = ws.cell(row=r, column=3).value
        if not f:
            continue
        last = r
        if f in MAP:
            fill_row(r, *MAP[f])
        else:
            fill_row(r, [], [], "–", "?", "ไม่พบใน mapping")
    no = int(ws.cell(row=last, column=1).value or last - 1)
    for k, (cycle, field, dtype, desc, table, src, status, note) in enumerate(EXTRA, 1):
        r = last + k
        for i, v in enumerate([no + k, cycle, field, dtype, None, desc, None, "เพิ่มใหม่ (มีในตารางแต่ไม่อยู่ใน design)"]):
            c = ws.cell(row=r, column=1 + i, value=v)
            c.font, c.border, c.alignment = font, border, wrap
        fill_row(r, [table], [field], src, status, note)
    r0 = last + len(EXTRA)
    for k, (field, desc, tbls, cn) in enumerate([("loaded_at", "เวลา build ตาราง", [APP, PF], ["loaded_at", "loaded_at"]),
                                                   ("as_of_date", "วันที่ใช้คำนวณสถานะ OD / อายุหนี้", [PF], ["as_of_date"])], 1):
        r = r0 + k
        for i, v in enumerate([no + len(EXTRA) + k, "n/a", field, "datetime2" if field == "loaded_at" else "date", None, desc, None, "เพิ่มใหม่ (ทดแทน extract_date)"]):
            c = ws.cell(row=r, column=1 + i, value=v)
            c.font, c.border, c.alignment = font, border, wrap
        fill_row(r, tbls, cn, "วันที่ / เวลา build บน 250", OK, "")

    widths = {"I": 30, "J": 30, "K": 16, "L": 13, "M": 13, "N": 9, "O": 48, "P": 15, "Q": 70}
    for k, w in widths.items():
        ws.column_dimensions[k].width = w
    ws.freeze_panes = "D2"
    ws.auto_filter.ref = f"A1:Q{ws.max_row}"

    # sheet สรุป
    s = wb.create_sheet("summary", 0)
    rows = [
        ("UFUND data dictionary (ฉบับแก้ไข 26 พ.ย. 2026)", ""),
        ("ต้นฉบับ", "ufund portfilio table design.xlsx (ทีม UFUND) · คอลัมน์ A–H คงเดิม · I–Q เพิ่มจากของจริงบน 250"),
        ("เครื่อง", "192.168.43.250,18963 (CI-SRV\\DWH) · ฐาน Public-Zone"),
        ("ตาราง 1", f"[Public-Zone].{APP} · 1 แถวต่อ 1 ใบสมัคร (PK application_id) · {totals[APP]:,} แถว"),
        ("ตาราง 2", f"[Public-Zone].{PF} · 1 แถวต่อ 1 สัญญา (PK contract_id) · {totals[PF]:,} แถว · join กับตาราง 1 ด้วย application_id"),
        ("ที่มา", "ITOS (ILOAN_DATASOURCE ผ่าน linked server บน K2) · query ของทีม UFUND แก้ไม่ให้เบิ้ล · ขั้นตอนใน migrate_oper_ufund\\README.md"),
        ("รอบข้อมูล", "โหลดครั้งเดียว 26 พ.ย. 2026 (ยังไม่ตั้งรีเฟรชอัตโนมัติ) · ดู loaded_at / as_of_date"),
        ("", ""),
        ("สถานะ", "ความหมาย"),
        (OK, "มีข้อมูลจาก ITOS"),
        (PART, "มีบางแถว (ดู note)"),
        (MASK, "ข้อมูลส่วนตัว ใส่ 'xx' ตาม query ทีม เพราะเป็น Public-Zone"),
        (EMPTY, "คอลัมน์มีใน ITOS แต่ว่างทั้งตาราง"),
        (NOTEXIST, "ไม่มีข้อมูลนี้ใน ITOS"),
        (NOTLOADED, "อยู่ใน design แต่ไม่อยู่ใน query ของทีม (ทำตาม query) · มีใน ITOS ถ้าต้องการค่อยเพิ่ม"),
    ]
    for i, (a, b) in enumerate(rows, 1):
        ca, cb = s.cell(row=i, column=1, value=a), s.cell(row=i, column=2, value=b)
        ca.font, cb.font = (Font(name="Arial", bold=True, size=13) if i == 1 else bold), font
        if a in st_fill:
            ca.fill = PatternFill("solid", fgColor=st_fill[a])
        if a == "สถานะ":
            ca.fill = cb.fill = head_fill
            cb.font = bold
    n0 = len(rows) + 2
    s.cell(row=n0, column=1, value="สรุปตามสถานะ").font = bold
    for k, stv in enumerate([OK, PART, MASK, EMPTY, NOTEXIST, NOTLOADED], 1):
        s.cell(row=n0 + k, column=1, value=stv).font = font
        s.cell(row=n0 + k, column=1).fill = PatternFill("solid", fgColor=st_fill[stv])
        c = s.cell(row=n0 + k, column=2, value=f'=COUNTIF(data_dict!P:P,A{n0 + k})')
        c.font = font
    s.cell(row=n0 + 7, column=1, value="รวมฟิลด์").font = bold
    s.cell(row=n0 + 7, column=2, value=f"=SUM(B{n0 + 1}:B{n0 + 6})").font = bold
    s.column_dimensions["A"].width = 20
    s.column_dimensions["B"].width = 110
    wb.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
