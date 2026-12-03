# -*- coding: utf-8 -*-
"""
แม็ปฟิลด์ใน "ufund portfilio table design.xlsx" (ผู้ใช้ส่งให้ 26 พ.ย. 2026) → ตาราง/คอลัมน์ใน ITOS
→ D:\\SSOT_TEST\\03_docs\\UFUND_Portfolio_ITOS_Mapping.xlsx (คอลัมน์เดิม 8 ช่อง + itos_source · fill · status · note)

    python portfolio_field_map.py [ไฟล์ต้นแบบ.xlsx]     ค่าเริ่มต้น C:\\Users\\Sapon.S\\Downloads\\ufund portfilio table design.xlsx

ที่มาของตัวเลข (สำรวจ 26 พ.ย. 2026 · อ่านอย่างเดียว · ผ่าน linked server ILOAN_DATASOURCE บนเครื่อง K2)
  fill % = ค่าไม่ว่าง · (p) จาก profile ใน vault 11_DB_Catalog/UFUND - ITOS (20k แถว) · (s) ตัวอย่าง 300 แถวจากฐาน · (t) ทั้งตาราง
  R_APPLICATION 1,249,328 ใบ (LOAN_PRODUCT_ID = HP6 ทั้งหมด) · R_CONTRACT 514,140 สัญญา · R_APP_CALL_EGG 1,150,970
  ITOS_STAGE_CONTRACT_BASE 401,696 สัญญา (ภาพปัจจุบัน) · ITOS_COLLECTION_DETAIL_EOM 14 เดือน (2025-09-30 → 2026-10-31)
status:  ✓ มี (ใช้ได้ตรง)  ·  ~ ต้องคำนวณ/ประกอบ/เลือกแถว  ·  ? ต้องยืนยันกับทีม UFUND  ·  ✗ ไม่มีใน ITOS
"""
import sys

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

SRC = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\Sapon.S\Downloads\ufund portfilio table design.xlsx"
OUT = r"D:\SSOT_TEST\03_docs\UFUND_Portfolio_ITOS_Mapping.xlsx"

