/* ============================================================================
   ตารางเก็บ log การ query ถาวร · อยู่ใน schema meta ของเรา (ฐาน _db1_ บนเครื่อง 250)
   ----------------------------------------------------------------------------
   ขั้น 1  สร้างตาราง meta.query_log            ← อยู่ในขอบเขตเรา ทำได้เลย
   ขั้น 2  สร้าง proc meta.usp_collect_query_log ← ดึง event ใหม่ลงตาราง (ไม่ซ้ำ) + ลบที่เกิน 180 วัน
   ขั้น 3  ตั้งเวลาเรียก proc                  ← Task Scheduler (collect_query_log.py) หรือ SQL Agent job
   ----------------------------------------------------------------------------
   แหล่ง log (@source)
     'ring' = XE "Monitor_MCP_Conn" ที่มีอยู่แล้ว · ใช้ได้ทันที ไม่ต้องขออนุญาต
              แต่เก็บได้แค่ 1,000 event ล่าสุด → ต้องดึงถี่ (ทุก 5 นาที) และช่วงที่เราโหลด migrate จะตกหล่น
     'file' = XE "ssot_query_log" ลงไฟล์ (query_log_permanent.sql) · ครบกว่า · ต้องขออนุญาตเจ้าของ 250 ก่อน
   ============================================================================ */
USE [_db1_3f9c2a7e-8b41-4d6f-9c25-1a7e5c0d2b8f];
GO

/* ── ขั้น 1 · ตาราง ─────────────────────────────────────────────────────────────────── */
IF OBJECT_ID('meta.query_log') IS NULL
BEGIN
    CREATE TABLE meta.query_log (
        log_id        bigint IDENTITY(1,1) NOT NULL,
        source        varchar(10)    NOT NULL,            -- ring | file
        time_utc      datetime2(3)   NOT NULL,            -- เวลาที่คำสั่งรันเสร็จ (UTC ตามที่ XE เก็บ)
        time_th       AS DATEADD(HOUR, 7, time_utc),      -- เวลาไทย (คำนวณให้)
        event         varchar(40)    NOT NULL,            -- sql_batch_completed | rpc_completed | login
        username      nvarchar(128)  NULL,
        host          nvarchar(128)  NULL,                -- ชื่อเครื่องที่ต่อเข้ามา (login เดียวใช้หลายคน → ดูตัวนี้)
        app           nvarchar(256)  NULL,                -- DBeaver / SSMS / Python ...
        db            nvarchar(128)  NULL,                -- (แหล่ง ring ไม่มี)
        duration_ms   bigint         NULL,
        row_count     bigint         NULL,
        sql_text      nvarchar(max)  NULL,
        sql_hash      varbinary(32)  NULL,                -- ใช้กันแถวซ้ำ
        file_name     nvarchar(260)  NULL,                -- (แหล่ง file) อ่านต่อจากตรงนี้รอบหน้า
        file_offset   bigint         NULL,
        collected_at  datetime2(0)   NOT NULL CONSTRAINT df_query_log_collected DEFAULT SYSDATETIME(),
        CONSTRAINT pk_query_log PRIMARY KEY NONCLUSTERED (log_id));
    CREATE CLUSTERED INDEX cx_query_log_time ON meta.query_log (time_utc);
    CREATE INDEX ix_query_log_user ON meta.query_log (username, time_utc) INCLUDE (host, app);
END
GO

/* ── ขั้น 2 · proc ดึง log ลงตาราง ─────────────────────────────────────────────────────
   EXEC meta.usp_collect_query_log;                       -- ring (ค่าเริ่มต้น)
   EXEC meta.usp_collect_query_log @source = 'file';      -- หลังสร้าง XE ลงไฟล์แล้ว
   คืนค่า: จำนวนแถวที่เพิ่ม · ช่วงเวลา · จำนวนที่ลบ                                          */
