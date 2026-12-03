# -*- coding: utf-8 -*-
"""Profile ตารางสำคัญของทุกฐาน + dump ตาราง lookup เล็ก → vault 11_DB_Catalog/<BU - ฐาน>/_data/

    python scripts/dbdoc/profile.py                 ทุกฐาน
    python scripts/dbdoc/profile.py --db gicore     ฐานเดียว

ได้ไฟล์
    profile.csv        ต่อคอลัมน์: sample_rows · nonnull_pct · distinct · min · max · avg_len · รูปแบบ (% มือถือ / บัตร 13 หลัก / อีเมล /
                       ตัวเลขล้วน / ภาษาไทย / ค่าที่ถูก mask) · top_values (เฉพาะคอลัมน์รหัส/สถานะที่ไม่ใช่ข้อมูลส่วนบุคคล)
    lookups/<t>.csv    ตาราง lookup เล็ก (≤ 500 แถว · ชื่อเข้าข่าย status/type/brand/…) ทั้งตาราง ไม่รวมคอลัมน์ข้อมูลส่วนบุคคล

ความปลอดภัย / ภาระ
  - ตัวอย่าง ≤ 20,000 แถวล่าสุด (เรียงย้อนตาม clustered key / PK — อ่านถอยหลังจาก index ไม่ sort ทั้งตาราง) · view ไม่เรียง
  - view ที่มี GROUP BY / DISTINCT / OVER / UNION ข้าม (TOP ต้องคำนวณทั้งก้อน) · query timeout 120 วินาที · พักระหว่าง query
  - คอลัมน์ข้อมูลส่วนบุคคล: เก็บแค่สถิติ/รูปแบบ ไม่เก็บค่า · คอลัมน์รหัสผ่าน/secret ไม่ select เลย
"""
import argparse
import warnings
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).parent))
import db  # noqa: E402
from catalog import DBS, data_dir  # noqa: E402

warnings.filterwarnings("ignore", message="This pattern is interpreted")
N, N_WIDE, PAUSE, TIMEOUT = 20_000, 8_000, 0.5, 120
SECRET = re.compile(r"pass(word|wd)?$|passwd|secret|totp|token|^pin$|_pin$|salt|hash_?pw|jwt|api_?key|merchant|biller|credential", re.I)
PII = re.compile(r"(^|_)(f?name|first_?name|last_?name|surname|sur_?name|nick_?name|prefix)($|_)|^name$|^(sur|first|last)name|"
                 r"fullname|full_name|customer_name|cust_?name|cusname|name_?(th|en|thai|eng)$|"
                 r"tel|phone|mobile|fax|e_?mail|^mail|citizen|id_?card|identity|card_?no|passport|tax_?(id|no)$|taxno|taxid|"
                 r"address|addr|street|(^|_)soi($|_)|(^|_)road($|_)|(^|_)moo($|_)|zip|post_?code|birth|hbd|(^|_)dob($|_)|line_?id|"
                 r"contact|guarantor|plate|licen[cs]e|register_no|(^|_)vin|motor_?no|serial|imei|acc(ount)?_?no|bank_?acc|"
                 r"latitude|longitude|(^|_)lat($|_)|lng|(^|_)long($|_)|la_google|long_google|ip_?addr|(^|_)otp|image|file|link|path|url|"
                 r"signature|remark|comment|detail|note|message|cus_?code|customer_?code|crmid|member_id|mem_code", re.I)
STRONG_PII = re.compile(r"tel|phone|mobile|e?mail|citizen|id_?card|identity|passport|tax_?(id|no)|address|addr|birth|hbd|"
                        r"line_?id|plate|vin|motor|serial|imei|acc(ount)?_?no|surname|last_?name|first_?name|f?name_?th|nick|"
                        r"customer_name|fullname|full_name", re.I)
SKIP_TYPES = {"image", "varbinary", "binary", "timestamp", "rowversion", "geography", "geometry", "hierarchyid", "sql_variant",
              "blob", "longblob", "mediumblob", "tinyblob"}