A, T, CD, EOM, ST = "dbo.R_APPLICATION", "dbo.R_APPLICATION_TRACK", "dbo.ITOS_COLLECTION_DETAIL", "dbo.ITOS_COLLECTION_DETAIL_EOM", "dbo.ITOS_STAGE_CONTRACT_BASE"
# field_name: (itos_source, fill, status, note)
MAP = {
 "extract_date": ("(ใส่เองตอนดึง) · ภาพสิ้นเดือน: " + EOM + ".AsOfDate", "100% (p)", "~",
                  "ITOS มีภาพสิ้นเดือน 14 เดือน · ⚠ ITOS_COLLECTION_DETAIL.EXTRACT_DATE = วันเปิดสัญญา (cohort) ไม่ใช่ as-of · วันโหลดคือ CREATE_DATE"),
 "application_id": (A + ".APPLICATION_ID", "100% (s)", "✓", "1,249,328 ใบสมัคร"),
 "application_no": (A + ".APP_CODE", "100% (s)", "✓", ""),
 "product_id": (A + ".LOAN_PRODUCT_ID (+ LOAN_TYPE_ID)", "100% (t)", "✓", "ITOS มีค่าเดียว HP6 (LOAN_TYPE_ID = HP) ทั้ง 1.25M ใบ · UFUND Student อยู่ K2"),
 "product_name": ("dbo.HP_COMMON_MASTER (MASTER_TYPE_ID = 'LoanProduct') .NAME_THA", "100% (t)", "✓", "HP6 = สินเชื่อเช่าซื้อสินค้า (โทรศัพท์ Tablet เครื่องใช้ไฟฟ้า อื่นๆ) → 'personal' · 'student' มาจาก K2"),
 "application_date": (A + ".DOCUMENT_DATE (หรือ CREATE_DATE)", "100% (s)", "?", "ต้องยืนยันว่าวันสมัคร = DOCUMENT_DATE หรือ CREATE_DATE"),
 "application_branch_id": (A + ".COMP_BRANCH_CODE", "100% (s)", "?", "รหัสหลากหลาย (เช่น 1272 · 331 · 159) น่าจะเป็นรหัสร้าน · ต้องยืนยันว่าเป็นรหัสสาขา BNN / ร้านค้า"),
 "application_branch_name": ("dbo.HP_COMMON_BRANCH.COMPANY_BRANCH_NAME (join COMPANY_BRANCH_CODE)", "", "?", "ยังไม่ได้ทดสอบ join · ทางเลือก: master สาขาของ ITEC"),
 "applicant_prefix": (A + ".TITLE · dbo.M_CUST_CUSTOMER.TITLE_ID", "100% (s)", "✓", "TITLE_ID → HP_COMMON_MASTER 'CustomerTitle' (241 รหัส)"),
 "applicant_name": (A + ".FIRST_NAME · M_CUST_CUSTOMER.FIRST_NAME", "100% (p)", "✓", ""),
 "applicant_surname": (A + ".LAST_NAME · M_CUST_CUSTOMER.LAST_NAME", "100% (p)", "✓", ""),
 "applicant_citizen_id": ("dbo.M_CUST_CUSTOMER.ID_CARD_NO (join R_APPLICATION.CUSTOMER_ID)", "100% (p)", "✓",
                          "ลูกค้าเดิมสมัครใหม่ได้ CUSTOMER_CODE ใหม่ → นับคนด้วยเลขบัตร"),
 "applicant_mobile_no": ("dbo.M_CUST_PHONE_NO.NUMBER · PHONE_NO_TYPE_ID = 'P02' (มือถือ)", "100% (p)", "~", "หลายเบอร์ต่อคน → เลือก P02 ที่ ACTIVE · P01 บ้าน · P03 ที่ทำงาน · P04 ฉุกเฉิน (HP_COMMON_MASTER 'PhoneNoType')"),
 "applicant_address_regis": ("dbo.M_CUST_ADDRESS · ADDRESS_TYPE_ID = 'AD02'", "1.25M แถว (t)", "~",
                             "ประกอบจาก HOUSE_NO · VILLAGE_NO · SOI · ROAD + รหัสตำบล/อำเภอ/จังหวัด · AD01 ปัจจุบัน · AD02 ทะเบียนบ้าน/ภพ.20 · AD03 ที่ทำงาน · AD04 จัดส่งเอกสาร · AD05 ภพ.20 (ยืนยันจาก HP_COMMON_MASTER 'AddressType')"),
 "applicant_address_current": ("dbo.M_CUST_ADDRESS · ADDRESS_TYPE_ID = 'AD01'", "1.25M แถว (t)", "~", "เหมือนข้างบน"),
 "applicant_address_delivery": ("dbo.M_CUST_ADDRESS · ADDRESS_TYPE_ID = 'AD04'", "1.25M แถว (t)", "~", "เหมือนข้างบน"),
 "applicant_monthly_income": ("dbo.M_CUST_OCCUPATION.SALARY (+ OVERTIME · OTHER_INCOME)", "SALARY 100% · OTHER_INCOME 0% (s)", "✓",
                              "สัญญาที่อนุมัติแล้วมี " + ST + ".INCOME ด้วย"),
 "applicant_monthly_expense": ("dbo.M_CUST_OCCUPATION: OTHER_EXPENSE + HOUSE_PAYMENT + CAR_PAYMENT + CREDIT_CARD_PAYMENT", "100% (s)", "~",
                               "ไม่มีช่องรวม → บวกเอง · NCB_DEBT ว่าง"),
 "credit_score": ("dbo.R_APP_CALL_EGG.EGG_CREDIT_LIMIT (APP_ID) · " + ST + ".CREDIT_SCORING", "100% (s)", "?",
                  "ค่าที่เจอเป็น 'วงเงิน' บาท (100,000 · 48,900 · 29,900) ไม่ใช่คะแนน · CREDIT_SCORING ค่าเดียวกัน · คะแนนจริงอาจอยู่ใน SEND_EGG_RESPONSE (ยังไม่ได้เปิดดู) · R_APPLICATION.SCORING_GRADE ว่าง"),
 "guarantor_prefix": ("dbo.R_APP_GUARANTOR (ว่าง)", "0 แถว (t)", "✗", "สินเชื่อมือถือใน ITOS ไม่มีผู้ค้ำ · ผู้ค้ำ (UFUND Student) อยู่ K2"),
 "guarantor_name": ("dbo.R_APP_GUARANTOR (ว่าง) · " + CD + ".GUARANTOR_NAME", "0%", "✗", "เหมือนข้างบน"),
 "guarantor_surname": ("—", "", "✗", "เหมือนข้างบน"),
 "guarantor_citizen_id": ("—", "", "✗", "เหมือนข้างบน"),
 "guarantor_address_regis": ("—", "", "✗", "เหมือนข้างบน"),
 "guarantor_address_current": ("—", "", "✗", "เหมือนข้างบน"),
 "guarantor_address_delivery": ("—", "", "✗", "เหมือนข้างบน"),
 "application_status_id": (A + ".STATUS", "100% (t)", "✓", "R 570,079 · O 514,345 · C1 145,979 · AW 14,454 · AE 4,372 · C2 89 · W 10"),
 "application_status_description": ("dbo.HP_COMMON_MASTER (MASTER_TYPE_ID = 'AppStatus') .NAME_THA / NAME_ENG", "100% (t)", "✓",
                                    "AE บันทึกใบคำขอ · W รอพิจารณา · WC รออนุมัติแบบมีเงื่อนไข · AW รอเปิดสัญญา · O เสร็จสมบูรณ์ (Open) · R ไม่อนุมัติ · C1 ยกเลิกใบคำขอ · C2 ยกเลิกหลังอนุมัติ · สถานะย่อย SUB_STATUS → 'AppSubStatus'"),
 "approve_date": (A + ".BOOKING_DATE (มีเฉพาะสถานะ O · C2) · หรือ " + T + ".CREATE_DATE ที่ STATUS = 'O'", "O 100% (t)", "~",
                  "APPROVE_CREATEDATE ว่าง · CONTRACT_DATE มีทุกใบแม้ถูกปฏิเสธ → ใช้ไม่ได้"),
 "reject_date": (T + ".CREATE_DATE ที่ STATUS = 'R'", "570,238 ใบ (t)", "~", "1 แถวต่อใบ · หรือ dbo.R_APP_APPROVEL.CREATE_DATE ที่ CA_STATUS_CODE = 'RJ'"),
 "cancle_date": (T + ".CREATE_DATE ที่ STATUS = 'C1'", "28,469 / 145,979 ใบ (t)", "~", "track มีวันที่ยกเลิกแค่ ~20% ของใบที่สถานะ C1"),
 "approve_reason": ("dbo.R_APP_APPROVEL.CA_STATUS_CODE (DV1–DV8) + MEMO", "100% (s)", "?", "HP_COMMON_CA_STATUS_DESC ชื่อสถานะเป็น NULL → ต้องขอความหมายรหัส"),
 "reject_reason": (A + ".SUB_STATUS → HP_COMMON_MASTER 'AppSubStatus' · R_APP_APPROVEL.CA_STATUS_CODE (RJ/RW) + MEMO", "SUB_STATUS 36% (s)", "~",
                   "R001 = ไม่ผ่านเงื่อนไขบริษัท · รหัส RJ/RW ละเอียดกว่าแต่ชื่อใน HP_COMMON_CA_STATUS_DESC เป็น NULL"),
 "cancle_reason": (A + ".SUB_STATUS → 'AppSubStatus' (C1001–C1004) · CANCEL_REMARK", "SUB_STATUS 36% · REMARK 7% (s)", "~",
                   "C1001 ลูกค้ายกเลิก · C1002 ยกเลิกการขอสินเชื่อ · C1003 ยกเลิกตาม Policy · C1004 ไม่ยื่น Bank Statement"),
 "application_model": ("dbo.V_EGG_PRODUCT.MODEL_NAME (APP_ID)", "100% (s)", "✓", "หรือ R_APP_ASSET → M_ASSET_OTHER (MODEL_ID เป็นรหัส · STORAGE_SIZE · COLOR)"),
 "application_model_brand": ("dbo.V_EGG_PRODUCT.PRODUCT_BAND (APP_ID)", "100% (s)", "✓", "ชื่อคอลัมน์ต้นทางสะกด BAND"),
 "approve_model": ("ext_collection.S_ASSET.ASSET_MODEL (ASSET_CONTRACTNO)", "100% (p)", "✓", "หรือ dbo.ITOS_STAGE_PRODUCT_ASSET.PRODUCT_MODEL"),
 "approve_model_brand": ("ext_collection.S_ASSET.ASSET_BRAND", "100% (p)", "✓", ""),
 "contract_id": ("dbo.R_CONTRACT.CONTRACT_ID", "100% (s)", "✓", "514,140 สัญญา"),
 "contract_no": ("dbo.R_CONTRACT.CONT_CODE · ext_collection.S_CONTRACT.CONTRACT_NO", "100%", "✓", ""),
 "contract_status_id": ("dbo.R_CONTRACT.STATUS + SUB_STATUS → HP_COMMON_MASTER 'ContractStatus' / 'ContractSubStatus'", "100% (t)", "✓",
                        "ACT 491k · CLS 21k · TEM 1.7k · งวดค้าง OD1–OD6 / WO อยู่ใน " + CD + " (เฉพาะสัญญาที่ตามหนี้ 16,742)"),
 "contract_status_desc": ("ประกอบ: R_CONTRACT.SUB_STATUS + " + ST + ".NUMBER_OF_OD_INSTALLMENT", "90% (p)", "~",
                          "SUB_STATUS: 100 ปกติ → Current/Overdue1/2/3 ตามงวดค้าง · 102 ปิดก่อนกำหนด / 103 ปิดปกติ → close · 201 / 214 → terminate · 208 ปิดหนี้สูญ → writeoff (12,631 สัญญา) · debtsale ไม่มีรหัส"),
 "installment_per_period": (ST + ".INSTALLMENT_PER_PERIOD", "100% (p)", "✓", ""),
 "total_outstanding": (ST + ".TOTAL_OUTSTANDING", "100% (p)", "✓", "ชื่อคอลัมน์ในไฟล์ต้นแบบตรงกับตารางชุด ITOS_* เกือบทุกตัว"),
 "total_principle": (ST + ".TOTAL_PRINCIPAL", "100% (p)", "✓", ""),
 "total_interest": (ST + ".TOTAL_INTEREST", "100% (p)", "✓", ""),
 "total_vat": (ST + ".TOTAL_VAT", "100% (p)", "✓", ""),
 "total_number_of_period": (ST + ".NUMBER_OF_PERIOD", "100% (p)", "✓", ""),
 "paid_outstanding": (ST + ".PAID_TOTAL_OUTSTANDING", "90% (p)", "✓", "10% ว่าง = สัญญาที่ยังไม่ถึงงวดแรก [อนุมาน]"),
 "paid_principle": (EOM + ".PAID_TOTAL_PRINCIPAL", "100% (p)", "~", "STAGE ไม่มีคอลัมน์นี้ → ใช้ภาพสิ้นเดือน หรือ TOTAL_PRINCIPAL − REMAINING_PRINCIPAL"),
 "paid_interest": (EOM + ".PAID_TOTAL_INTEREST", "100% (p)", "~", "เหมือนข้างบน"),
 "paid_vat": (ST + ".PAID_TOTAL_VAT", "90% (p)", "✓", ""),
 "paid_number_of_period": (ST + ".PAID_NUMBER_OF_PERIOD", "90% (p)", "✓", ""),
 "remaining_outstanding": (EOM + ".REMAINING_OUTSTANDING · หรือ STAGE: TOTAL − PAID", "100% (p)", "~", ""),
 "remaining_principle": (EOM + ".REMAINING_PRINCIPAL", "100% (p)", "~", ""),
 "remaining_interest": (EOM + ".REMAINING_INTEREST", "100% (p)", "~", ""),
 "remaining_vat": (ST + ".REMAINING_VAT", "90% (p)", "✓", ""),
 "remaining_number_of_period": (ST + ".REMAINING_PERIOD", "90% (p)", "✓", ""),
 "period_due_date": (EOM + ".PERIOD_DUE_DATE (STAGE มีแค่ 6%)", "EOM 100% · STAGE 6% (p)", "~",
                     "ภาพปัจจุบันขาดวันครบกำหนด → ใช้สิ้นเดือน หรือตารางงวด CASH_RECEIVE (ยังไม่ได้เช็ก)"),
 "cumulative_penalty_amt": (EOM + ".PENALTY_AMT (STAGE ว่าง)", "EOM 100% · STAGE 0% (p)", "~", ""),
 "cumulative_follow_up_amt": (ST + ".TOTAL_FOLLOW_UP_AMOUNT · COLLECT_AMT", "90% (p)", "?", "มี 2 คอลัมน์ → ต้องยืนยันว่า 'ค่าติดตาม' คือตัวไหน"),
 "cumulative_penalty_amt_actual": (EOM + ".PENALTY_RECEIVED_SUM", "100% (p)", "~", "เฉพาะภาพสิ้นเดือน"),
 "cumulative_follow_up_amt_actual": (EOM + ".COLLECT_RECEIVED_SUM", "100% (p)", "~", "เฉพาะภาพสิ้นเดือน"),
 "contract_close_date": ("dbo.R_CONTRACT.CONTRACT_CLOSED_DATE", "31% (s)", "✓", "มีค่าเฉพาะสัญญาที่ปิด · ext_cash_receive.H_Contract.Contract_CloseDate แทบว่าง"),
 "writeoff_date": (EOM + ".WRITEOFF_DATE · สัญญาที่ตัดหนี้สูญ = R_CONTRACT.SUB_STATUS '208'", "5,237 แถวใน 14 เดือน (t)", "~", "H_Contract.Contract_WriteOff_Date ว่าง · ต้องเช็กว่า CONTRACT_CLOSED_DATE ของ 208 = วันตัดหนี้สูญไหม"),
 "debtsale_date": ("— (ไม่พบคอลัมน์ / รหัสสถานะขายหนี้)", "", "✗", "ContractSubStatus ไม่มีรหัสขายหนี้ (221/222 = ขายหลักประกัน ใช้กับรถ) · ต้องถามทีม UFUND"),
}


