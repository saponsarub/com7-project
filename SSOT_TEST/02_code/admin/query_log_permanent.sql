/* ============================================================================
   เก็บ log การ query ถาวร บนเครื่อง 250 (SQL Server 2025 · instance DWH)
   ⚠ เป็นการเปลี่ยนค่าระดับ server → ขออนุญาตเจ้าของเครื่อง 250 ก่อนรันขั้น 2 ขึ้นไป
   ----------------------------------------------------------------------------
   ข้อมูลเครื่อง (เช็ก 19 พ.ย. 2026)
     service account SQL Server : NT Service\MSSQL$DWH
     SQL Agent                  : มี (NT Service\SQLAgent$DWH) → ใช้ตั้ง job เก็บลงตารางได้
     ดิสก์ว่าง                    : C: 13 GB (อย่าวางที่นี่) · D: 1,419 GB · E: 484 GB · F: 291 GB
     login ของเรา (mis-hgdjhr343_980rt9) ถูกใช้หลายคน/หลายเครื่อง (DBeaver 2 เวอร์ชัน · SSMS 9 session)
       → แยกคนด้วย username อย่างเดียวไม่พอ ต้องเก็บ client_hostname ด้วย
   ============================================================================ */


/* ── ขั้น 1 · สร้างโฟลเดอร์ให้ SQL Server เขียนได้ (ทำบนเครื่อง 250 ผ่าน RDP · cmd แบบ admin) ──
      mkdir E:\SQL_QueryLog
      icacls E:\SQL_QueryLog /grant "NT Service\MSSQL$DWH":(OI)(CI)M
   (ถ้าไม่มีสิทธิ์ RDP ให้ IT ทำ 2 บรรทัดนี้ให้) */


/* ── ขั้น 2 · สร้าง XE session เขียนลงไฟล์ · เปิดเองทุกครั้งที่ service start ──────────────
      เก็บ: คำสั่งที่รันเสร็จ (batch + RPC) · ใคร · เครื่องไหน · โปรแกรมอะไร · ฐานไหน · ใช้เวลา · กี่แถว
      ไม่เก็บ: งานโหลดของเราเอง (Python) และ telemetry → ไม่งั้นไฟล์เต็มด้วย insert หลักล้านครั้ง
      ขนาด: ไฟล์ละ 100 MB × 50 ไฟล์ = 5 GB แล้ววนทับไฟล์เก่าสุด (ถ้าอยากเก็บนานกว่านั้น → ขั้น 4) */
CREATE EVENT SESSION [ssot_query_log] ON SERVER
ADD EVENT sqlserver.sql_batch_completed (
    ACTION (sqlserver.username, sqlserver.client_hostname, sqlserver.client_app_name,
            sqlserver.database_name, sqlserver.session_id)
    WHERE  sqlserver.client_app_name <> N'Python'
      AND  sqlserver.client_app_name <> N'SQLServerCEIP'
      AND  sqlserver.is_system = 0),
ADD EVENT sqlserver.rpc_completed (
    ACTION (sqlserver.username, sqlserver.client_hostname, sqlserver.client_app_name,
            sqlserver.database_name, sqlserver.session_id)
    WHERE  sqlserver.client_app_name <> N'Python'
      AND  sqlserver.client_app_name <> N'SQLServerCEIP'
      AND  sqlserver.is_system = 0
      AND  object_name <> N'sp_reset_connection'),
ADD EVENT sqlserver.login (                          -- ใคร login เข้ามาเมื่อไหร่ จากเครื่องไหน
    ACTION (sqlserver.username, sqlserver.client_hostname, sqlserver.client_app_name)
    WHERE  sqlserver.client_app_name <> N'Python' AND sqlserver.is_system = 0)
ADD TARGET package0.event_file (
    SET filename = N'E:\SQL_QueryLog\ssot_query_log.xel',
        max_file_size = 100,                         -- MB ต่อไฟล์
        max_rollover_files = 50)
WITH (STARTUP_STATE = ON,                            -- เปิดเองหลังรีสตาร์ต
      MAX_DISPATCH_LATENCY = 30 SECONDS,
      EVENT_RETENTION_MODE = ALLOW_SINGLE_EVENT_LOSS); -- ถ้าเครื่องยุ่ง ยอมทิ้ง event ดีกว่าทำให้ query ช้า
GO
ALTER EVENT SESSION [ssot_query_log] ON SERVER STATE = START;
GO


