# SSOT Customer Master · project home

Everything for the SSOT project lives here from 17 Nov 2026 on. EV7 taxi is a separate project and is not here.

**Start here → [SSOT_Summary.md](SSOT_Summary.md)**: project summary on one page (goal · scope · architecture · results · matching · ingest · timeline · blockers · document map). Update it whenever the status changes.

| Folder | What is inside |
|---|---|
| `SSOT_Summary.md` | Project summary: status, numbers, blockers, where everything is |
| `01_slides/` | Latest decks: RAW ingestion plan v7 · customer master v5 (updated 19 Nov) · cross-system matching v2 · cleansing v9 (18 Nov) · PC vs server |
| `01_slides/diagrams/` | draw.io diagrams + PNG (RAW ingest flow: initial load / nightly · customer data flow · customer flow pipeline) · updated 19 Nov |
| `01_slides/_archive/` | Older deck versions |
| `02_code/` | All code. Same layout as the old repo `scripts/` folder, so imports work |
| `02_code/db.py` | Connections to every system. Passwords come from env vars only |
| `02_code/migrate/<db>/` | **Real load, per database (CRM ready 19 Nov):** Phase 1 migrate · Phase 2 CDC · `nightly.py` · Task Scheduler / Airflow · `HOW_TO_USE.html` |
| `02_code/ssot/ingest/` | Source discovery + test ingest for all databases (incl. GI Core): `00_create_db` → `01_discover` → `02_create_raw_tables` → `03_load_raw` → `04_validate` · `check_sample` · `make_table_master` · `README.md` |
| `02_code/ssot/cleanse.py` | Shared cleansing rules (names · phones · IDs · dedup) |
| `02_code/cleansing/` | Cleansing notebooks per system (CRM · ITEC · K2 · ITOS · D365). Outputs go to `cleansing/_out/` |
| `03_docs/SSOT_Table_Master.xlsx` | Every RAW table: source → target, fields, rows, status; one tab per table with columns and types |
| `02_code/migrate/crm/HOW_TO_USE.html` | How to run the CRM migration (Phase 1 migrate · Phase 2 CDC · schedule / Airflow) |
| `03_docs/platform/` | Platform docs: infrastructure comparison · PC spec · PC vs server |
| `migrate_oper_ufund/` | **Side job (26 Nov):** UFUND application query (ITOS) → `[Public-Zone].Operation.Ufund_App` on 250 · fixed query (no duplicates) · loader (CSV → 250) · diagnostics · `README.md` has the steps |

## Rules

- Passwords: env vars only (`SSOT_TEST_USER` / `SSOT_TEST_PWD` · `CRM_*` · `ITEC_*` · `K2_*` · `FO_*`). Never put them in a file.
- `_out/` folders hold metadata, logs and run outputs. Run outputs can contain customer data, so don't share them.
- Test target: server 192.168.43.250 · DB `_db1_3f9c2a7e-…`. Use only our own schemas `raw_*` · `stg` · `meta`.
- Exception (user-approved 26 Nov 2026): `[Public-Zone].Operation` on 250 for `migrate_oper_ufund`. Other DBs and schemas stay read-only.
- The old copy in `C:\Projects\my-first-project\scripts\` is now history. Edit here.