def main():
    wb = load_workbook(SRC)
    ws = wb.active
    thin = Side(style="thin")
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    head = PatternFill("solid", fgColor="CFE2F3")
    color = {"✓": "D9EAD3", "~": "FFF2CC", "?": "FCE5CD", "✗": "F4CCCC"}
    f = Font(name="Arial")
    for j, h in enumerate(["itos_source", "fill (ค่าไม่ว่าง)", "status", "note (ITOS)"], 9):
        c = ws.cell(1, j, h); c.font = f; c.fill = head; c.border = box
    missing = []
    for r in range(2, ws.max_row + 1):
        fld = ws.cell(r, 3).value
        if not fld:
            continue
        m = MAP.get(str(fld).strip())
        if not m:
            missing.append(fld); continue
        for j, v in enumerate(m, 9):
            c = ws.cell(r, j, v or None); c.font = f; c.border = box
            c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.cell(r, 11).fill = PatternFill("solid", fgColor=color[m[2]])
        ws.cell(r, 11).alignment = Alignment(horizontal="center", vertical="top")
    for col, w in zip("IJKL", [52, 22, 8, 70]):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "D2"

    sm = wb.create_sheet("summary", 0)
    cnt = {k: sum(1 for v in MAP.values() if v[2] == k) for k in color}
    lines = [("UFUND portfolio → ITOS (สำรวจ 26 พ.ย. 2026 · อ่านอย่างเดียวผ่าน linked server บน K2)", None),
             ("", None),
             (f"✓ มี ใช้ได้ตรง  {cnt['✓']} ฟิลด์", "D9EAD3"), (f"~ ต้องคำนวณ / ประกอบ / เลือกแถว  {cnt['~']} ฟิลด์", "FFF2CC"),
             (f"? ต้องยืนยันกับทีม UFUND  {cnt['?']} ฟิลด์", "FCE5CD"), (f"✗ ไม่มีใน ITOS  {cnt['✗']} ฟิลด์", "F4CCCC"),
             ("", None),
             ("ตารางหลัก", None),
             ("  ใบสมัคร: dbo.R_APPLICATION 1,249,328 ใบ (HP6 ทั้งหมด) + R_APPLICATION_TRACK (วันที่แต่ละสถานะ) + R_APP_APPROVEL (รหัสเหตุผล)", None),
             ("  ลูกค้า: dbo.M_CUST_CUSTOMER · M_CUST_PHONE_NO · M_CUST_ADDRESS (AD01–AD04) · M_CUST_OCCUPATION (รายได้/ค่าใช้จ่าย)", None),
             ("  สัญญา: dbo.R_CONTRACT 514,140 · ยอดปัจจุบัน dbo.ITOS_STAGE_CONTRACT_BASE 401,696 · สิ้นเดือน dbo.ITOS_COLLECTION_DETAIL_EOM 14 เดือน", None),
             ("  สินค้า: dbo.V_EGG_PRODUCT (ที่ขอ) · ext_collection.S_ASSET (ที่อนุมัติ)", None),
             ("  รหัส → ชื่อ: dbo.HP_COMMON_MASTER (1,635 แถว · 197 กลุ่ม · MASTER_TYPE_ID): AppStatus · AppSubStatus · ContractStatus · ContractSubStatus · LoanProduct · AddressType · PhoneNoType · CustomerTitle · Relationship · ApproveReason", None),
             ("", None),
             ("เรื่องที่ต้องถามทีม UFUND", None),
             ("  1. รหัสเหตุผล DV/RJ/RW ใน R_APP_APPROVEL (ชื่อใน HP_COMMON_CA_STATUS_DESC เป็น NULL) · รหัสสถานะอื่นมีใน dbo.HP_COMMON_MASTER แล้ว", None),
             ("  2. credit score จาก EGG เก็บที่ไหน (ที่เจอเป็นวงเงิน บาท)", None),
             ("  3. ค่าติดตาม = TOTAL_FOLLOW_UP_AMOUNT หรือ COLLECT_AMT", None),
             ("  4. วันขายหนี้ (debt sale) เก็บที่ไหน · รหัสสาขา COMP_BRANCH_CODE คือร้านไหน", None),
             ("  5. ผู้ค้ำประกัน: ITOS ไม่มี (สินเชื่อมือถือ) · UFUND Student มีผู้ค้ำอยู่ K2 → ต้องรวม K2 ถ้าต้องการ", None),
             ("", None),
             ("ข้อควรระวัง: ห้าม join ตารางใหญ่หลายตัวผ่าน linked server ในทีเดียว (ช้ามาก) → ดึงแยกแล้ว join ใน pandas / บน 250 · ใส่ NOLOCK ไม่ได้", None)]
    for i, (t, fill) in enumerate(lines, 1):
        c = sm.cell(i, 1, t); c.font = Font(name="Arial", bold=(i == 1 or t in ("ตารางหลัก", "เรื่องที่ต้องถามทีม UFUND")))
        if fill:
            c.fill = PatternFill("solid", fgColor=fill)
    sm.column_dimensions["A"].width = 130
    wb.save(OUT)
    print("เขียน", OUT, "·", cnt, "· ไม่ได้แม็ป:", missing or "-")


if __name__ == "__main__":
    main()
