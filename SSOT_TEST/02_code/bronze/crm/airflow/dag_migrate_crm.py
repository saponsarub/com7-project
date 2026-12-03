# -*- coding: utf-8 -*-
"""
Airflow DAG · migrate CRM → เครื่อง POC 250 · ทุกคืน 00:00 เวลาไทย

  check ─► customer_master ─► members ─► member_auth ─► customers_order_ingestion
  (แต่ละตาราง = nightly.py --table <ชื่อ> : Phase 1 ยังไม่ครบ → ทำต่อ · ครบแล้ว → Phase 2 CDC)

ติดตั้ง
  1. วางโฟลเดอร์ migrate/crm ไว้บนเครื่อง worker → ตั้ง MIGRATE_DIR ด้านล่าง
  2. วางไฟล์นี้ในโฟลเดอร์ dags/ ของ Airflow
  3. worker ต้องมี: Python 3.10+ · pip install pyodbc pymysql cryptography · ODBC Driver 18 for SQL Server (msodbcsql18)
     และต่อได้ทั้ง CRM (AWS 3306 · รับเฉพาะ IP ออฟฟิศ) และเครื่อง 250 (18963)
  4. Admin → Connections สร้าง 2 ตัว (รหัสอยู่ที่ Airflow เท่านั้น ไม่อยู่ในไฟล์):
       crm_mysql     Host = crm-pool-th.cluster-ro-...rds.amazonaws.com · Port 3306 · Login / Password ของ CRM
       poc250_mssql  Host = 192.168.43.250 · Port 18963 · Schema = ชื่อฐาน _db1_… · Login / Password ของ 250
  5. (ไม่บังคับ) Admin → Variables: migrate_crm_max_rows = 0 (ไม่จำกัด) หรือจำนวนแถว/ตาราง/คืน

ห้ามเปิด DAG นี้พร้อมกับ Windows Task Scheduler "SSOT migrate crm" — ใช้สถานะเดียวกันใน meta.load_state
"""
from datetime import timedelta

import pendulum
from airflow import DAG
from airflow.operators.bash import BashOperator

MIGRATE_DIR = "/opt/ssot/migrate/crm"           # ⚙ ที่วางโค้ด migrate/crm บนเครื่อง worker
PYTHON = "python3"                              # ⚙ python ที่ลง pyodbc / pymysql แล้ว
TABLES = ["customer_master", "members", "member_auth", "customers_order_ingestion",
          "customers_order_mkp", "member_line_accounts", "member_backup_register"]   # 3 ตัวหลัง: raw อย่างเดียว

# env ที่โค้ด migrate อ่าน (config.py) ← ดึงจาก Airflow Connections ตอนรัน (template) · Airflow ซ่อนรหัสใน log ให้
ENV = {
    "CRM_SERVER": "{{ conn.crm_mysql.host }}",
    "CRM_PORT": "{{ conn.crm_mysql.port or 3306 }}",
    "CRM_USER": "{{ conn.crm_mysql.login }}",
    "CRM_PWD": "{{ conn.crm_mysql.password }}",
    "SSOT_TEST_SERVER": "{{ conn.poc250_mssql.host }},{{ conn.poc250_mssql.port or 1433 }}",
    "SSOT_TEST_DB": "{{ conn.poc250_mssql.schema }}",
    "SSOT_TEST_USER": "{{ conn.poc250_mssql.login }}",
    "SSOT_TEST_PWD": "{{ conn.poc250_mssql.password }}",
    "PYTHONIOENCODING": "utf-8",
}
RUN_ID = "{{ dag_run.logical_date.in_timezone('Asia/Bangkok').strftime('%Y%m%d%H%M%S') }}"   # ทุก task ในคืนเดียวกันใช้เลขเดียวกัน
MAX_ROWS = "{{ var.value.get('migrate_crm_max_rows', 0) }}"

with DAG(
    dag_id="ssot_migrate_crm",
    description="CRM → POC 250 raw_crm · Phase 1 migrate ต่อ / Phase 2 CDC",
    schedule="0 0 * * *",                                       # ทุกวัน 00:00
    start_date=pendulum.datetime(2026, 11, 19, tz="Asia/Bangkok"),
    catchup=False,                                              # ไม่ย้อนรันวันที่พลาด (CDC ย้อนเองอยู่แล้ว)
    max_active_runs=1,                                          # ห้ามรันซ้อน
    dagrun_timeout=timedelta(hours=10),
    default_args=dict(
        owner="ssot",
        retries=2,                                              # พัง → ลองใหม่ (ทำต่อจากจุดค้างเอง)
        retry_delay=timedelta(minutes=15),
        execution_timeout=timedelta(hours=6),                   # ต่อตาราง
    ),
    tags=["ssot", "crm", "migrate"],
) as dag:

    check = BashOperator(                                       # เช็กการเชื่อมต่อ + พิมพ์สถานะ (อ่านอย่างเดียว)
        task_id="check",
        bash_command=f"cd {MIGRATE_DIR} && {PYTHON} step1_check.py",
        env=ENV, append_env=True,
    )

    prev = check
    for table in TABLES:                                        # ทีละตาราง (ไม่ขนาน → ไม่กดดัน CRM / เครือข่าย)
        task = BashOperator(
            task_id=f"load_{table}",
            bash_command=f"cd {MIGRATE_DIR} && {PYTHON} nightly.py --table {table} --run-id {RUN_ID} --max-rows {MAX_ROWS}",
            env=ENV, append_env=True,
        )
        prev >> task
        prev = task
