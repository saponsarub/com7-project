import sys, time; sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"D:\SSOT_TEST\02_code")
import db
kc = db.connect("k2", timeout=130)
D = "[ILOAN_DATASOURCE].[dbo]."
M = "x.DOCUMENT_DATE >= ''2026-10-01'' and x.DOCUMENT_DATE < ''2026-11-01''"
def oq(s): return f"SELECT * FROM OPENQUERY([ILOAN_DATASOURCE], '{s}')"
Q = [
 ("① R_APPLICATION เดือน 10", oq(f"select count_big(*) from {D}R_APPLICATION x where {M}")),
 ("② R_APPLICATION_TRACK ทั้งตาราง (ขนาด)", oq(f"select sum(p.rows) from sys.partitions p where p.object_id = object_id(''dbo.R_APPLICATION_TRACK'') and p.index_id in (0,1)")),
 ("③ index ของ TRACK", oq("select i.name, c.name from sys.indexes i join sys.index_columns ic on ic.object_id=i.object_id and ic.index_id=i.index_id join sys.columns c on c.object_id=ic.object_id and c.column_id=ic.column_id where i.object_id=object_id(''dbo.R_APPLICATION_TRACK'') and ic.key_ordinal=1")),
 ("④ index ของ R_APPLICATION (คอลัมน์แรก)", oq("select i.name, c.name from sys.indexes i join sys.index_columns ic on ic.object_id=i.object_id and ic.index_id=i.index_id join sys.columns c on c.object_id=ic.object_id and c.column_id=ic.column_id where i.object_id=object_id(''dbo.R_APPLICATION'') and ic.key_ordinal=1")),
 ("⑤ index ของ INTERFACE_QUOTATIONS", oq("select i.name, c.name from sys.indexes i join sys.index_columns ic on ic.object_id=i.object_id and ic.index_id=i.index_id join sys.columns c on c.object_id=ic.object_id and c.column_id=ic.column_id where i.object_id=object_id(''dbo.INTERFACE_QUOTATIONS'') and ic.key_ordinal=1")),
 ("⑥ index ของ M_CUST_PHONE_NO", oq("select i.name, c.name from sys.indexes i join sys.index_columns ic on ic.object_id=i.object_id and ic.index_id=i.index_id join sys.columns c on c.object_id=ic.object_id and c.column_id=ic.column_id where i.object_id=object_id(''dbo.M_CUST_PHONE_NO'') and ic.key_ordinal=1")),
 ("⑦ TRACK เดือน 10 (status R)", oq(f"select count_big(*) from {D}R_APPLICATION_TRACK a where a.[status] = ''R'' and a.application_id in (select x.application_id from {D}R_APPLICATION x where {M})")),
 ("⑧ quotation เดือน 10", oq(f"select count_big(*) from {D}INTERFACE_QUOTATIONS q where q.is_active = 1 and q.quotation_id in (select x.quotation_id from {D}R_APPLICATION x where {M})")),
]
for name, sql in Q:
    t0 = time.time()
    try:
        rows = kc.cursor().execute(sql).fetchall()
        print(f"## {name} ({time.time()-t0:.1f}s): {[tuple(r) for r in rows][:12]}", flush=True)
    except Exception as e:
        print(f"## {name} ✗ ({time.time()-t0:.0f}s) {str(e)[-160:]}", flush=True)
    time.sleep(1)
