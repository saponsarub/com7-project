import sys, time; sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"D:\SSOT_TEST\02_code")
import db
kc = db.connect("k2", timeout=60); kc.timeout = 60
c = kc.cursor()
base = ("from [ILOAN_DATASOURCE].[dbo].[M_Model] m where m.MODEL_CODE in (select MODEL_CODE from [ILOAN_DATASOURCE].[dbo].[M_Model] "
        "group by MODEL_CODE having count(*) > 1)")
# อะไรต่างกันบ้างในคู่ที่ซ้ำ
cols = ["MODEL_ID","BRAND_ID","BRAND_CODE","MODEL_TYPE","MODEL_NAME","NAME_THA","NAME_ENG","STORAGE_SIZE","COLOR","SERIES_ID","COLOR_ID","STORAGE_ID","ACTIVE","ACTIVE_STUDENT","ACTIVE_PERSONAL","CREATE_DATE","CREATE_BY","UPDATE_DATE"]
sel = ", ".join(f"count(distinct isnull(cast({x} as nvarchar(200)), ''~'')) as {x}" for x in cols)
q = f"select {sel} from [ILOAN_DATASOURCE].[dbo].[M_Model] group by MODEL_CODE having count(*) > 1"
r = c.execute(f"SELECT * FROM OPENQUERY([ILOAN_DATASOURCE], 'select {', '.join(f'sum(case when {x} > 1 then 1 else 0 end) {x}' for x in cols)} from ({q.replace(chr(39), chr(39)*2) if False else q}) t')").fetchone()
print("ในรหัสรุ่นที่ซ้ำ 90 รหัส · คอลัมน์ที่ค่าต่างกันภายในคู่ (จำนวนรหัส):")
for x, v in zip(cols, r):
    print(f"   {x:16} {v}")
rows = c.execute(f"SELECT * FROM OPENQUERY([ILOAN_DATASOURCE], 'select top 8 m.MODEL_CODE, m.MODEL_ID, m.BRAND_CODE, m.NAME_THA, m.STORAGE_SIZE, m.COLOR, m.ACTIVE, m.CREATE_DATE, m.CREATE_BY, m.UPDATE_DATE {base} order by m.MODEL_CODE, m.MODEL_ID')").fetchall()
print("\nตัวอย่าง:")
for x in rows: print("  ", tuple(x))
print(c.execute(f"SELECT * FROM OPENQUERY([ILOAN_DATASOURCE], 'select min(m.CREATE_DATE), max(m.CREATE_DATE), count(*) {base}')").fetchone())
