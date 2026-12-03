# -*- coding: utf-8 -*-
"""
Data dictionary ฉบับใหม่ (แบบง่าย) ของ [Public-Zone].Operation.Ufund_App / Ufund_Portfolio → Ufund_Data_Dictionary_simple.xlsx
ฟอร์มเดียวกับไฟล์ที่ทีม UFUND ส่งมา (8 คอลัมน์: no · customer_cycle · field_name · data_type · is_pk · description · possible_value (example) · remark)
1 sheet ต่อ 1 ตาราง · มีเฉพาะคอลัมน์ที่อยู่ในตารางจริง · ชนิดข้อมูลอ่านจาก _out\\dict_profile.json (profile 26 พ.ย. 2026)
ฉบับละเอียด (ที่มาใน ITOS · จำนวนแถว · สถานะ) = Ufund_Data_Dictionary.xlsx (make_data_dictionary.py)
"""
import json
import os

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "Ufund_Data_Dictionary_simple.xlsx")
PROFILE = os.path.join(HERE, "_out", "dict_profile.json")
HEAD = ["no", "customer_cycle", "field_name", "data_type", "is_pk", "description", "possible_value (example)", "remark"]
XX = "ซ่อนเป็น xx (ข้อมูลส่วนตัว)"
XXG = "ซ่อนเป็น xx · ระบบ ITOS ไม่มีข้อมูลผู้ค้ำ"