/* ── ขั้น 3 · อ่าน log จากไฟล์ (รันได้ตลอด) ─────────────────────────────────────────────── */
SELECT DATEADD(HOUR, 7, x.value('(event/@timestamp)[1]', 'datetime2(0)'))          AS time_th,
       x.value('(event/@name)[1]', 'varchar(40)')                                   AS event,
       x.value('(event/action[@name="username"]/value)[1]',        'nvarchar(128)') AS username,
       x.value('(event/action[@name="client_hostname"]/value)[1]', 'nvarchar(128)') AS host,
       x.value('(event/action[@name="client_app_name"]/value)[1]', 'nvarchar(256)') AS app,
       x.value('(event/action[@name="database_name"]/value)[1]',   'nvarchar(128)') AS db,
       x.value('(event/data[@name="duration"]/value)[1]', 'bigint') / 1000          AS duration_ms,
       x.value('(event/data[@name="row_count"]/value)[1]', 'bigint')                AS row_count,
       COALESCE(x.value('(event/data[@name="batch_text"]/value)[1]', 'nvarchar(max)'),
                x.value('(event/data[@name="statement"]/value)[1]',  'nvarchar(max)')) AS sql_text
FROM (SELECT CAST(event_data AS xml) AS x
      FROM sys.fn_xe_file_target_read_file(N'E:\SQL_QueryLog\ssot_query_log*.xel', NULL, NULL, NULL)) f
-- WHERE x.value('(event/action[@name="username"]/value)[1]', 'nvarchar(128)') = N'mcp-conn'
ORDER BY time_th DESC;


/* ── ขั้น 4 (ถ้าอยากเก็บนานกว่า 5 GB) · คัดลอกจากไฟล์ลงตารางทุกคืน แล้วลบที่เกิน 180 วัน ───────
      ตารางอยู่ใน schema meta ของเรา · ตั้งเป็น SQL Agent job รัน 01:00 ทุกวัน (หลังงานโหลด 00:00) */
/*
USE [_db1_3f9c2a7e-8b41-4d6f-9c25-1a7e5c0d2b8f];
CREATE TABLE meta.query_log (
    time_th      datetime2(0)   NOT NULL,
    event        varchar(40)    NOT NULL,
    username     nvarchar(128)  NULL,
    host         nvarchar(128)  NULL,
    app          nvarchar(256)  NULL,
    db           nvarchar(128)  NULL,
    duration_ms  bigint         NULL,
    row_count    bigint         NULL,
    sql_text     nvarchar(max)  NULL,
    file_name    nvarchar(260)  NOT NULL,
    file_offset  bigint         NOT NULL);
CREATE CLUSTERED INDEX cx_query_log ON meta.query_log (time_th);

-- เนื้อ job: อ่านต่อจากไฟล์/ตำแหน่งล่าสุดที่เคยอ่าน → ไม่ซ้ำ
DECLARE @f nvarchar(260), @o bigint;
SELECT TOP 1 @f = file_name, @o = file_offset FROM meta.query_log ORDER BY time_th DESC, file_offset DESC;
INSERT INTO meta.query_log
SELECT DATEADD(HOUR, 7, x.value('(event/@timestamp)[1]', 'datetime2(0)')),
       x.value('(event/@name)[1]', 'varchar(40)'),
       x.value('(event/action[@name="username"]/value)[1]',        'nvarchar(128)'),
       x.value('(event/action[@name="client_hostname"]/value)[1]', 'nvarchar(128)'),
       x.value('(event/action[@name="client_app_name"]/value)[1]', 'nvarchar(256)'),
       x.value('(event/action[@name="database_name"]/value)[1]',   'nvarchar(128)'),
       x.value('(event/data[@name="duration"]/value)[1]', 'bigint') / 1000,
       x.value('(event/data[@name="row_count"]/value)[1]', 'bigint'),
       COALESCE(x.value('(event/data[@name="batch_text"]/value)[1]', 'nvarchar(max)'),
                x.value('(event/data[@name="statement"]/value)[1]',  'nvarchar(max)')),
       f.file_name, f.file_offset
FROM (SELECT CAST(event_data AS xml) AS x, file_name, file_offset
      FROM sys.fn_xe_file_target_read_file(N'E:\SQL_QueryLog\ssot_query_log*.xel', NULL, @f, @o)) f
WHERE @f IS NULL OR NOT (f.file_name = @f AND f.file_offset = @o);
DELETE FROM meta.query_log WHERE time_th < DATEADD(DAY, -180, SYSDATETIME());
*/


/* ── ปิด / ลบ ────────────────────────────────────────────────────────────────────────────
ALTER EVENT SESSION [ssot_query_log] ON SERVER STATE = STOP;    -- หยุดชั่วคราว
ALTER EVENT SESSION [ssot_query_log] ON SERVER STATE = START;   -- เปิดใหม่
DROP EVENT SESSION  [ssot_query_log] ON SERVER;                 -- ลบทิ้ง (ไฟล์ .xel ยังอยู่ ลบเองในโฟลเดอร์)
*/
