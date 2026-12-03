# -*- coding: utf-8 -*-
"""ถ่าย metadata ของทุกฐาน (ไม่แตะข้อมูลจริง) → vault 11_DB_Catalog/<BU - ฐาน>/_data/

    python scripts/dbdoc/catalog.py                 ทุกฐาน
    python scripts/dbdoc/catalog.py --db crm k2     เฉพาะบางฐาน

ได้ไฟล์ต่อฐาน
    tables.csv   schema · table · type (TABLE/VIEW) · rows · created · modified · n_cols · pk · comment
    columns.csv  schema · table · ord · column · type · max_len · precision · scale · nullable · is_pk · is_identity · default · comment
    fks.csv      schema · table · column → ref_schema · ref_table · ref_column · fk_name
    indexes.csv  schema · table · index · type · is_pk · is_unique · columns (ลำดับ key) · included
    views.sql    นิยาม view (ถ้ามีสิทธิ์อ่าน)
    meta.json    engine · server version · เวลา snapshot

อ่านอย่างเดียว · ใช้ catalog ของระบบ (sys.* / information_schema) เท่านั้น · พักระหว่าง query
"""
import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import db  # noqa: E402

CATALOG = ROOT / "COM7-Knowledge-Base" / "11_DB_Catalog"
FOLDERS = {"itec_rep": "Retail - ITEC-Rep", "itec_mis": "Retail - ITEC-MIS", "crm": "Retail - CRM", "k2": "UFUND - K2",
           "itos": "UFUND - ITOS", "d365_syn": "ERP - D365 syndpdev001", "d365_project1": "ERP - D365 PROJECT_1",
           "gicore": "EV - GI Core", "ev7": "EV - EV7 Taxi DB"}


def data_dir(key):
    """ไฟล์ดิบของฐาน → 11_DB_Catalog/<BU - ฐาน>/_data/"""
    return CATALOG / FOLDERS[key] / "_data"


def note_dir(key):
    """โน้ตของฐาน → 11_DB_Catalog/<BU - ฐาน>/"""
    return CATALOG / FOLDERS[key]

DBS = {
    "itec_rep":     dict(profile="itec", engine="mssql", database="SSSynced50", title="ITEC-Rep (SSSynced50)"),
    "itec_mis":     dict(profile="itec_mis", engine="mssql", database=None, title="ITEC-MIS (เครื่อง 250 · view)"),
    "crm":          dict(profile="crm", engine="mysql", database="crm_pool_prod", title="CRM · 7Club (Aurora MySQL)"),
    "k2":           dict(profile="k2", engine="mssql", database="HPCOM7", title="K2 · UFUND legacy (HPCOM7)"),
    "itos":         dict(profile="k2", engine="linked", database="HPCOM7", linked="ILOAN_DATASOURCE.ILOAN_DATASOURCE",
                         title="ITOS · UFUND new (ILOAN_DATASOURCE ผ่าน linked server ของ K2)"),
    "d365_project1": dict(profile="fo", engine="mssql", database="PROJECT_1", title="D365 F&O · PROJECT_1 (เรียบเรียงแล้ว)"),
    "d365_syn":     dict(profile="fo_raw", engine="mssql", database="syndpdev001", title="D365 F&O · syndpdev001 (ต้นทาง)"),
    "gicore":       dict(profile="evgi", engine="mysql", database="aion", title="GI Core (MySQL aion)"),
    "ev7":          dict(profile="ev7", engine="mssql", database="EV7", title="EV7 Taxi DB (LOB_DB_PROD)"),
}
PAUSE = 0.5


def q(cn, sql):
    cur = cn.cursor()
    cur.execute(sql)
    cols = [d[0] for d in cur.description]
    rows = [tuple(r) for r in cur.fetchall()]
    time.sleep(PAUSE)
    return pd.DataFrame.from_records(rows, columns=cols)