CREATE OR ALTER PROCEDURE meta.usp_collect_query_log
    @source      varchar(10)   = 'ring',
    @keep_days   int           = 180,
    @file_path   nvarchar(260) = N'E:\SQL_QueryLog\ssot_query_log*.xel',
    @skip_app    nvarchar(128) = N'Python'                -- ไม่เก็บงานโหลดของเราเอง (ไม่งั้นล้นด้วย insert)
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @x xml, @last_file nvarchar(260), @last_off bigint, @added int, @deleted int;

    CREATE TABLE #e (time_utc datetime2(3), event varchar(40), username nvarchar(128), host nvarchar(128),
                     app nvarchar(256), db nvarchar(128), duration_ms bigint, row_count bigint,
                     sql_text nvarchar(max), file_name nvarchar(260), file_offset bigint);

    IF @source = 'ring'
    BEGIN
        SELECT @x = CAST(t.target_data AS xml)            -- โหลด XML ครั้งเดียว (เร็วกว่าใช้ CTE มาก)
        FROM sys.dm_xe_session_targets t
        JOIN sys.dm_xe_sessions s ON s.address = t.event_session_address
        WHERE s.name = N'Monitor_MCP_Conn' AND t.target_name = N'ring_buffer';

        INSERT #e (time_utc, event, username, host, app, duration_ms, row_count, sql_text)
        SELECT e.value('@timestamp', 'datetime2(3)'),
               e.value('@name', 'varchar(40)'),
               e.value('(action[@name="username"]/value)[1]',        'nvarchar(128)'),
               e.value('(action[@name="client_hostname"]/value)[1]', 'nvarchar(128)'),
               e.value('(action[@name="client_app_name"]/value)[1]', 'nvarchar(256)'),
               e.value('(data[@name="duration"]/value)[1]', 'bigint') / 1000,
               e.value('(data[@name="row_count"]/value)[1]', 'bigint'),
               COALESCE(e.value('(data[@name="batch_text"]/value)[1]', 'nvarchar(max)'),
                        e.value('(data[@name="statement"]/value)[1]',  'nvarchar(max)'),
                        e.value('(action[@name="sql_text"]/value)[1]', 'nvarchar(max)'))
        FROM @x.nodes('RingBufferTarget/event') n(e);
    END
    ELSE IF @source = 'file'
    BEGIN
        SELECT TOP 1 @last_file = file_name, @last_off = file_offset     -- อ่านต่อจากที่ค้างไว้
        FROM meta.query_log WHERE source = 'file' ORDER BY time_utc DESC, file_offset DESC;

        INSERT #e
        SELECT x.value('(event/@timestamp)[1]', 'datetime2(3)'),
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
              FROM sys.fn_xe_file_target_read_file(@file_path, NULL, @last_file, @last_off)) f;
    END
    ELSE
        THROW 50001, 'source ต้องเป็น ring หรือ file', 1;

    INSERT meta.query_log (source, time_utc, event, username, host, app, db, duration_ms, row_count,
                           sql_text, sql_hash, file_name, file_offset)
    SELECT @source, e.time_utc, e.event, e.username, e.host, e.app, e.db, e.duration_ms, e.row_count,
           e.sql_text, HASHBYTES('SHA2_256', ISNULL(e.sql_text, N'')), e.file_name, e.file_offset
    FROM #e e
    WHERE ISNULL(e.app, N'') <> @skip_app
      AND NOT EXISTS (SELECT 1 FROM meta.query_log q                    -- กันซ้ำ (รอบก่อนดึงไปแล้ว)
                      WHERE q.time_utc = e.time_utc
                        AND q.event = e.event
                        AND ISNULL(q.username, N'') = ISNULL(e.username, N'')
                        AND ISNULL(q.host, N'')     = ISNULL(e.host, N'')
                        AND q.sql_hash = HASHBYTES('SHA2_256', ISNULL(e.sql_text, N'')));
    SET @added = @@ROWCOUNT;

    DELETE FROM meta.query_log WHERE time_utc < DATEADD(DAY, -@keep_days, SYSUTCDATETIME());
    SET @deleted = @@ROWCOUNT;

    SELECT @source AS source, @added AS rows_added, @deleted AS rows_deleted,
           (SELECT COUNT(*) FROM #e) AS events_seen,
           DATEADD(HOUR, 7, (SELECT MIN(time_utc) FROM #e)) AS oldest_seen_th,
           DATEADD(HOUR, 7, (SELECT MAX(time_utc) FROM #e)) AS newest_seen_th;
END
GO

/* ── ดู log ─────────────────────────────────────────────────────────────────────────── */
SELECT TOP 200 time_th, username, host, app, db, duration_ms, row_count, sql_text
FROM meta.query_log
-- WHERE username = N'mcp-conn' AND time_th >= '2026-11-20'
ORDER BY time_utc DESC;

-- สรุปรายคน/เครื่อง
SELECT username, host, app, COUNT(*) AS queries, MIN(time_th) AS first_seen, MAX(time_th) AS last_seen
FROM meta.query_log GROUP BY username, host, app ORDER BY queries DESC;


/* ── ขั้น 3 (ทางเลือก) · SQL Agent job ทุก 5 นาที — รันบนเครื่อง 250 เอง ไม่ต้องเปิดเครื่องเรา
      ⚠ job อยู่ใน msdb = นอกขอบเขต _db1_ → ขออนุญาตเจ้าของ 250 ก่อน
USE msdb;
EXEC sp_add_job         @job_name = N'SSOT collect query log';
EXEC sp_add_jobstep     @job_name = N'SSOT collect query log', @step_name = N'collect',
                        @database_name = N'_db1_3f9c2a7e-8b41-4d6f-9c25-1a7e5c0d2b8f',
                        @command = N'EXEC meta.usp_collect_query_log @source = ''ring'';';
EXEC sp_add_jobschedule @job_name = N'SSOT collect query log', @name = N'every 5 min',
                        @freq_type = 4, @freq_interval = 1, @freq_subday_type = 4, @freq_subday_interval = 5;
EXEC sp_add_jobserver   @job_name = N'SSOT collect query log';
*/

/* ── ลบทิ้ง ────────────────────────────────────────────────────────────────────────────
DROP PROCEDURE meta.usp_collect_query_log;
DROP TABLE meta.query_log;
*/
