# -*- coding: utf-8 -*-
"""
เติมสรุปลงคอลัมน์ remark (H) ของไฟล์เดิม "ufund portfilio table design.xlsx" (ผู้ใช้ขอ 26 พ.ย. 2026)
ต่อท้ายข้อความเดิมของทีม · ไม่ทับ · รันซ้ำได้ (แทนเฉพาะส่วน [26/11/2026])
สำรองไฟล์เดิมไว้ที่ _out\\backup_ufund_portfilio_table_design.xlsx ก่อนแก้
"""
import os
import re
import shutil

import openpyxl
from openpyxl.styles import Alignment

from make_data_dictionary import EMPTY, MAP, MASK, NOTEXIST, NOTLOADED, OK, PART, SRC

HERE = os.path.dirname(os.path.abspath(__file__))
BACKUP = os.path.join(HERE, "_out", "backup_ufund_portfilio_table_design.xlsx")
TAG = "[26/11/2026]"

WORD = {OK: "มี", PART: "มี (บางแถว)", EMPTY: "มีคอลัมน์แต่ว่าง (ITOS ไม่มีค่า)", NOTEXIST: "ไม่มี (ITOS ไม่มีข้อมูลนี้)",
        MASK: "ซ่อนเป็น 'xx'", NOTLOADED: "ไม่มี (ไม่อยู่ใน query ทีม)"}

# ความเข้าใจเดิมใน design ที่ไม่ตรงกับข้อมูลจริง
FIX = {
    "extract_date": "ไม่มีคอลัมน์ชื่อนี้ · ใช้ as_of_date (Portfolio) และ loaded_at (ทั้งสองตาราง) แทน · ตอนนี้โหลดครั้งเดียว ยังไม่ปั้มรายเดือน",
    "product_id": "ไม่ใช่ตัวเลข 1/2/3/4 · เป็นข้อความ LOAN_PRODUCT_ID-LOAN_TYPE_ID และทุกใบเป็น HP6-HP ค่าเดียว",
    "application_branch_id": "ค่านี้คือ BRANCH_ID ไม่ใช่รหัสสาขา · ต้อง join ตารางสาขาด้วย BRANCH_ID (query เดิมได้ชื่อสาขาผิด / ว่าง)",
    "credit_score": "ไม่มีคะแนน EGG ใน ITOS (SCORING_TOTAL ว่างทั้งตาราง · ตารางคะแนน 0 แถว) · ต้องหาจากระบบอื่น",
    "guarantor_prefix": "ITOS ไม่มีข้อมูลผู้ค้ำ",
    "application_status_id": "ไม่ใช่ตัวเลข 1/2/3/4 · เป็นรหัสตัวอักษร R / O / C1 / C2 / AW / AE / W",
    "application_status_description": "ไม่ใช่ approve / reject / cancel · เป็นคำอธิบาย sub status (เช่น ไม่ผ่านเงื่อนไขบริษัท) · สถานะ O (เสร็จสมบูรณ์) ไม่มีคำอธิบาย",
    "approve_date": "ITOS ไม่ได้เก็บวันอนุมัติในใบสมัคร · อาจใช้วันที่ผลพิจารณา DV ใน R_APP_APPROVEL ได้ (รอทีมยืนยันว่า DV = อนุมัติ)",
    "approve_reason": "ITOS ไม่มีเหตุผลอนุมัติ (ทั้งในใบสมัครและผลพิจารณา)",
    "reject_reason": "ITOS ไม่มีเหตุผลปฏิเสธ · query เดิมใช้ APPROVE_REASON_DESC ในเหตุผลปฏิเสธ น่าจะผิดคอลัมน์",
    "cancle_reason": "มีแค่ข้อความ CANCEL_REMARK (CANCEL_CODE ว่างทั้งตาราง)",
    "application_model": "เป็นรุ่นจากใบเสนอราคา (ตอนสมัคร) · 98,371 ใบไม่มีใบเสนอราคา active",
    "contract_status_id": "ไม่ใช่ตัวเลข 45/46/47 · เป็นข้อความ STATUS + SUB_STATUS เช่น ACT 201",
    "contract_status_desc": "ไม่มี debtsale (ITOS ไม่มีรหัสขายหนี้) · Overdue เป็น OD1–OD6 ตามวันค้าง ÷ 30 (≥ 180 วัน = OD6) ณ as_of_date",
    "period_due_date": "ไม่ใช่วันครบกำหนดทุกเดือน · เป็นวันครบกำหนดงวดถัดไปงวดเดียว (ว่างเมื่อปิด / ไม่มีงวดค้าง)",
    "cumulative_follow_up_amt": "ค่าติดตาม = ค่าจดหมายทวงถาม (LetterFee) ในรายละเอียดงวด",
    "cumulative_follow_up_amt_actual": "ค่าติดตาม = ค่าจดหมายทวงถาม (LetterFee) ที่รับชำระแล้ว",
    "contract_close_date": "เป็นวันที่ + เวลา (datetime) ไม่ใช่ date",
    "writeoff_date": "query เดิม comment ไว้ว่า c.Contract_WriteOff_Date แต่ R_CONTRACT ไม่มีคอลัมน์นี้ · ตัวจริงอยู่ CASH_RECEIVE_T_Contract.Contract_WriteOff_Date",
    "debtsale_date": "ITOS ไม่มีข้อมูลขายหนี้",
}
for g in ("guarantor_name", "guarantor_surname", "guarantor_citizen_id", "guarantor_address_regis", "guarantor_address_current", "guarantor_address_delivery"):
    FIX[g] = FIX["guarantor_prefix"]
FLOAT_AS_DECIMAL = {"installment_per_period", "total_outstanding", "total_principle", "total_interest", "total_vat", "paid_outstanding", "paid_principle",
                    "paid_interest", "paid_vat", "remaining_outstanding", "remaining_principle", "remaining_interest", "remaining_vat",
                    "cumulative_penalty_amt", "cumulative_follow_up_amt", "cumulative_penalty_amt_actual", "cumulative_follow_up_amt_actual"}


def remark_for(field):
    tables, cols, _src, status, _note = MAP[field]
    where = " · ".join(f"{t.split('.')[-1]}.{c}" for t, c in zip(tables, cols))
    txt = f"{TAG} {WORD[status]}" + (f": {where}" if where and status != NOTLOADED else "")
    fixes = [FIX[field]] if field in FIX else []
    if field in FLOAT_AS_DECIMAL:
        fixes.append("ชนิดจริงเป็น decimal ไม่ใช่ float")
    if fixes:
        txt += "\nแก้ความเข้าใจ: " + " · ".join(fixes)
    return txt


def main():
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    if not os.path.exists(BACKUP):
        shutil.copyfile(SRC, BACKUP)
    wb = openpyxl.load_workbook(SRC)
    ws = wb.active
    n = nfix = 0
    for r in range(2, ws.max_row + 1):
        f = ws.cell(row=r, column=3).value
        if f not in MAP:
            continue
        c = ws.cell(row=r, column=8)
        old = re.split(r"\n?\[26/11/2026\]", c.value or "")[0].rstrip()
        new = remark_for(f)
        c.value = (old + "\n" + new) if old else new
        c.alignment = Alignment(wrap_text=True, vertical="top")
        n += 1
        nfix += "แก้ความเข้าใจ" in new
    wb.save(SRC)
    print(f"เติม remark {n} แถว · มีแก้ความเข้าใจ {nfix} แถว · สำรองไว้ {BACKUP}")


if __name__ == "__main__":
    main()
