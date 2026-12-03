import sys, time; sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"D:\SSOT_TEST\02_code")
import db
c = db.connect("k2", timeout=300).cursor()
L = "ILOAN_DATASOURCE.ILOAN_DATASOURCE."
def k(tbl, key, where="1=1"):
    return (f"SELECT COUNT_BIG(*), ISNULL(SUM(n),0), ISNULL(MAX(n),0) FROM (SELECT {key}, COUNT_BIG(*) n FROM {L}dbo.{tbl} "
            f"WHERE {where} GROUP BY {key} HAVING COUNT_BIG(*) > 1) x")
Q = [
 ("columns M_CUST_PHONE_NO", f"SELECT COLUMN_NAME FROM {L}INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='M_CUST_PHONE_NO' ORDER BY ORDINAL_POSITION"),
 ("columns CM_M_COMPANY_BRANCH", f"SELECT COLUMN_NAME FROM {L}INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='CM_M_COMPANY_BRANCH' ORDER BY ORDINAL_POSITION"),
 ("columns HP_COMMON_MASTER", f"SELECT COLUMN_NAME FROM {L}INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='HP_COMMON_MASTER' ORDER BY ORDINAL_POSITION"),
 ("columns M_Model", f"SELECT COLUMN_NAME FROM {L}INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='M_Model' ORDER BY ORDINAL_POSITION"),
 ("columns INTERFACE_QUOTATIONS", f"SELECT COLUMN_NAME FROM {L}INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='INTERFACE_QUOTATIONS' ORDER BY ORDINAL_POSITION"),
 ("R_APPLICATION application_id", k("R_APPLICATION", "APPLICATION_ID")),
 ("branch", k("CM_M_COMPANY_BRANCH", "COMPANY_BRANCH_CODE")),
 ("prefix CustomerTitle", k("HP_COMMON_MASTER", "MASTER_ID", "MASTER_TYPE_ID='CustomerTitle'")),
 ("cust", k("M_CUST_CUSTOMER", "CUSTOMER_ID")),
 ("phone", k("M_CUST_PHONE_NO", "CUSTOMER_ID")),
 ("appstatus AppSubStatus", k("HP_COMMON_MASTER", "MASTER_ID", "MASTER_TYPE_ID='AppSubStatus'")),
 ("quotation active", k("INTERFACE_QUOTATIONS", "QUOTATION_ID", "IS_ACTIVE=1")),
 ("model", k("M_Model", "MODEL_CODE")),
]
for name, sql in Q:
    t0 = time.time()
    try:
        rows = c.execute(sql).fetchall()
        print(f"## {name} ({time.time()-t0:.1f}s)")
        if name.startswith("columns"): print("   ", ", ".join(r[0] for r in rows))
        else: print(f"    คีย์ที่ซ้ำ {rows[0][0]:,} · แถวรวม {rows[0][1]:,} · มากสุด {rows[0][2]:,} แถว/คีย์")
    except Exception as e:
        print(f"## {name} ✗ {str(e)[:200]}")
    time.sleep(1)
