# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════════════════════════╗
║  lib.py — กล่องเครื่องมือที่ทุกสคริปต์ใช้ร่วมกัน (ไม่ได้รันเอง)                              ║
╚══════════════════════════════════════════════════════════════════════════════════════╝

แบ่งเป็น 5 กลุ่ม
  ① log            start_log · log                      เขียนข้อความลงจอ + ไฟล์ _out/logs/
  ② ต่อฐาน          src_connect · target_connect         ต้นทาง (อ่านอย่างเดียว) / ปลายทาง 250 (กันเขียนผิดฐาน)
  ③ โครงสร้างตาราง   discover_* · load_schema · columns_of · key_of     ใช้ใน 01 / 02 / 03
  ④ ชนิดคอลัมน์      target_type                          แปลงชนิดต้นทาง → SQL Server (ใช้ตอนสร้างตารางใน 02)
  ⑤ สร้าง SQL       select_sql · keyset_pred · count_sql    SELECT ทีละ batch แบบ keyset (ใช้ใน 03 / 04)

การต่อฐานจริงอยู่ใน 02_code/db.py (ที่อยู่ server + อ่าน user/รหัสจาก env)
  ต้นทาง  = profile ตาม manifest (crm · k2 · itec · fo_raw)
  ปลายทาง = profile "ssot_test" (env SSOT_TEST_USER / SSOT_TEST_PWD · เปลี่ยน server ได้ด้วย SSOT_TEST_SERVER)