# ── SQL Server ───────────────────────────────────────────────────────────
MSSQL = {
    "tables": """
        SELECT s.name [schema], o.name [table], CASE o.type WHEN 'U' THEN 'TABLE' ELSE 'VIEW' END [type],
               (SELECT SUM(p.rows) FROM sys.partitions p WHERE p.object_id = o.object_id AND p.index_id IN (0,1)) [rows],
               o.create_date created, o.modify_date modified,
               CAST(ep.value AS nvarchar(1000)) comment
        FROM sys.objects o JOIN sys.schemas s ON s.schema_id = o.schema_id
        LEFT JOIN sys.extended_properties ep ON ep.major_id = o.object_id AND ep.minor_id = 0 AND ep.name = 'MS_Description'
        WHERE o.type IN ('U','V') AND o.is_ms_shipped = 0""",
    "columns": """
        SELECT s.name [schema], o.name [table], c.column_id ord, c.name [column], t.name [type],
               CASE WHEN c.max_length = -1 THEN -1 WHEN t.name IN ('nchar','nvarchar') THEN c.max_length/2 ELSE c.max_length END max_len,
               c.precision, c.scale, c.is_nullable nullable, c.is_identity,
               CASE WHEN EXISTS (SELECT 1 FROM sys.indexes i JOIN sys.index_columns ic ON ic.object_id = i.object_id AND ic.index_id = i.index_id
                                 WHERE i.is_primary_key = 1 AND i.object_id = o.object_id AND ic.column_id = c.column_id) THEN 1 ELSE 0 END is_pk,
               OBJECT_DEFINITION(c.default_object_id) [default],
               CAST(ep.value AS nvarchar(1000)) comment
        FROM sys.columns c JOIN sys.objects o ON o.object_id = c.object_id JOIN sys.schemas s ON s.schema_id = o.schema_id
        JOIN sys.types t ON t.user_type_id = c.user_type_id
        LEFT JOIN sys.extended_properties ep ON ep.major_id = c.object_id AND ep.minor_id = c.column_id AND ep.name = 'MS_Description'
        WHERE o.type IN ('U','V') AND o.is_ms_shipped = 0""",
    "fks": """
        SELECT ps.name [schema], po.name [table], pc.name [column], rs.name ref_schema, ro.name ref_table, rc.name ref_column, fk.name fk_name
        FROM sys.foreign_key_columns f JOIN sys.foreign_keys fk ON fk.object_id = f.constraint_object_id
        JOIN sys.objects po ON po.object_id = f.parent_object_id JOIN sys.schemas ps ON ps.schema_id = po.schema_id
        JOIN sys.columns pc ON pc.object_id = f.parent_object_id AND pc.column_id = f.parent_column_id
        JOIN sys.objects ro ON ro.object_id = f.referenced_object_id JOIN sys.schemas rs ON rs.schema_id = ro.schema_id
        JOIN sys.columns rc ON rc.object_id = f.referenced_object_id AND rc.column_id = f.referenced_column_id""",
    "views": """SELECT s.name [schema], o.name [view], m.definition FROM sys.sql_modules m JOIN sys.objects o ON o.object_id = m.object_id
                JOIN sys.schemas s ON s.schema_id = o.schema_id WHERE o.type = 'V'""",
    "version": "SELECT @@VERSION v",
    "indexes": """
        SELECT s.name [schema], o.name [table], i.name [index], i.type_desc [type], i.is_primary_key is_pk, i.is_unique,
               STUFF((SELECT ', ' + c.name + CASE WHEN ic.is_descending_key = 1 THEN ' DESC' ELSE '' END
                      FROM sys.index_columns ic JOIN sys.columns c ON c.object_id = ic.object_id AND c.column_id = ic.column_id
                      WHERE ic.object_id = i.object_id AND ic.index_id = i.index_id AND ic.is_included_column = 0
                      ORDER BY ic.key_ordinal FOR XML PATH('')), 1, 2, '') [columns],
               STUFF((SELECT ', ' + c.name FROM sys.index_columns ic JOIN sys.columns c ON c.object_id = ic.object_id AND c.column_id = ic.column_id
                      WHERE ic.object_id = i.object_id AND ic.index_id = i.index_id AND ic.is_included_column = 1
                      FOR XML PATH('')), 1, 2, '') included
        FROM sys.indexes i JOIN sys.objects o ON o.object_id = i.object_id JOIN sys.schemas s ON s.schema_id = o.schema_id
        WHERE o.type IN ('U','V') AND o.is_ms_shipped = 0 AND i.type > 0""",
}

