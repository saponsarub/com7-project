import sys, time; sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"D:\SSOT_TEST\02_code")
import db
kc = db.connect("k2", timeout=150); kc.timeout = 150
D = "[ILOAN_DATASOURCE].[dbo]."
M = "x.DOCUMENT_DATE >= ''2026-10-01'' and x.DOCUMENT_DATE < ''2026-11-01''"
def oq(s): return f"SELECT * FROM OPENQUERY([ILOAN_DATASOURCE], '{s}')"
Q = [
 ("quotation เดือน 10 · hash join", oq(f"select count_big(*) n from {D}INTERFACE_QUOTATIONS q join (select distinct x.quotation_id from {D}R_APPLICATION x where {M}) a on a.quotation_id = q.quotation_id where q.is_active = 1 option (hash join)")),
 ("index QUOTATIONS", oq("select i.name as ix, c.name as col from [ILOAN_DATASOURCE].sys.indexes i join [ILOAN_DATASOURCE].sys.index_columns ic on ic.object_id=i.object_id and ic.index_id=i.index_id join [ILOAN_DATASOURCE].sys.columns c on c.object_id=ic.object_id and c.column_id=ic.column_id where i.object_id=object_id(''ILOAN_DATASOURCE.dbo.INTERFACE_QUOTATIONS'') and ic.key_ordinal=1")),
]
for name, sql in Q:
    t0 = time.time()
    try:
        rows = kc.cursor().execute(sql).fetchall()
        print(f"## {name} ({time.time()-t0:.1f}s): {[tuple(r) for r in rows][:12]}", flush=True)
    except Exception as e:
        print(f"## {name} ✗ ({time.time()-t0:.0f}s) {str(e)[-200:]}", flush=True)