"""
import json
import sys
import time
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent                        # โฟลเดอร์ ingest
sys.path.insert(0, str(HERE.parent.parent))                   # 02_code → ให้ import db.py ได้ (ต้องวางไฟล์ตามโครงนี้)
import db                                                    # noqa: E402

OUT = HERE / "_out"                                           # ผลลัพธ์ทุกอย่าง (gitignored)
SCHEMA_DIR = OUT / "schema"                                  # ผลของ 01_discover (metadata เท่านั้น ไม่มีข้อมูลลูกค้า)
# ชนิดคอลัมน์ที่ไม่ดึง (รูป · binary · ข้อมูลพิกัด)
# SQL Server: timestamp = rowversion (เลข binary ไม่ใช่วันที่) → ตัด · MySQL: timestamp = วันที่จริง → ต้องเก็บ (created_at / updated_at)
SKIP_TYPES = {"image", "varbinary", "binary", "timestamp", "rowversion", "geography", "geometry", "hierarchyid",
              "sql_variant", "xml"}
SKIP_TYPES_MYSQL = {"blob", "longblob", "mediumblob", "tinyblob", "binary", "varbinary", "geometry"}

try:
    sys.stdout.reconfigure(encoding="utf-8")                  # ให้พิมพ์ภาษาไทยบนจอ Windows ได้
except AttributeError:
    pass


# ══ ① log ═══════════════════════════════════════════════════════════════════════════════
LOG_DIR = OUT / "logs"                                       # ไฟล์ log ทุกครั้งที่รัน (gitignored)
_LOGFILE = None


def start_log(step):
    """เปิดไฟล์ log ใหม่ของการรันครั้งนี้ → _out/logs/<step>_<YYYYmmdd_HHMMSS>.log · คืน path ของไฟล์"""
    global _LOGFILE
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    _LOGFILE = LOG_DIR / f"{step}_{time.strftime('%Y%m%d_%H%M%S')}.log"
    return _LOGFILE


def log(*m):
    """พิมพ์ข้อความพร้อมเวลา ลงจอ และต่อท้ายไฟล์ log (ถ้าเปิดไว้ด้วย start_log)"""
    line = " ".join(str(x) for x in (time.strftime("%Y-%m-%d %H:%M:%S"),) + m)
    print(line, flush=True)
    if _LOGFILE:
        with open(_LOGFILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")


# ══ ② ต่อฐาน ═════════════════════════════════════════════════════════════════════════════
def is_mysql(t):
    """ตาราง t อยู่บน MySQL ไหม (CRM = ใช่) — SQL ที่สร้างต่างกัน (LIMIT vs TOP · ` vs [ ])"""
    return db.PROFILES[t.profile].get("engine") == "mysql"


def src_connect(t, timeout=900):
    """เปิด connection ไปฐานต้นทางของตาราง t (profile + database จาก manifest) · timeout = วินาที"""
    return db.connect(t.profile, database=t.database, timeout=timeout)


def target_connect(database=None, autocommit=False):
    """เปิด connection ไปเครื่อง 250 — เขียนได้เฉพาะฐานทดสอบ _db1_… เท่านั้น

    ระบบกันพลาด 2 ชั้น:
      1. ขอต่อฐานอื่น → หยุดทันที (PermissionError)
      2. ต่อแล้วเช็ก DB_NAME() อีกครั้ง ถ้าไม่ใช่ _db1_ → ปิดแล้วหยุด
    autocommit=False (ค่าเริ่มต้น) = ต้อง commit เอง → 03 ใช้ commit ข้อมูล+สถานะพร้อมกัน
    """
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


# ══ ③ โครงสร้างตารางต้นทาง (01_discover สร้าง · 02 / 03 / 04 อ่าน) ═══════════════════════
def _split(src):
    """แยกชื่อตาราง: 'ILOAN.ILOAN.dbo.T' → ('ILOAN.ILOAN.', 'dbo', 'T') · 'dbo.T' → ('', 'dbo', 'T')"""
    p = src.split(".")
    return (".".join(p[:-2]) + "." if len(p) > 2 else ""), p[-2], p[-1]


def discover_mssql(t, cur):
    """อ่านโครงสร้างตาราง SQL Server จาก sys.* (metadata เท่านั้น ไม่อ่านข้อมูล)

    คืน dict: columns (ชื่อ · ชนิด · ความยาว · null ได้ไหม) · pk (คีย์) · rows (จำนวนแถวโดยประมาณ) · unique_indexes
    คืน None = ไม่เจอตาราง
    """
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
    # จำนวนแถวโดยประมาณจาก sys.partitions (เร็ว ไม่ต้อง COUNT ทั้งตาราง)
    cur.execute(f"""
        SELECT SUM(p.rows) FROM {pre}sys.partitions p
        JOIN {pre}sys.tables tt ON tt.object_id = p.object_id
        JOIN {pre}sys.schemas s ON s.schema_id = tt.schema_id
        WHERE s.name = ? AND tt.name = ? AND p.index_id IN (0, 1)""", sch, tb)
    rows = cur.fetchone()[0]
    return dict(columns=cols, pk=pk, rows=int(rows or 0), unique_indexes=[{"name": k[0], "cols": v} for k, v in idx.items()])


def discover_mysql(t, cur):
    """อ่านโครงสร้างตาราง MySQL (CRM) จาก information_schema — คืนรูปแบบเดียวกับ discover_mssql"""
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
    """ที่เก็บไฟล์โครงสร้างของตาราง t → _out/schema/<bu>.<ชื่อตาราง>.json"""
    return SCHEMA_DIR / f"{t.bu}.{t.name}.json"


def load_schema(t):
    """อ่านไฟล์โครงสร้างที่ 01_discover เขียนไว้ · ไม่มีไฟล์ → หยุดพร้อมบอกให้รัน 01_discover ก่อน"""
    p = schema_path(t)
    if not p.exists():
        raise SystemExit(f"ยังไม่มีโครงสร้างของ {t.fq} — รัน 01_discover.py --bu {t.bu} ก่อน")
    return json.loads(p.read_text(encoding="utf-8"))


def columns_of(t, sc):
    """คอลัมน์ที่จะดึงจริง = ทุกคอลัมน์ ยกเว้นชนิดรูป/binary (SKIP_TYPES) และที่ manifest ใส่ไว้ใน drop"""
    skip = SKIP_TYPES_MYSQL if is_mysql(t) else SKIP_TYPES
    return [c for c in sc["columns"] if c["type"].lower() not in skip and c["name"] not in t.drop]


def key_of(t, sc):
    """คีย์ของตาราง = key ใน manifest (ถ้าใส่) ไม่งั้นใช้ PK ที่ discover หาได้ · ไม่มีทั้งคู่ → หยุด (ต้องไปใส่ key ใน manifest)"""
    k = list(t.key or sc.get("pk") or [])
    if not k:
        raise SystemExit(f"{t.fq}: ไม่มี PK/unique index → ใส่ key=(...) ใน manifest.py")
    return k


# ══ ④ ชนิดคอลัมน์ปลายทาง (SQL Server บนเครื่อง 250 · ใช้ใน 02_create_raw_tables) ══════════
def target_type(c, mysql_src):
    """แปลงชนิดคอลัมน์ต้นทาง → ชนิดบน SQL Server ปลายทาง

    หลักการ: ข้อความทุกชนิด → nvarchar (กันภาษาไทยเพี้ยน) · datetime → datetime2 · money → decimal
    mysql_src=True ใช้ตารางแปลงของ MySQL (เช่น tinyint → smallint, json/text → nvarchar(max))
    """
    ty = c["type"].lower()
    if mysql_src:
        n = c.get("length")
        return {
            "tinyint": "smallint", "smallint": "int", "mediumint": "int", "int": "bigint" if "unsigned" in (c.get("column_type") or "") else "int",
            "bigint": "bigint", "float": "float", "double": "float", "bit": "bit", "date": "date", "datetime": "datetime2(3)",
            "timestamp": "datetime2(3)", "time": "time", "year": "smallint", "json": "nvarchar(max)", "text": "nvarchar(max)",
            "mediumtext": "nvarchar(max)", "longtext": "nvarchar(max)", "tinytext": "nvarchar(255)",
        }.get(ty) or (f"decimal({min(c['precision'], 38)},{c['scale']})" if ty == "decimal"   # MySQL ได้ถึง 65 หลัก · SQL Server สูงสุด 38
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
    """ครอบชื่อแบบ SQL Server: members → [members] (กันชื่อมีช่องว่าง/คำสงวน)"""
    return "[" + name.replace("]", "]]") + "]"


def qm(name):
    """ครอบชื่อแบบ MySQL: lead → `lead`"""
    return "`" + name.replace("`", "``") + "`"


# ══ ⑤ สร้าง SQL อ่านต้นทางแบบ keyset ═══════════════════════════════════════════════════
# keyset = "เอาแถวที่คีย์มากกว่าตัวสุดท้ายที่อ่านไปแล้ว" แทน OFFSET (OFFSET ยิ่งหน้าหลังยิ่งช้า)
def keyset_pred(key, quote):
    """สร้างเงื่อนไข "คีย์ > คีย์สุดท้าย" ที่รองรับคีย์หลายคอลัมน์

    คีย์ (id)          → (x.id > ?)
    คีย์ (ID, Branch)  → ((x.ID > ?) OR (x.ID = ? AND x.Branch > ?))
    คืน (เงื่อนไข, ลำดับตำแหน่งคีย์ที่ต้องส่งเป็นพารามิเตอร์)
    """
    parts, order = [], []
    for i in range(len(key)):
        eq = [f"x.{quote(k)} = ?" for k in key[:i]]
        parts.append("(" + " AND ".join(eq + [f"x.{quote(key[i])} > ?"]) + ")")
        order += list(range(i)) + [i]
    return "(" + " OR ".join(parts) + ")", order


def select_sql(t, cols, key, after, batch, since=None):
    """สร้าง SELECT ของ batch ถัดไป → คืน (sql, พารามิเตอร์)

    ประกอบจาก: คอลัมน์ที่ระบุชื่อ (ไม่มี SELECT *) + where ใน manifest + (incr) watermark ≥ since
               + (ต่อจากเดิม) คีย์ > after + ORDER BY คีย์ + LIMIT/TOP batch
    ตัวอย่าง CRM: SELECT x.`id`, ... FROM `members` x WHERE (x.`id` > %s) ORDER BY x.`id` LIMIT 50000
    SQL Server ใส่ WITH (NOLOCK) (ยกเว้น linked server) · page_key ใช้ TOP … WITH TIES ให้กลุ่มสุดท้ายมาครบ
    """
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
    """SQL นับแถวต้นทางด้วยเงื่อนไขเดียวกับตอนโหลด → 04_validate ใช้เทียบกับปลายทาง (rows_match)"""
    mysql = is_mysql(t)
    conds = [t.where] if t.where else []
    params = []
    if since is not None and t.watermark:
        conds.append(f"x.{(qm if mysql else q)(t.watermark)} >= ?"); params.append(since)
    where = (" WHERE " + " AND ".join(conds)) if conds else ""
    if mysql:
        return f"SELECT COUNT(*) FROM {qm(t.src)} x{where}".replace("?", "%s"), params
    return f"SELECT COUNT_BIG(*) FROM {t.src} x{'' if t.linked else ' WITH (NOLOCK)'}{where}", params


# ── แปลงค่าคีย์ไป-กลับ ข้อความ JSON (เก็บใน meta.load_state.last_key) ───────────────────────
def jsonable(v):
    """แปลงค่าให้เก็บเป็น JSON ได้: วันที่ → '2026-11-18T13:45:00' · Decimal → '12.50' · bytes → hex"""
    if isinstance(v, (datetime, date)):
        return v.isoformat()
    if isinstance(v, Decimal):
        return str(v)
    if isinstance(v, bytes):
        return v.hex()
    return v


def from_json(v, col):
    """กลับด้านของ jsonable: คืนค่าคีย์จาก meta.load_state ให้เป็นชนิดเดิม (เพื่อส่งเป็นพารามิเตอร์ใน WHERE)"""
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
