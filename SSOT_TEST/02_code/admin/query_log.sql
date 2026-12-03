/* ============================================================================
   ดู log การ query ของ account อื่นบนเครื่อง 250 (SQL Server 2025 · login ของเราเป็น sysadmin)
   อ่านอย่างเดียว · รันใน SSMS / Azure Data Studio ทีละก้อน
   ----------------------------------------------------------------------------
   ① ตอนนี้ใครต่ออยู่ / กำลังรันอะไร          → sys.dm_exec_sessions + requests (สด ๆ)
   ② ย้อนหลังล่าสุด 1,000 คำสั่ง (ทุก account) → XE session "Monitor_MCP_Conn" ที่มีคนตั้งไว้แล้ว
   ③ คำสั่งหนัก ๆ ในฐาน _db1_ ย้อนหลังหลายวัน → Query Store (ไม่มีชื่อ user)
   ④ login สำเร็จ/ล้มเหลว                       → error log
   ไม่มีที่ไหนเก็บ "ทุกคำสั่งของทุกคนย้อนหลังทั้งหมด" ถ้าไม่ได้ตั้งไว้ก่อน → ดูท้ายไฟล์
   ============================================================================ */


/* ① ใครต่ออยู่ตอนนี้ + คำสั่งที่กำลังรัน -------------------------------------- */
SELECT s.session_id, s.login_name, s.host_name, s.program_name,
       DB_NAME(s.database_id)        AS db,
       s.login_time, s.last_request_end_time,
       r.status, r.command, r.start_time,
       r.total_elapsed_time / 1000   AS elapsed_s,
       r.blocking_session_id,
       t.text                        AS sql_running
FROM sys.dm_exec_sessions s
LEFT JOIN sys.dm_exec_requests r ON r.session_id = s.session_id
OUTER APPLY sys.dm_exec_sql_text(r.sql_handle) t
WHERE s.is_user_process = 1
  -- AND s.login_name = N'mcp-conn'          -- กรองราย account
ORDER BY s.login_name, s.session_id;


/* ①-b คำสั่งล่าสุดของแต่ละ session (แม้ตอนนี้ว่างอยู่) ---------------------------- */
SELECT s.session_id, s.login_name, s.host_name, s.last_request_end_time, t.text AS last_sql
FROM sys.dm_exec_sessions s
JOIN sys.dm_exec_connections c ON c.session_id = s.session_id
OUTER APPLY sys.dm_exec_sql_text(c.most_recent_sql_handle) t
WHERE s.is_user_process = 1
ORDER BY s.last_request_end_time DESC;


/* ② ย้อนหลัง 1,000 คำสั่งล่าสุดของทุก account (XE "Monitor_MCP_Conn")
      เก็บใน ring_buffer = หน่วยความจำ · เต็มแล้ววนทับ · รีสตาร์ต service แล้วหาย
      เก็บ: เวลา · username · เครื่อง · โปรแกรม · คำสั่ง · ใช้เวลา · อ่านกี่ page · กี่แถว
      ⚠ ตอนเราโหลด migrate อยู่ 1,000 ช่องจะเต็มด้วย insert ของเราเองในไม่ถึงวินาที (เทส 19 พ.ย.: 885/885 เป็นของเรา)
        → ดูของคนอื่นได้ตอนที่เราไม่ได้โหลด · รันนาน ~20 วินาที ------- */
DECLARE @d xml = (                                  -- โหลด XML ครั้งเดียว (ใช้ CTE จะช้ามาก เพราะแปลง 8 MB ซ้ำทุกคอลัมน์)
    SELECT CAST(t.target_data AS xml)
    FROM sys.dm_xe_session_targets t
    JOIN sys.dm_xe_sessions s ON s.address = t.event_session_address
    WHERE s.name = N'Monitor_MCP_Conn' AND t.target_name = N'ring_buffer');