# field: (customer_cycle, is_pk, description, example, remark)
APP = {
    "application_id": ("app_in", "y", "เลข application ที่ใช้ run ในระบบ", "63167", ""),
    "application_no": ("app_in", "", "เลขใบสมัครที่ลูกค้าเห็น", "2026xxxxxxxxx (13 หลัก)", ""),
    "product_id": ("app_in", "", "รหัส product (ประเภทสินเชื่อ-ประเภทการกู้)", "HP6-HP", "ตอนนี้ทุกใบเป็นค่าเดียว"),
    "application_date": ("app_in", "", "วันที่สมัคร", "YYYY-MM-DD", "มีข้อมูลตั้งแต่ 28 ส.ค. 2020"),
    "application_branch_id": ("app_in", "", "รหัสสาขาที่ลูกค้าสมัคร", "1272", "เป็น BRANCH_ID ของระบบ (ไม่ใช่เลขที่อยู่ในชื่อสาขา)"),
    "application_branch_name": ("app_in", "", "ชื่อสาขา", "ID1102 : BN-Robinsan-Bowin", ""),
    "applicant_prefix": ("app_in", "", "คำนำหน้าชื่อผู้สมัคร", "นาย/นางสาว/นาง", ""),
    "applicant_name": ("app_in", "", "ชื่อผู้สมัคร", "xx", XX),
    "applicant_surname": ("app_in", "", "นามสกุลผู้สมัคร", "xx", XX),
    "applicant_citizen_id": ("app_in", "", "เลขบัตรประชาชนผู้สมัคร", "xx", XX),
    "applicant_mobile_no": ("app_in", "", "เบอร์โทรศัพท์ผู้สมัคร", "xx", XX),
    "applicant_address_regis": ("app_in", "", "ที่อยู่ตามทะเบียนบ้านผู้สมัคร", "xxx", XX),
    "applicant_address_current": ("app_in", "", "ที่อยู่ปัจจุบันผู้สมัคร", "xxx", XX),
    "applicant_address_delivery": ("app_in", "", "ที่อยู่ส่งเอกสารผู้สมัคร", "xxx", XX),
    "credit_score": ("app_in", "", "คะแนนเครดิต", "", "ว่างทั้งหมด: ระบบ ITOS ไม่มีคะแนนเครดิต"),
    "guarantor_prefix": ("app_in", "", "คำนำหน้าชื่อผู้ค้ำประกัน", "xx", XXG),
    "guarantor_name": ("app_in", "", "ชื่อผู้ค้ำประกัน", "xx", XXG),
    "guarantor_surname": ("app_in", "", "นามสกุลผู้ค้ำประกัน", "xx", XXG),
    "guarantor_citizen_id": ("app_in", "", "เลขบัตรประชาชนผู้ค้ำประกัน", "xx", XXG),
    "guarantor_address_regis": ("app_in", "", "ที่อยู่ตามทะเบียนบ้านผู้ค้ำ", "xx", XXG),
    "guarantor_address_current": ("app_in", "", "ที่อยู่ปัจจุบันผู้ค้ำ", "xx", XXG),
    "guarantor_address_delivery": ("app_in", "", "ที่อยู่ส่งเอกสารผู้ค้ำ", "xx", XXG),
    "application_status_id": ("app_in", "", "รหัสสถานะใบสมัคร", "R/O/C1/C2/AW/AE",
                              "R = ไม่อนุมัติ · O = เสร็จสมบูรณ์ (เปิดสัญญาแล้ว) · C1 = ยกเลิกใบคำขอ · C2 = ยกเลิกหลังอนุมัติ · AW = รอเปิดสัญญา · AE = กำลังบันทึก"),
    "application_sub_status_id": ("app_in", "", "รหัสสถานะย่อย", "R001/C1001", "ว่างเมื่อไม่มีสถานะย่อย (เช่น O)"),
    "application_status_description": ("app_in", "", "คำอธิบายสถานะย่อย", "ไม่ผ่านเงื่อนไขบริษัท / ลูกค้ายกเลิกการขอสินเชื่อ", "ว่างเมื่อไม่มีสถานะย่อย (เช่น O)"),
    "approve_date": ("app_in", "", "วันที่อนุมัติ", "YYYY-MM-DD", "ว่างทั้งหมด: ระบบ ITOS ไม่ได้เก็บ"),
    "reject_date": ("app_in", "", "วันที่ปฏิเสธ", "YYYY-MM-DD", "มีเฉพาะใบที่ถูกปฏิเสธ"),
    "cancle_date": ("app_in", "", "วันที่ยกเลิก", "YYYY-MM-DD", "มีเฉพาะใบที่ถูกยกเลิก"),
    "approve_reason": ("app_in", "", "เหตุผลที่อนุมัติ", "", "ว่างทั้งหมด: ระบบ ITOS ไม่ได้เก็บ"),
    "reject_reason": ("app_in", "", "เหตุผลที่ปฏิเสธ", "", "ว่างทั้งหมด: ระบบ ITOS ไม่ได้เก็บ"),
    "cancle_reason": ("app_in", "", "เหตุผลที่ยกเลิก", "", "มีเฉพาะใบที่ถูกยกเลิก (ข้อความที่พนักงานพิมพ์)"),
    "product_series": ("app_in", "", "รหัสรุ่นสินค้า (บาร์โค้ด) จากใบเสนอราคา", "195950638905", "ว่างถ้าไม่มีใบเสนอราคา"),
    "application_model": ("app_in", "", "รุ่นมือถือ/tablet ที่ขอสมัคร", "Apple iPhone 17 Pro Max 256GB Silver", "ว่างถ้าไม่มีใบเสนอราคา · อาจไม่ตรงกับรุ่นที่อนุมัติจริง"),
    "application_model_brand": ("app_in", "", "ยี่ห้อที่ขอสมัคร", "Apple/OPPO/Vivo/XIAOMI", "ว่างถ้าไม่มีใบเสนอราคา"),
    "loaded_at": ("n/a", "", "เวลาที่โหลดข้อมูลเข้าตาราง", "YYYY-MM-DD hh:mm:ss", ""),
}

