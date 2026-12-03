# -*- coding: utf-8 -*-
"""สร้างโน้ต Schema Reference + Lookups ต่อฐาน จาก <BU - ฐาน>/_data/*.csv → vault 11_DB_Catalog/<BU - ฐาน>/

    python scripts/dbdoc/render_md.py            ทุกฐาน (เขียนทับเฉพาะไฟล์ที่ generate · Query Guide เขียนด้วยมือ ไม่แตะ)
"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from catalog import CATALOG, data_dir, note_dir  # noqa: E402
NAMES = {"itec_rep": "ITEC-Rep", "itec_mis": "ITEC-MIS", "crm": "CRM", "k2": "K2", "itos": "ITOS", "d365_project1": "D365 PROJECT_1",
         "d365_syn": "D365 syndpdev001", "gicore": "GI Core", "ev7": "EV7 Taxi DB"}


def esc(v, n=90):
    s = "" if pd.isna(v) else str(v)
    s = s.replace("|", "/").replace("\n", " ").replace("\r", " ")
    return s if len(s) <= n else s[: n - 1] + "…"


def num(v):
    try:
        return f"{int(float(v)):,}"
    except (TypeError, ValueError):
        return "–"


def values_cell(r):
    if pd.notna(r.get("top_values")) and r["top_values"]:
        return esc(r["top_values"], 110)
    if pd.notna(r.get("min")) and pd.notna(r.get("max")):
        return f"{esc(r['min'], 19)} → {esc(r['max'], 19)}"
    bits = []
    if pd.notna(r.get("patterns")) and r["patterns"]:
        bits.append(esc(r["patterns"], 70))
    if pd.notna(r.get("avg_len")):
        bits.append(f"len ~{r['avg_len']:.0f}")
    return " · ".join(bits)


def render(key):
    base = data_dir(key)
    meta = json.loads((base / "meta.json").read_text(encoding="utf-8"))
    tb = pd.read_csv(base / "tables.csv")
    co = pd.read_csv(base / "columns.csv")
    fk = pd.read_csv(base / "fks.csv")
    pr = pd.read_csv(base / "profile.csv") if (base / "profile.csv").exists() and (base / "profile.csv").stat().st_size > 5 else pd.DataFrame()
    tb["rows_n"] = pd.to_numeric(tb["rows"], errors="coerce")
    name = NAMES[key]
    L = [f"# {name} - Schema Reference", "",
         f"> **สร้างอัตโนมัติ** จาก `_data/` ในโฟลเดอร์นี้ · snapshot {meta['snapshot'][:10]} · profile {meta.get('profile_at', '–')[:10]}",
         f"> สร้างใหม่: `python scripts/dbdoc/catalog.py --db {key}` → `profile.py --db {key}` → `render_md.py` · **วิธี query / join / ข้อควรระวัง → [[{name} - Query Guide]]**",
         "", "| | |", "|---|---|",
         f"| ฐาน | {meta['title']} |", f"| Engine | {meta['engine']} · {esc(meta['server_version'], 80)} |",
         f"| เข้าถึง | `scripts/db.py` profile `{meta['profile']}`" + (f" · database `{meta['database']}`" if meta.get("database") else "") + " |",
         f"| ขนาด | {meta['tables']} ตาราง · {meta['views']} view · {meta['columns']:,} คอลัมน์ · {meta['fks']} FK · แถวรวม ~{num(tb['rows_n'].sum())} |",
         f"| Profile | {meta.get('profiled_tables', 0)} ตารางสำคัญ (ตัวอย่างแถวล่าสุด ≤ 20,000) · lookup {meta.get('lookups', 0)} ตาราง → [[{name} - Lookups]] |",
         "", "**อ่านตารางคอลัมน์**: `null%` = % แถวในตัวอย่างที่ว่าง (NULL / '') · `distinct` = ค่าไม่ซ้ำในตัวอย่าง · "
         "ค่า = ค่าที่พบบ่อย (รหัส/สถานะ) หรือช่วง min → max หรือรูปแบบ (mobile / id13 / email / thai / masked = % ของค่าที่ไม่ว่าง) · "
         "🔒 = ข้อมูลส่วนบุคคล (ไม่เก็บค่า)", ""]
    if not pr.empty:
        L += ["## ตารางสำคัญ", ""]
        for t in pr["table"].drop_duplicates():
            s, n = t.split(".", 1)
            row = tb[(tb.schema == s) & (tb.table == n)]
            rows = num(row["rows_n"].iloc[0]) if len(row) else "–"
            pk = esc(row["pk"].iloc[0]) if len(row) and pd.notna(row["pk"].iloc[0]) else "–"
            p = pr[pr.table == t]
            L += [f"### `{t}`", "", f"แถว ~{rows} · PK `{pk}` · ตัวอย่าง {num(p['sample_rows'].iloc[0])} แถว ({p['sample_order'].iloc[0]})"]
            f = fk[(fk.schema == s) & (fk.table == n)]
            if len(f):
                L.append("FK: " + " · ".join(f"`{r.column}` → `{r.ref_table}.{r.ref_column}`" for r in f.itertuples()))
            refd = fk[(fk.ref_schema == s) & (fk.ref_table == n)]
            if len(refd):
                L.append("ถูกอ้างโดย: " + " · ".join(sorted({f"`{r.table}.{r.column}`" for r in refd.itertuples()}))[:900])
            L += ["", "| คอลัมน์ | ชนิด | null% | distinct | ค่า / ช่วง / รูปแบบ |", "|---|---|--:|--:|---|"]
            cols = co[(co.schema == s) & (co.table == n)].sort_values("ord")
            pmap = {r["column"]: r for _, r in p.iterrows()}
            for c in cols.itertuples():
                r = pmap.get(c.column)
                typ = esc(c.type, 30) + (f"({int(c.max_len)})" if pd.notna(c.max_len) and str(c.type).lower() in ("varchar", "nvarchar", "char", "nchar") and c.max_len > 0 else "")
                keyflag = " 🔑" if getattr(c, "is_pk", 0) == 1 else ""
                if r is None:
                    L.append(f"| `{c.column}`{keyflag} | {typ} | – | – | (ไม่ได้ profile) |")
                    continue
                lock = " 🔒" if r.get("pii") == 1 else ""
                nul = "" if pd.isna(r["nonnull_pct"]) else f"{100 - r['nonnull_pct']:.0f}"
                L.append(f"| `{c.column}`{keyflag}{lock} | {typ} | {nul} | {num(r['distinct'])} | {values_cell(r)} |")
            L.append("")
    L += ["## ตารางทั้งหมด (เรียงตามจำนวนแถว)", "",
          "ตารางที่ไม่ได้ profile ดูคอลัมน์ได้ที่ `_data/columns.csv` · index ที่ `_data/indexes.csv` · ชื่อขึ้นต้น backup / tmp / test / log มักเป็นของชั่วคราว", "",
          "| ตาราง | ชนิด | แถว | คอลัมน์ | PK |", "|---|---|--:|--:|---|"]
    for r in tb.sort_values("rows_n", ascending=False, na_position="last").head(300).itertuples():
        L.append(f"| `{r.schema}.{r.table}` | {r.type} | {num(r.rows_n)} | {num(r.n_cols)} | {esc(r.pk, 60) if pd.notna(r.pk) else ''} |")
    if len(tb) > 300:
        L.append(f"| … อีก {len(tb) - 300} ตาราง (แถวน้อย) | | | | ดู `tables.csv` |")
    L += ["", f"[[DB Catalog]] · [[{name} - Query Guide]] · [[{name} - Lookups]]", ""]
    (note_dir(key) / f"{name} - Schema Reference.md").write_text("\n".join(L), encoding="utf-8")

    # ── lookups ──
    lk = sorted((base / "lookups").glob("*.csv")) if (base / "lookups").exists() else []
    M = [f"# {name} - Lookups", "", f"> **สร้างอัตโนมัติ** · ตาราง lookup เล็ก (≤ 500 แถว) ทั้งตาราง ไม่รวมคอลัมน์ข้อมูลส่วนบุคคล · ไฟล์เต็ม `_data/lookups/`",
         "> ใช้แปลรหัส (สถานะ · ประเภท · ยี่ห้อ · ธนาคาร …) โดยไม่ต้องต่อฐาน · แสดงสูงสุด 40 แถว / 8 คอลัมน์แรกต่อตาราง", ""]
    if not lk:
        M.append("_ไม่มีตาราง lookup ที่เข้าเกณฑ์_")
    for f in lk:
        df = pd.read_csv(f, dtype=str)
        drop = [c for c in df.columns if c.lower() in ("createdat", "updatedat", "crtime", "utime", "croff", "uoff", "create_date", "update_date",
                                                       "create_by", "update_by", "created_at", "updated_at", "created_by", "updated_by", "createtime", "reptime", "counter")]
        df = df.drop(columns=drop)
        show = df.iloc[:40, :8]
        M += [f"### `{f.stem}` · {len(df)} แถว", "", "| " + " | ".join(esc(c, 30) for c in show.columns) + " |", "|" + "---|" * len(show.columns)]
        for _, r in show.iterrows():
            M.append("| " + " | ".join(esc(v, 50) for v in r.values) + " |")
        if len(df) > 40 or df.shape[1] > 8:
            M.append(f"\n_(ตัด · ทั้งหมด {len(df)} แถว × {df.shape[1]} คอลัมน์)_")
        M.append("")
    M += [f"[[DB Catalog]] · [[{name} - Schema Reference]]", ""]
    (note_dir(key) / f"{name} - Lookups.md").write_text("\n".join(M), encoding="utf-8")
    return name, meta


def main():
    out = []
    for key in NAMES:
        if (data_dir(key) / "meta.json").exists():
            out.append((key, *render(key)))
            print("rendered", key)
    (CATALOG / "_catalog_index.json").write_text(json.dumps({k: m for k, _, m in out}, ensure_ascii=False, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