LONG_TYPES = {"text", "ntext", "xml", "longtext", "mediumtext"}
LOOKUP = re.compile(r"^(mt|mas|ms|m|lk|lu|ref|cfg|setup)_|status|type|group|categ|brand|series|zone|company|bank|province|amphur|"
                    r"amphoe|district|geograph|color|colour|model|channel|region|reason|segment|grade|level|kind|code$", re.I)

KEY_TABLES = {
    "itec_rep": ["dbo.Sell", "dbo.SellItem", "dbo.CNCus", "dbo.CNCusItem", "dbo.Customer2", "dbo.Cus2Address", "dbo.Cus2Sell", "dbo.Customer",
                 "dbo.Product", "dbo.Category", "dbo.Branch", "dbo.Zone", "dbo.Company", "dbo.FullTaxInv", "dbo.FullTaxInvItem",
                 "dbo.Receipt", "dbo.Cost", "dbo.CreditCardRev", "dbo.PMTProduct", "dbo.EarnestCus", "dbo.Officer"],
    "itec_mis": "*views*",
    "crm": ["crm_pool_prod.customer_master", "crm_pool_prod.members", "crm_pool_prod.member_auth", "crm_pool_prod.customers_order_ingestion",
            "crm_pool_prod.customers_order_items_ingestion", "crm_pool_prod.order_payment_info", "crm_pool_prod.customers_voucher",
            "crm_pool_prod.member_line_accounts", "crm_pool_prod.customers_non_sales", "crm_pool_prod.customers_order_mkp"],
    "k2": ["dbo.PERSON", "dbo.ADDRESS", "dbo.APPLICATION", "dbo.CONTRACT", "dbo.PRODUCT", "dbo.COLLECTION_OD", "dbo.CUSTOMER_CARD",
           "dbo.REPAYMENT", "dbo.INVOICE", "dbo.TAX_INVOICE", "dbo.ACCOUNT", "dbo.TRANSACTION_REPAY", "dbo.INSTALLMENT_PLAN",
           "dbo.CONTACT_DEBT_COLLECTION", "dbo.APPROVAL_HISTORY", "dbo.GUARANTOR", "dbo.QUOTATION", "dbo.APPLICATION_SCORING",
           "dbo.CONTRACT_WRITE_OFF", "dbo.SETUP_PARTNER", "dbo.SETUP_PARTNER_BRANCH", "dbo.BANK_IMPRORT"],
    "itos": ["dbo.M_CUST_CUSTOMER", "dbo.M_CUST_PHONE_NO", "dbo.M_CUST_ADDRESS", "ext_collection.S_CONTRACT", "ext_collection.S_ASSET",
             "ext_collection.S_OUTSTANDING", "dbo.ITOS_COLLECTION_DETAIL_EOM", "dbo.ITOS_COLLECTION_DETAIL", "dbo.ITOS_STAGE_CONTRACT_BASE",
             "dbo.ITOS_STAGE_INVOICE", "dbo.ITOS_STAGE_PRODUCT_ASSET"],
    "d365_project1": ["dbo.Transaction_FO", "dbo.ITEC_SALES_TRANS_BY_SERIAL", "dbo.transfer_ref_itec", "dbo.ITEC_INVENT_ONHAND",
                      "dbo.ITEC_Tender_Receive2", "dbo.ITEC_SELL_RETURN_SINCE_2016"],
    "d365_syn": ["dbo.tm_Customer", "dbo.tb_SalesInvoice", "dbo.tm_Item", "dbo.tm_Warehouse", "dbo.tm_FinDimValueSet", "dbo.tb_InventTrans",
                 "dbo.tb_SalesPayment", "dbo.tb_CustTrans", "dbo.tm_ItemSerial", "dbo.vtb_SalesLineWithCost", "dbo.tb_InventOnhand",
                 "dbo.tb_TaxTrans", "dbo.tb_VendTrans"],
    "gicore": ["aion.customers", "aion.customer_identify", "aion.interesting", "aion.lead", "aion.follow_lead", "aion.testdrive",
               "aion.booking", "aion.booking_contract", "aion.booking_slip", "aion.booking_gift", "aion.booking_match_car",
               "aion.taxi", "aion.taxi_follow", "aion.taxi_guarantor", "aion.taxi_document", "aion.cars_series", "aion.cars_colors",
               "aion.cars_colors_stock", "aion.locations", "aion.company", "aion.user", "aion.gr_car_order", "aion.mis_api_log"],
    "ev7": ["dbo.EV7_CUSTOMER_OPERATION", "dbo.EV7_ContractInformation", "dbo.EV7_CUSTOMER_CARD", "dbo.EV7TobePaid", "dbo.EV7_HISTORY_PAID",
            "dbo.EV7_BANK_IMPORT", "dbo.EV7_SCB_INTRADAY_PAYMENT", "dbo.EV7_COLLECTION_HIST", "dbo.EV7_HISTORY_COLLECTION",
            "dbo.EV7_SMARTTAXI_TRACKING", "dbo.EV7_SMARTTAXI_HISTORY_STATUS_CHARGE", "dbo.EV7_NOTIFY", "dbo.EV7_SUSPENSE",
            "dbo.EV7_INSURANCE_OPERATION", "dbo.EV7_CONTRACT_RTO"],
}