PF = {
    "contract_no": ("collection", "", "เลขสัญญาที่ลูกค้าเห็น", "TFF2xxxxxxxxxx (14 หลัก)", ""),
    "contract_id": ("collection", "y", "เลขสัญญาที่ใช้ run ในระบบ", "519996", ""),
    "application_id": ("collection", "", "เลข application ของสัญญานี้", "63167", "ใช้เชื่อมกับตาราง Ufund_App"),
    "approve_model": ("collection", "", "รุ่นมือถือ/tablet ที่ได้รับอนุมัติ", "iPhone 17 Pro Max", ""),
    "approve_model_brand": ("collection", "", "ยี่ห้อที่ได้รับอนุมัติ", "Apple/OPPO/Vivo", ""),
    "contract_status_id": ("collection", "", "รหัสสถานะสัญญา (สถานะ + สถานะย่อย)", "ACT 100 / CLS 103 / ACT 208", "ACT = ยังผ่อนอยู่ · CLS = ปิด · TEM = ยกเลิกสัญญา"),
    "contract_status_desc": ("collection", "", "สถานะสัญญา", "Current/OD1–OD6/Close/Terminate/Write Off",
                             "OD = ค้างชำระ (จำนวนวันค้าง ÷ 30 · ค้าง 180 วันขึ้นไป = OD6) คิด ณ as_of_date · ไม่มีสถานะขายหนี้"),
    "installment_per_period": ("collection", "", "ยอดชำระต่องวด", "1770.64", ""),
    "total_outstanding": ("collection", "", "ยอดหนี้ทั้งสัญญา (เงินต้น + ดอกเบี้ย + vat)", "39424.23", ""),
    "total_principle": ("collection", "", "เงินต้นทั้งสัญญา", "", ""),
    "total_interest": ("collection", "", "ดอกเบี้ยทั้งสัญญา", "", ""),
    "total_vat": ("collection", "", "vat ทั้งสัญญา", "", ""),
    "total_number_of_period": ("collection", "", "จำนวนงวดทั้งสัญญา", "12/18/24/36", ""),
    "paid_outstanding": ("collection", "", "ยอดที่จ่ายแล้ว (เงินต้น + ดอกเบี้ย + vat)", "", ""),
    "paid_principle": ("collection", "", "เงินต้นที่จ่ายแล้ว", "", ""),
    "paid_interest": ("collection", "", "ดอกเบี้ยที่จ่ายแล้ว", "", ""),
    "paid_vat": ("collection", "", "vat ที่จ่ายแล้ว", "", ""),
    "paid_number_of_period": ("collection", "", "จำนวนงวดที่จ่ายครบแล้ว", "", ""),
    "remaining_outstanding": ("collection", "", "ยอดที่ยังไม่ได้จ่าย (เงินต้น + ดอกเบี้ย + vat)", "", ""),
    "remaining_principle": ("collection", "", "เงินต้นที่ยังไม่ได้จ่าย", "", ""),
    "remaining_interest": ("collection", "", "ดอกเบี้ยที่ยังไม่ได้จ่าย", "", ""),
    "remaining_vat": ("collection", "", "vat ที่ยังไม่ได้จ่าย", "", ""),
    "remaining_number_of_period": ("collection", "", "จำนวนงวดที่ยังไม่ได้จ่าย", "", ""),
    "period_due_date": ("collection", "", "วันครบกำหนดชำระงวดถัดไป", "YYYY-MM-DD", "ว่างเมื่อปิดสัญญา / ไม่มีงวดค้าง"),
    "cumulative_penalty_amt": ("collection", "", "ยอดค่าปรับสะสม", "", ""),
    "cumulative_follow_up_amt": ("collection", "", "ยอดค่าติดตามสะสม", "", "ค่าติดตาม = ค่าจดหมายทวงถาม"),
    "cumulative_penalty_amt_actual": ("collection", "", "ยอดค่าปรับสะสมที่จ่ายมาจริง", "", ""),
    "cumulative_follow_up_amt_actual": ("collection", "", "ยอดค่าติดตามสะสมที่จ่ายมาจริง", "", ""),
    "contract_close_date": ("close_contract", "", "วันปิดสัญญา", "YYYY-MM-DD hh:mm:ss", "มีเฉพาะสัญญาที่ปิดแล้ว"),
    "as_of_date": ("n/a", "", "วันที่ของข้อมูล (ใช้คิดสถานะค้างชำระ)", "YYYY-MM-DD", ""),
    "loaded_at": ("n/a", "", "เวลาที่โหลดข้อมูลเข้าตาราง", "YYYY-MM-DD hh:mm:ss", ""),
}


