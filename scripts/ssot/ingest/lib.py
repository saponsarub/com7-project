# -*- coding: utf-8 -*-
"""ของที่ทุกขั้นตอนใช้ร่วมกัน: ต่อฐาน · อ่านโครงสร้างต้นทาง · สร้าง SQL แบบ keyset · แปลงชนิดคอลัมน์ · บันทึกสถานะ

ต้นทาง = อ่านอย่างเดียว ผ่าน scripts/db.py (credential จาก env ของแต่ละระบบ)
ปลายทาง = profile "ssot_test" ใน scripts/db.py (env SSOT_TEST_USER / SSOT_TEST_PWD · SSOT_TEST_SERVER · SSOT_TEST_DB)
"""
import json
import sys
import time
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))
import db                                                    # noqa: E402

OUT = HERE / "_out"
SCHEMA_DIR = OUT / "schema"                                  # ผลของ 01_discover (metadata เท่านั้น ไม่มีข้อมูลลูกค้า)
# SQL Server: timestamp = rowversion (เลข binary ไม่ใช่วันที่) → ตัด · MySQL: timestamp = วันที่จริง → ต้องเก็บ (created_at / updated_at)
SKIP_TYPES = {"image", "varbinary", "binary", "timestamp", "rowversion", "geography", "geometry", "hierarchyid",
              "sql_variant", "xml"}
SKIP_TYPES_MYSQL = {"blob", "longblob", "mediumblob", "tinyblob", "binary", "varbinary", "geometry"}

try:
    sys.stdout.reconfigure(encoding="utf-8")
except AttributeError:
    pass


LOG_DIR = OUT / "logs"                                       # ไฟล์ log ทุกครั้งที่รัน (gitignored)
_LOGFILE = None


def start_log(step):
    """เปิดไฟล์ log ของการรันครั้งนี้ → _out/logs/<step>_<YYYYmmdd_HHMMSS>.log"""
    global _LOGFILE
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    _LOGFILE = LOG_DIR / f"{step}_{time.strftime('%Y%m%d_%H%M%S')}.log"
    return _LOGFILE