MOBILE = re.compile(r"^0[689]\d{8}$"); ID13 = re.compile(r"^\d{13}$"); EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
THAI = re.compile(r"[฀-๿]"); MASK = re.compile(r"x{3,}|X{3,}|\*{3,}|^0x{4,}")


def qi(engine, name):
    return f"`{name}`" if engine == "mysql" else f"[{name}]"


def fetch(cn, engine, sql):
    if engine != "mysql":
        cn.timeout = TIMEOUT                      # pyodbc: query timeout อยู่ที่ connection
    cur = cn.cursor()
    cur.execute(sql)
    cols = [d[0] for d in cur.description]
    rows = [tuple(r) for r in cur.fetchall()]
    time.sleep(PAUSE)
    return pd.DataFrame.from_records(rows, columns=cols)


def order_cols(cn, cfg, schema, table, cols):
    """คอลัมน์สำหรับเรียงย้อน (clustered index / PK) — ไม่มี = ไม่เรียง"""
    if cfg["engine"] == "mysql":
        return [c for c in cols.loc[cols.is_pk == 1, "column"]]
    if cfg["engine"] == "linked":
        return []
    df = fetch(cn, cfg["engine"], f"""SELECT c.name FROM sys.indexes i JOIN sys.index_columns ic ON ic.object_id = i.object_id AND ic.index_id = i.index_id
                                      JOIN sys.columns c ON c.object_id = ic.object_id AND c.column_id = ic.column_id
                                      WHERE i.object_id = OBJECT_ID('{schema}.{table}') AND i.index_id = 1 AND ic.key_ordinal > 0 ORDER BY ic.key_ordinal""")
    return list(df.iloc[:, 0]) if len(df) else []


def sample_sql(cfg, schema, table, cols, n, order, rows=None, is_view=False):
    e = cfg["engine"]
    parts = []
    for r in cols.itertuples():
        c = qi(e, r.column)
        t = str(r.type).lower().split("(")[0]
        if (t in LONG_TYPES) or (str(r.max_len) == "-1"):
            parts.append(f"LEFT({c}, 100) AS {c}" if e == "mysql" else f"LEFT(CAST({c} AS nvarchar(max)), 100) AS {c}")
        else:
            parts.append(c)
    sel = ", ".join(parts)
    if e == "mysql":
        ob = (" ORDER BY " + ", ".join(f"{qi(e, c)} DESC" for c in order)) if order else ""
        return f"SELECT {sel} FROM {qi(e, schema)}.{qi(e, table)}{ob} LIMIT {n}"
    if e == "linked":
        return f"SELECT TOP ({n}) {sel} FROM {cfg['linked']}.[{schema}].[{table}]"
    ts = ""
    if not is_view and rows and rows > n * 1.2:     # สุ่มหน้าข้อมูลกระจายทั้งตาราง (อ่านแค่ % ของหน้า ไม่ sort)
        ts = f" TABLESAMPLE SYSTEM ({min(100.0, max(0.01, n * 2 / rows * 100)):.4f} PERCENT)"
    return f"SELECT TOP ({n}) {sel} FROM [{schema}].[{table}]{ts} WITH (NOLOCK)"