# ── linked server (ITOS) · ใช้ INFORMATION_SCHEMA ฝั่งปลายทาง ─────────────
def linked_sql(L):
    return {
        "tables": f"SELECT TABLE_SCHEMA [schema], TABLE_NAME [table], CASE TABLE_TYPE WHEN 'BASE TABLE' THEN 'TABLE' ELSE 'VIEW' END [type] FROM {L}.INFORMATION_SCHEMA.TABLES",
        "rows": f"""SELECT s.name [schema], o.name [table], SUM(p.rows) [rows], MIN(o.create_date) created, MAX(o.modify_date) modified
                    FROM {L}.sys.partitions p JOIN {L}.sys.objects o ON o.object_id = p.object_id JOIN {L}.sys.schemas s ON s.schema_id = o.schema_id
                    WHERE p.index_id IN (0,1) AND o.type = 'U' GROUP BY s.name, o.name""",
        "columns": f"""SELECT TABLE_SCHEMA [schema], TABLE_NAME [table], ORDINAL_POSITION ord, COLUMN_NAME [column], DATA_TYPE [type],
                              CHARACTER_MAXIMUM_LENGTH max_len, NUMERIC_PRECISION precision, NUMERIC_SCALE scale,
                              CASE IS_NULLABLE WHEN 'YES' THEN 1 ELSE 0 END nullable, COLUMN_DEFAULT [default]
                       FROM {L}.INFORMATION_SCHEMA.COLUMNS""",
        "pk": f"""SELECT k.TABLE_SCHEMA [schema], k.TABLE_NAME [table], k.COLUMN_NAME [column]
                  FROM {L}.INFORMATION_SCHEMA.TABLE_CONSTRAINTS c JOIN {L}.INFORMATION_SCHEMA.KEY_COLUMN_USAGE k
                    ON k.CONSTRAINT_NAME = c.CONSTRAINT_NAME AND k.TABLE_SCHEMA = c.TABLE_SCHEMA AND k.TABLE_NAME = c.TABLE_NAME
                  WHERE c.CONSTRAINT_TYPE = 'PRIMARY KEY'""",
        "fks": f"""SELECT k.TABLE_SCHEMA [schema], k.TABLE_NAME [table], k.COLUMN_NAME [column],
                          u.TABLE_SCHEMA ref_schema, u.TABLE_NAME ref_table, u.COLUMN_NAME ref_column, r.CONSTRAINT_NAME fk_name
                   FROM {L}.INFORMATION_SCHEMA.REFERENTIAL_CONSTRAINTS r
                   JOIN {L}.INFORMATION_SCHEMA.KEY_COLUMN_USAGE k ON k.CONSTRAINT_NAME = r.CONSTRAINT_NAME
                   JOIN {L}.INFORMATION_SCHEMA.KEY_COLUMN_USAGE u ON u.CONSTRAINT_NAME = r.UNIQUE_CONSTRAINT_NAME AND u.ORDINAL_POSITION = k.ORDINAL_POSITION""",
        "views": f"SELECT TABLE_SCHEMA [schema], TABLE_NAME [view], VIEW_DEFINITION definition FROM {L}.INFORMATION_SCHEMA.VIEWS",
    }


# ── MySQL ────────────────────────────────────────────────────────────────
def mysql_sql(d):
    return {
        "tables": f"""SELECT TABLE_SCHEMA `schema`, TABLE_NAME `table`, CASE TABLE_TYPE WHEN 'BASE TABLE' THEN 'TABLE' ELSE 'VIEW' END `type`,
                             TABLE_ROWS `rows`, CREATE_TIME created, UPDATE_TIME modified, TABLE_COMMENT comment
                      FROM information_schema.TABLES WHERE TABLE_SCHEMA = '{d}'""",
        "columns": f"""SELECT TABLE_SCHEMA `schema`, TABLE_NAME `table`, ORDINAL_POSITION ord, COLUMN_NAME `column`, COLUMN_TYPE `type`,
                              CHARACTER_MAXIMUM_LENGTH max_len, NUMERIC_PRECISION `precision`, NUMERIC_SCALE scale,
                              (IS_NULLABLE = 'YES') nullable, (EXTRA LIKE '%auto_increment%') is_identity, (COLUMN_KEY = 'PRI') is_pk,
                              COLUMN_DEFAULT `default`, COLUMN_COMMENT comment
                       FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = '{d}'""",
        "fks": f"""SELECT TABLE_SCHEMA `schema`, TABLE_NAME `table`, COLUMN_NAME `column`, REFERENCED_TABLE_SCHEMA ref_schema,
                          REFERENCED_TABLE_NAME ref_table, REFERENCED_COLUMN_NAME ref_column, CONSTRAINT_NAME fk_name
                   FROM information_schema.KEY_COLUMN_USAGE WHERE TABLE_SCHEMA = '{d}' AND REFERENCED_TABLE_NAME IS NOT NULL""",
        "views": f"SELECT TABLE_SCHEMA `schema`, TABLE_NAME `view`, VIEW_DEFINITION definition FROM information_schema.VIEWS WHERE TABLE_SCHEMA = '{d}'",
        "version": "SELECT VERSION() v",
        "indexes": f"""SELECT TABLE_SCHEMA `schema`, TABLE_NAME `table`, INDEX_NAME `index`, INDEX_TYPE `type`, (INDEX_NAME = 'PRIMARY') is_pk,
                              (NON_UNIQUE = 0) is_unique, GROUP_CONCAT(COLUMN_NAME ORDER BY SEQ_IN_INDEX SEPARATOR ', ') `columns`, NULL included
                       FROM information_schema.STATISTICS WHERE TABLE_SCHEMA = '{d}' GROUP BY 1, 2, 3, 4, 5, 6""",
    }