def log(*m):
    line = " ".join(str(x) for x in (time.strftime("%Y-%m-%d %H:%M:%S"),) + m)
    print(line, flush=True)
    if _LOGFILE:
        with open(_LOGFILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def is_mysql(t):
    return db.PROFILES[t.profile].get("engine") == "mysql"


def src_connect(t, timeout=900):
    return db.connect(t.profile, database=t.database, timeout=timeout)


def target_connect(database=None, autocommit=False):
    """เขียนได้เฉพาะฐานทดสอบที่ได้รับอนุญาต (_db1_…) และเฉพาะ schema raw_* · stg · meta — ฐานอื่นบนเครื่อง 250 อ่านอย่างเดียว"""
    own = db.PROFILES["ssot_test"]["database"]
    if database not in (None, own, "master"):
        raise PermissionError(f"ingest เขียนได้เฉพาะฐาน {own} — ฐาน {database} บนเครื่อง 250 เป็น read-only")
    cn = db.connect("ssot_test", database=database, timeout=900)
    if database != "master":
        name = cn.cursor().execute("SELECT DB_NAME()").fetchone()[0]
        if name != own:
            cn.close()
            raise PermissionError(f"ต่อได้ฐาน {name} แทน {own} — หยุดเพื่อไม่ให้เขียนผิดฐาน")
    cn.autocommit = autocommit
    return cn


# ── 01 · โครงสร้างต้นทาง ─────────────────────────────────────────────────
def _split(src):
    """'ILOAN.ILOAN.dbo.T' → ('ILOAN.ILOAN.', 'dbo', 'T') · 'dbo.T' → ('', 'dbo', 'T')"""
    p = src.split(".")
    return (".".join(p[:-2]) + "." if len(p) > 2 else ""), p[-2], p[-1]


def discover_mssql(t, cur):
    pre, sch, tb = _split(t.src)
    cur.execute(f"""
        SELECT c.name, ty.name, c.max_length, c.precision, c.scale, c.is_nullable, c.column_id
        FROM {pre}sys.columns c
        JOIN {pre}sys.tables tt ON tt.object_id = c.object_id
        JOIN {pre}sys.schemas s ON s.schema_id = tt.schema_id
        JOIN {pre}sys.types ty ON ty.user_type_id = c.user_type_id
        WHERE s.name = ? AND tt.name = ? ORDER BY c.column_id""", sch, tb)
    cols = [dict(name=r[0], type=r[1], length=r[2], precision=r[3], scale=r[4], nullable=bool(r[5])) for r in cur.fetchall()]
    if not cols:
        return None
    # PK หรือ unique index ตัวแรก → คีย์สำหรับ keyset paging
    cur.execute(f"""
        SELECT i.name, i.is_primary_key, c.name, ic.key_ordinal
        FROM {pre}sys.indexes i
        JOIN {pre}sys.index_columns ic ON ic.object_id = i.object_id AND ic.index_id = i.index_id AND ic.key_ordinal > 0
        JOIN {pre}sys.columns c ON c.object_id = ic.object_id AND c.column_id = ic.column_id
        JOIN {pre}sys.tables tt ON tt.object_id = i.object_id
        JOIN {pre}sys.schemas s ON s.schema_id = tt.schema_id
        WHERE s.name = ? AND tt.name = ? AND i.is_unique = 1
        ORDER BY i.is_primary_key DESC, i.index_id, ic.key_ordinal""", sch, tb)
    idx = {}
    for name, ispk, col, _ in cur.fetchall():
        idx.setdefault((name, ispk), []).append(col)
    pk = next(iter(idx.values()), None)
    cur.execute(f"""
        SELECT SUM(p.rows) FROM {pre}sys.partitions p
        JOIN {pre}sys.tables tt ON tt.object_id = p.object_id
        JOIN {pre}sys.schemas s ON s.schema_id = tt.schema_id
        WHERE s.name = ? AND tt.name = ? AND p.index_id IN (0, 1)""", sch, tb)
    rows = cur.fetchone()[0]
    return dict(columns=cols, pk=pk, rows=int(rows or 0), unique_indexes=[{"name": k[0], "cols": v} for k, v in idx.items()])


def discover_mysql(t, cur):
    cur.execute("""SELECT COLUMN_NAME, DATA_TYPE, COLUMN_TYPE, CHARACTER_MAXIMUM_LENGTH, NUMERIC_PRECISION, NUMERIC_SCALE, IS_NULLABLE
                   FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s ORDER BY ORDINAL_POSITION""",
                (t.database, t.src))
    cols = [dict(name=r[0], type=r[1], column_type=r[2], length=r[3], precision=r[4], scale=r[5], nullable=r[6] == "YES")
            for r in cur.fetchall()]
    if not cols:
        return None
    cur.execute("""SELECT COLUMN_NAME FROM information_schema.KEY_COLUMN_USAGE
                   WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s AND CONSTRAINT_NAME = 'PRIMARY' ORDER BY ORDINAL_POSITION""",
                (t.database, t.src))
    pk = [r[0] for r in cur.fetchall()] or None
    cur.execute("SELECT TABLE_ROWS FROM information_schema.TABLES WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s", (t.database, t.src))
    return dict(columns=cols, pk=pk, rows=int(cur.fetchone()[0] or 0))


def schema_path(t):
    return SCHEMA_DIR / f"{t.bu}.{t.name}.json"


def load_schema(t):
    p = schema_path(t)
    if not p.exists():
        raise SystemExit(f"ยังไม่มีโครงสร้างของ {t.fq} — รัน 01_discover.py --bu {t.bu} ก่อน")
    return json.loads(p.read_text(encoding="utf-8"))


def columns_of(t, sc):
    """คอลัมน์ที่จะดึง (ระบุชื่อชัดเจน) — ตัด binary/รูป และที่อยู่ใน drop"""
    skip = SKIP_TYPES_MYSQL if is_mysql(t) else SKIP_TYPES
    return [c for c in sc["columns"] if c["type"].lower() not in skip and c["name"] not in t.drop]


def key_of(t, sc):
    k = list(t.key or sc.get("pk") or [])
    if not k:
        raise SystemExit(f"{t.fq}: ไม่มี PK/unique index → ใส่ key=(...) ใน manifest.py")
    return k


# ── 02 · ชนิดคอลัมน์ปลายทาง (SQL Server บนเครื่อง 250) ─────────────────────
def target_type(c, mysql_src):
    ty = c["type"].lower()
    if mysql_src:
        n = c.get("length")
        return {
            "tinyint": "smallint", "smallint": "int", "mediumint": "int", "int": "bigint" if "unsigned" in (c.get("column_type") or "") else "int",
            "bigint": "bigint", "float": "float", "double": "float", "bit": "bit", "date": "date", "datetime": "datetime2(3)",
            "timestamp": "datetime2(3)", "time": "time", "year": "smallint", "json": "nvarchar(max)", "text": "nvarchar(max)",
            "mediumtext": "nvarchar(max)", "longtext": "nvarchar(max)", "tinytext": "nvarchar(255)",
        }.get(ty) or (f"decimal({c['precision']},{c['scale']})" if ty == "decimal"
                     else f"nvarchar({n if n and n <= 4000 else 'max'})" if ty in ("varchar", "char", "enum", "set")
                     else "nvarchar(max)")
    L = c["length"]
    if ty in ("varchar", "char", "nvarchar", "nchar"):
        n = L if ty.startswith("n") is False else (L // 2 if L > 0 else -1)
        return f"nvarchar({'max' if L == -1 or n > 4000 else n})"     # ใช้ nvarchar ทั้งหมด กันภาษาไทยเพี้ยน
    if ty in ("text", "ntext"):
        return "nvarchar(max)"
    if ty in ("decimal", "numeric"):
        return f"decimal({c['precision']},{c['scale']})"
    if ty in ("datetime", "smalldatetime"):
        return "datetime2(3)"
    if ty == "datetime2":
        return f"datetime2({c['scale']})"
    if ty == "money":
        return "decimal(19,4)"
    if ty == "smallmoney":
        return "decimal(10,4)"
    if ty == "uniqueidentifier":
        return "uniqueidentifier"
    return ty                                                       # int bigint smallint tinyint bit float real date time


def q(name):
    return "[" + name.replace("]", "]]") + "]"


def qm(name):
    return "`" + name.replace("`", "``") + "`"


# ── 03 · SQL อ่านต้นทางแบบ keyset ────────────────────────────────────────
def keyset_pred(key, quote):
    """(k1 > ?) OR (k1 = ? AND k2 > ?) … → พารามิเตอร์เรียงตามลำดับที่ต้องส่ง"""
    parts, order = [], []
    for i in range(len(key)):
        eq = [f"x.{quote(k)} = ?" for k in key[:i]]
        parts.append("(" + " AND ".join(eq + [f"x.{quote(key[i])} > ?"]) + ")")
        order += list(range(i)) + [i]
    return "(" + " OR ".join(parts) + ")", order


def select_sql(t, cols, key, after, batch, since=None):
    """คืน (sql, params) สำหรับดึง batch ถัดไป · after = ค่าคีย์ตัวสุดท้ายของ batch ก่อน (None = เริ่มต้น)"""
    mysql = is_mysql(t)
    quote = qm if mysql else q
    sel = ", ".join(f"x.{quote(c['name'])}" for c in cols)
    conds = [t.where] if t.where else []
    params = []
    if since is not None and t.watermark:
        conds.append(f"x.{quote(t.watermark)} >= ?"); params.append(since)
    if after is not None:
        pred, order = keyset_pred(key, quote)
        conds.append(pred); params += [after[i] for i in order]
    where = (" WHERE " + " AND ".join(conds)) if conds else ""
    ob = ", ".join(f"x.{quote(k)}" for k in key)
    if mysql:
        sql = f"SELECT {sel} FROM {qm(t.src)} x{where} ORDER BY {ob} LIMIT {batch}"
        return sql.replace("?", "%s"), params
    hint = "" if t.linked else " WITH (NOLOCK)"
    if t.page_key:                                   # ตัดตามกลุ่ม → แถวของกลุ่มสุดท้ายมาครบ (เกิน batch เล็กน้อยได้)
        return f"SELECT TOP ({batch - 2000}) WITH TIES {sel} FROM {t.src} x{hint}{where} ORDER BY {ob}", params
    return f"SELECT TOP ({batch}) {sel} FROM {t.src} x{hint}{where} ORDER BY {ob}", params


def page_of(t, sc):
    """คีย์ที่ใช้เดินหน้า (keyset) — page_key ถ้ามี ไม่งั้นคีย์เต็ม"""
    return list(t.page_key) if t.page_key else key_of(t, sc)


def count_sql(t, since=None):
    mysql = is_mysql(t)
    conds = [t.where] if t.where else []
    params = []
    if since is not None and t.watermark:
        conds.append(f"x.{(qm if mysql else q)(t.watermark)} >= ?"); params.append(since)
    where = (" WHERE " + " AND ".join(conds)) if conds else ""
    if mysql:
        return f"SELECT COUNT(*) FROM {qm(t.src)} x{where}".replace("?", "%s"), params
    return f"SELECT COUNT_BIG(*) FROM {t.src} x{'' if t.linked else ' WITH (NOLOCK)'}{where}", params


def jsonable(v):
    if isinstance(v, (datetime, date)):
        return v.isoformat()
    if isinstance(v, Decimal):
        return str(v)
    if isinstance(v, bytes):
        return v.hex()
    return v


def from_json(v, col):
    """คืนค่าคีย์จาก meta.load_state ให้เป็นชนิดเดิม (สำหรับส่งเป็นพารามิเตอร์)"""
    if v is None:
        return None
    ty = col["type"].lower()
    if ty in ("datetime", "datetime2", "smalldatetime", "timestamp"):
        return datetime.fromisoformat(v)
    if ty == "date":
        return date.fromisoformat(v)
    if ty in ("decimal", "numeric", "money"):
        return Decimal(v)
    return v