def col_stats(s, name, typ):
    n = len(s)
    v = s[s.notna()]
    if len(v) and v.dtype == object and type(v.iloc[0]).__name__ == "Decimal":
        v = v.astype(float)                       # money / decimal → ตัวเลข
    if v.dtype == object:
        v = v[v.astype(str).str.strip() != ""]
    out = dict(nonnull_pct=round(100 * len(v) / n, 1) if n else None, distinct=int(v.nunique()) if len(v) else 0)
    pii = bool(PII.search(name))
    num = pd.api.types.is_numeric_dtype(v) and not pd.api.types.is_bool_dtype(v)
    is_dt = pd.api.types.is_datetime64_any_dtype(v) or (len(v) and isinstance(v.iloc[0], (datetime, pd.Timestamp)))
    if len(v) and (num or is_dt) and not STRONG_PII.search(name):
        try:
            out["min"], out["max"] = str(v.min())[:19], str(v.max())[:19]
        except Exception:
            pass
    if len(v) and not num and not is_dt:
        sv = v.astype(str).str.strip()
        out["avg_len"] = round(sv.str.len().mean(), 1)
        out["max_len_seen"] = int(sv.str.len().max())
        digits = sv.str.replace(r"\D", "", regex=True)
        pat = {"mobile": digits.str.match(MOBILE).mean(), "id13": digits.str.match(ID13).mean() * (sv.str.len() <= 17).mean(),
               "email": sv.str.match(EMAIL).mean(), "digits_only": sv.str.fullmatch(r"\d+").mean(),
               "thai": sv.str.contains(THAI).mean(), "masked": sv.str.contains(MASK).mean()}
        out["patterns"] = " · ".join(f"{k} {p:.0%}" for k, p in pat.items() if p >= 0.05)
        looks_pii = pat["mobile"] > 0.3 or pat["email"] > 0.3 or pat["id13"] > 0.3
        if not pii and not looks_pii and out["distinct"] <= 25 and sv.str.len().max() <= 60:
            vc = sv.value_counts(normalize=True).head(8)
            out["top_values"] = " | ".join(f"{k} ({p:.0%})" for k, p in vc.items())
    elif len(v) and num and not pii and out["distinct"] <= 15:
        vc = v.value_counts(normalize=True).head(8)
        out["top_values"] = " | ".join(f"{k} ({p:.0%})" for k, p in vc.items())
    out["pii"] = int(pii)
    return out