def run_one(key):
    cfg = DBS[key]
    out = data_dir(key)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cn = db.connect(cfg["profile"], database=cfg["database"], timeout=120)
    if cfg["engine"] == "mysql":
        with cn.cursor() as c:
            c.execute("SET SESSION TRANSACTION READ ONLY")
    notes = []
    if cfg["engine"] == "linked":
        S = linked_sql(cfg["linked"])
        tb = q(cn, S["tables"])
        try:
            tb = tb.merge(q(cn, S["rows"]), on=["schema", "table"], how="left")
        except Exception as e:
            notes.append(f"rows: {str(e)[:120]}")
        co = q(cn, S["columns"])
        try:
            pk = q(cn, S["pk"]); pk["is_pk"] = 1
            co = co.merge(pk, on=["schema", "table", "column"], how="left"); co["is_pk"] = co["is_pk"].fillna(0).astype(int)
        except Exception as e:
            co["is_pk"] = 0; notes.append(f"pk: {str(e)[:120]}")
        S["version"] = "SELECT @@VERSION v"
    else:
        S = MSSQL if cfg["engine"] == "mssql" else mysql_sql(cfg["database"])
        tb = q(cn, S["tables"]); co = q(cn, S["columns"])
    try:
        fk = q(cn, S["fks"])
    except Exception as e:
        fk = pd.DataFrame(columns=["schema", "table", "column", "ref_schema", "ref_table", "ref_column", "fk_name"]); notes.append(f"fks: {str(e)[:120]}")
    try:
        vw = q(cn, S["views"])
    except Exception as e:
        vw = pd.DataFrame(columns=["schema", "view", "definition"]); notes.append(f"views: {str(e)[:120]}")
    try:
        ix = q(cn, S["indexes"]) if "indexes" in S else pd.DataFrame()
    except Exception as e:
        ix = pd.DataFrame(); notes.append(f"indexes: {str(e)[:120]}")
    ver = str(q(cn, S["version"]).iloc[0, 0]).splitlines()[0]
    cn.close()

    co = co.sort_values(["schema", "table", "ord"])
    ncol = co.groupby(["schema", "table"]).size().rename("n_cols").reset_index()
    pkc = co[co.get("is_pk", 0) == 1].groupby(["schema", "table"])["column"].apply(lambda s: ", ".join(s)).rename("pk").reset_index()
    tb = tb.merge(ncol, on=["schema", "table"], how="left").merge(pkc, on=["schema", "table"], how="left")
    tb = tb.sort_values(["type", "schema", "table"])
    tb.to_csv(out / "tables.csv", index=False, encoding="utf-8-sig")
    co.to_csv(out / "columns.csv", index=False, encoding="utf-8-sig")
    fk.to_csv(out / "fks.csv", index=False, encoding="utf-8-sig")
    if len(ix):
        ix.sort_values(["schema", "table", "index"]).to_csv(out / "indexes.csv", index=False, encoding="utf-8-sig")
    vw = vw[~vw["view"].astype(str).str.startswith("syncobj_")]          # view ของ replication — ไม่ใช่ของธุรกิจ
    hidden = sorted(f"{r.schema}.{r.view}" for r in vw.itertuples() if not r.definition)
    shown = vw[vw["definition"].notna()]
    if len(shown) or hidden:
        (out / "views.sql").write_text(
            "\n\n".join(f"-- {r.schema}.{r.view}\n{r.definition}" for r in shown.itertuples())
            + (f"\n\n-- นิยามอ่านไม่ได้ (ไม่มีสิทธิ์ VIEW DEFINITION): {', '.join(hidden)}\n" if hidden else ""), encoding="utf-8")
    elif (out / "views.sql").exists():
        (out / "views.sql").unlink()
    vw = shown
    meta = dict(db=key, title=cfg["title"], engine=cfg["engine"], profile=cfg["profile"], database=cfg["database"], server_version=ver,
                snapshot=datetime.now().isoformat(timespec="seconds"), tables=int((tb.type == "TABLE").sum()),
                views=int((tb.type == "VIEW").sum()), columns=len(co), fks=len(fk), view_definitions=len(vw), notes=notes)
    old = json.loads((out / "meta.json").read_text(encoding="utf-8")) if (out / "meta.json").exists() else {}
    meta.update({k: v for k, v in old.items() if k.startswith("profile") or k == "lookups"})   # คงผล profile รอบก่อน
    meta["indexes"] = len(ix)
    (out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{key:14} {meta['tables']:>4} tables · {meta['views']:>3} views · {len(co):>6,} columns · {len(fk):>4} FKs · "
          f"{len(vw):>3} view defs · {len(ix):>5} indexes · {time.time() - t0:.0f}s" + (f" · notes {notes}" if notes else ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", nargs="*", choices=list(DBS), default=list(DBS))
    a = ap.parse_args()
    for k in a.db:
        try:
            run_one(k)
        except Exception as e:
            print(f"{k:14} FAILED {type(e).__name__}: {str(e)[:200]}")


if __name__ == "__main__":
    main()