SELECT DATEADD(HOUR, 7, e.value('@timestamp', 'datetime2'))               AS time_th,   -- XE เก็บเวลา UTC
       e.value('(action[@name="username"]/value)[1]',        'nvarchar(128)') AS username,
       e.value('(action[@name="client_hostname"]/value)[1]', 'nvarchar(128)') AS host,
       e.value('(action[@name="client_app_name"]/value)[1]', 'nvarchar(256)') AS app,
       e.value('@name', 'varchar(40)')                                        AS event,
       e.value('(data[@name="duration"]/value)[1]', 'bigint') / 1000          AS duration_ms,
       e.value('(data[@name="logical_reads"]/value)[1]', 'bigint')            AS logical_reads,
       e.value('(data[@name="row_count"]/value)[1]', 'bigint')                AS row_count,
       COALESCE(e.value('(data[@name="batch_text"]/value)[1]', 'nvarchar(max)'),
                e.value('(data[@name="statement"]/value)[1]',  'nvarchar(max)'),
                e.value('(action[@name="sql_text"]/value)[1]', 'nvarchar(max)')) AS sql_text
FROM @d.nodes('RingBufferTarget/event') n(e)
-- WHERE e.value('(action[@name="username"]/value)[1]', 'nvarchar(128)') = N'mcp-conn'
ORDER BY time_th DESC;


/* ③ Query Store ของฐานที่เลือก — คำสั่งที่กินเวลารวมมากสุด 7 วัน (ไม่มีชื่อ user) ---------- */
-- USE [_db1_3f9c2a7e-8b41-4d6f-9c25-1a7e5c0d2b8f];
SELECT TOP 50
       qt.query_sql_text,
       SUM(rs.count_executions)                                  AS runs,
       CAST(SUM(rs.avg_duration * rs.count_executions) / 1e6 AS decimal(12,1)) AS total_s,
       CAST(MAX(rs.max_duration) / 1e6 AS decimal(12,1))         AS max_s,
       CAST(MAX(rs.last_execution_time) AS datetime2(0))         AS last_run_utc
FROM sys.query_store_query_text qt
JOIN sys.query_store_query q          ON q.query_text_id = qt.query_text_id
JOIN sys.query_store_plan p           ON p.query_id      = q.query_id
JOIN sys.query_store_runtime_stats rs ON rs.plan_id      = p.plan_id
WHERE rs.last_execution_time > DATEADD(DAY, -7, SYSUTCDATETIME())
GROUP BY qt.query_sql_text
ORDER BY total_s DESC;


/* ④ login สำเร็จ/ล้มเหลว จาก error log (ปกติ log แค่ login ล้มเหลว) ------------------- */
EXEC sys.xp_readerrorlog 0, 1, N'Login failed';
-- EXEC sys.xp_readerrorlog 0, 1, N'Login succeeded';   -- มีเฉพาะถ้าตั้ง audit login = both


/* ============================================================================
   อยากได้ log ถาวร (ทุกคำสั่ง · ทุก account · ย้อนหลังหลายวัน)
   = สร้าง XE session ใหม่เขียนลงไฟล์ · เป็นการเปลี่ยนค่าระดับ server
   → ขออนุญาตเจ้าของเครื่อง 250 ก่อน · ตัวอย่างด้านล่างถูก comment ไว้ ไม่รันเอง
   ----------------------------------------------------------------------------
CREATE EVENT SESSION [ssot_query_log] ON SERVER
ADD EVENT sqlserver.sql_batch_completed (
    ACTION (sqlserver.username, sqlserver.client_hostname, sqlserver.client_app_name, sqlserver.database_name)
    WHERE sqlserver.username <> N'NT SERVICE\SQLTELEMETRY$DWH'),
ADD EVENT sqlserver.rpc_completed (
    ACTION (sqlserver.username, sqlserver.client_hostname, sqlserver.client_app_name, sqlserver.database_name))
ADD TARGET package0.event_file (SET filename = N'D:\XE\ssot_query_log.xel', max_file_size = 100, max_rollover_files = 20)
WITH (STARTUP_STATE = ON, MAX_DISPATCH_LATENCY = 30 SECONDS);
ALTER EVENT SESSION [ssot_query_log] ON SERVER STATE = START;

-- อ่านไฟล์:
SELECT DATEADD(HOUR, 7, x.value('(event/@timestamp)[1]', 'datetime2')) AS time_th,
       x.value('(event/action[@name="username"]/value)[1]', 'nvarchar(128)') AS username,
       x.value('(event/data[@name="batch_text"]/value)[1]', 'nvarchar(max)') AS sql_text
FROM (SELECT CAST(event_data AS xml) x FROM sys.fn_xe_file_target_read_file(N'D:\XE\ssot_query_log*.xel', NULL, NULL, NULL)) f;
   ============================================================================ */