def run_db(key):
    cfg = DBS[key]
    base = data_dir(key)
    tables = pd.read_csv(base / "tables.csv")
    columns = pd.read_csv(base / "columns.csv")
    views_sql = (base / "views.sql").read_text(encoding="utf-8") if (base / "views.sql").exists() else ""
    want = KEY_TABLES.get(key, [])
    if want == "*views*":
        want = [f"{r.schema}.{r.table}" for r in tables.itertuples()]
    exist = {f"{r.schema}.{r.table}": r for r in tables.itertuples()}
    cn = db.connect(cfg["profile"], database=cfg["database"], timeout=60)
    if cfg["engine"] == "mysql":
        with cn.cursor() as c:
            c.execute("SET SESSION TRANSACTION READ ONLY"); c.execute(f"SET SESSION MAX_EXECUTION_TIME = {TIMEOUT * 1000}")
    rows, log = [], []
    for full in want:
        if full not in exist:
            log.append(f"{full}: ไม่มีในฐาน"); continue
        t = exist[full]
        schema, table = full.split(".", 1)
        if t.type == "VIEW":
            m = re.search(rf"-- {re.escape(full)}\n(.*?)(?=\n-- |\Z)", views_sql, re.S)
            if m and re.search(r"\bGROUP\s+BY\b|\bDISTINCT\b|\bOVER\s*\(|\bUNION\b", m.group(1), re.I):
                log.append(f"{full}: ข้าม (view มี GROUP BY/DISTINCT/OVER/UNION)"); continue
        cols = columns[(columns.schema == schema) & (columns.table == table)].copy()
        cols = cols[~cols["column"].astype(str).str.contains(SECRET)]
        cols = cols[~cols["type"].astype(str).str.lower().str.split("(").str[0].isin(SKIP_TYPES)]
        if cols.empty:
            continue
        n = N_WIDE if len(cols) > 80 else N
        t0 = time.time()
        try:
            order = order_cols(cn, cfg, schema, table, cols) if (cfg["engine"] == "mysql" and t.type != "VIEW") else []
            nrow = pd.to_numeric(t.rows, errors="coerce")
            sql = sample_sql(cfg, schema, table, cols, n, order, None if pd.isna(nrow) else float(nrow), t.type == "VIEW")
            how = ("latest by " + ",".join(order)) if order else ("random pages (TABLESAMPLE)" if "TABLESAMPLE" in sql
                                                                   else ("whole table" if not pd.isna(nrow) and nrow <= n else "first rows (unordered)"))
            df = fetch(cn, cfg["engine"], sql)
        except Exception as e:
            log.append(f"{full}: ERROR {type(e).__name__} {str(e)[:150]}"); continue
        for r in cols.itertuples():
            if r.column not in df.columns:
                continue
            st = col_stats(df[r.column], str(r.column), str(r.type))
            rows.append(dict(table=full, column=r.column, type=r.type, sample_rows=len(df),
                             sample_order=how, **st))
        log.append(f"{full}: {len(df):,} rows sample · {len(cols)} cols · {time.time() - t0:.1f}s")
        print(f"  {key} {full:50} {len(df):>6,} rows · {time.time() - t0:5.1f}s", flush=True)

    # ── lookup เล็ก: ทั้งตาราง ไม่รวม PII ────────────────────────────────
    lk = base / "lookups"
    lk.mkdir(exist_ok=True)
    for old in lk.glob("*.csv"):                  # ล้างของรอบก่อน (กันไฟล์ที่เกณฑ์ใหม่ตัดออกแล้วค้างอยู่)
        old.unlink()
    nrows = pd.to_numeric(tables["rows"], errors="coerce")
    small = tables[(tables.type == "TABLE") & nrows.between(1, 500) & tables.table.astype(str).str.contains(LOOKUP)
                   & ~tables.table.astype(str).str.contains(r"backup|_bk|_bak|temp|tmp|test|log|user|rls|staff|officer|employee|member|person", case=False)]
    for r in small.itertuples():
        cols = columns[(columns.schema == r.schema) & (columns.table == r.table)]
        keep = cols[~cols["column"].astype(str).str.contains(STRONG_PII) & ~cols["column"].astype(str).str.contains(SECRET)
                    & ~cols["type"].astype(str).str.lower().str.split("(").str[0].isin(SKIP_TYPES | LONG_TYPES)]
        if keep.empty:
            continue
        try:
            df = fetch(cn, cfg["engine"], sample_sql(cfg, r.schema, r.table, keep, 500, []))
            df.to_csv(lk / f"{r.schema}.{r.table}.csv", index=False, encoding="utf-8-sig")
        except Exception as e:
            log.append(f"lookup {r.schema}.{r.table}: ERROR {str(e)[:120]}")
    cn.close()
    pd.DataFrame(rows).to_csv(base / "profile.csv", index=False, encoding="utf-8-sig")
    meta = json.loads((base / "meta.json").read_text(encoding="utf-8"))
    meta.update(profile_at=datetime.now().isoformat(timespec="seconds"), profiled_tables=len({r["table"] for r in rows}),
                lookups=len(list(lk.glob("*.csv"))), profile_log=log)
    (base / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{key}: profiled {meta['profiled_tables']} tables · {len(rows)} columns · lookups {meta['lookups']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", nargs="*", choices=list(DBS), default=list(DBS))
    a = ap.parse_args()
    for k in a.db:
        try:
            run_db(k)
        except Exception as e:
            print(f"{k}: FAILED {type(e).__name__}: {str(e)[:200]}")


if __name__ == "__main__":
    main()