def typ(c):
    t, ln, prec, scale = c[1], c[2], c[3], c[4]
    if t in ("nvarchar", "nchar"):
        return f"{t}({'max' if ln == -1 else ln // 2})"
    if t in ("varchar", "char"):
        return f"{t}({ln})"
    if t == "decimal":
        return f"decimal({prec},{scale})"
    return t


def main():
    prof = json.load(open(PROFILE, encoding="utf-8"))
    head_fill = PatternFill("solid", fgColor="CFE2F3")
    thin = Side(style="thin")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    font = Font(name="Arial")
    wrap = Alignment(wrap_text=True, vertical="top")
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    skipped = {}
    for table, spec in (("Ufund_App", APP), ("Ufund_Portfolio", PF)):
        ws = wb.create_sheet(table)
        cols = prof[table]["cols"]
        missing = set(c[0] for c in cols) ^ set(spec)
        if missing:
            raise SystemExit(f"{table}: คอลัมน์ไม่ตรงกับตาราง {missing}")
        for i, h in enumerate(HEAD, 1):
            c = ws.cell(row=1, column=i, value=h)
            c.font, c.fill, c.border = font, head_fill, border
        # ไม่ใส่คอลัมน์ที่ไม่มีข้อมูลจริง (ว่างทั้งหมด · ซ่อนเป็น xx) — ผู้ใช้ขอ 26 พ.ย. 2026 · จดชื่อไว้ใน sheet tables
        keep = [c for c in cols if not (spec[c[0]][4].startswith("ว่างทั้งหมด") or spec[c[0]][4].startswith("ซ่อนเป็น xx"))]
        skipped[table] = [c[0] for c in cols if c not in keep]
        for n, col in enumerate(keep, 1):
            cycle, pk, desc, ex, rem = spec[col[0]]
            for i, v in enumerate([n, cycle, col[0], typ(col), pk or None, desc, ex or None, rem or None], 1):
                c = ws.cell(row=n + 1, column=i, value=v)
                c.font, c.border = font, border
                if i in (6, 7, 8):
                    c.alignment = wrap
        for k, w in {"A": 7.38, "B": 17.88, "C": 33, "D": 16, "E": 7, "F": 50, "G": 40, "H": 60}.items():
            ws.column_dimensions[k].width = w
        ws.freeze_panes = "D2"
    info = wb.create_sheet("tables", 0)
    rows = [("table", "อยู่ที่", "1 แถว =", "จำนวนแถว", "remark"),
            ("Ufund_App", "[Public-Zone].Operation.Ufund_App", "1 ใบสมัคร", prof["Ufund_App"]["total"], "ใบสมัครทั้งหมดตั้งแต่ ส.ค. 2020"),
            ("Ufund_Portfolio", "[Public-Zone].Operation.Ufund_Portfolio", "1 สัญญา", prof["Ufund_Portfolio"]["total"],
             "เฉพาะใบที่ได้อนุมัติและเปิดสัญญา · เชื่อมกับ Ufund_App ด้วย application_id")]
    for r, row in enumerate(rows, 1):
        for i, v in enumerate(row, 1):
            c = info.cell(row=r, column=i, value=v)
            c.font, c.border = font, border
            if r == 1:
                c.fill = head_fill
            if i == 4 and r > 1:
                c.number_format = "#,##0"
    info.cell(row=5, column=1, value="เครื่อง 192.168.43.250,18963 · ฐาน Public-Zone · ข้อมูลจาก ITOS · โหลดล่าสุด 26 พ.ย. 2026 (ดู loaded_at)").font = font
    for k, (t, names) in enumerate(skipped.items()):
        if names:
            info.cell(row=6 + k, column=1, value=f"{t}: ไม่ได้ใส่ในเอกสาร {len(names)} คอลัมน์ที่ไม่มีข้อมูล (ว่างทั้งหมด / ซ่อนเป็น xx) — "
                                                    + ", ".join(names)).font = font
    for k, w in {"A": 18, "B": 42, "C": 12, "D": 14, "E": 60}.items():
        info.column_dimensions[k].width = w
    wb.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
