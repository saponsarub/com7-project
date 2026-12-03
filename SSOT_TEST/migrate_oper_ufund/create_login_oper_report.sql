-- สร้าง login สำหรับทีมใช้อ่านรายงาน UFUND · เข้าได้เฉพาะฐาน [Public-Zone] แบบอ่านอย่างเดียว (26 พ.ย. 2026)
-- เครื่อง 192.168.43.250,18963 (CI-SRV\DWH) · ต้องรันด้วย login ที่เป็น sysadmin / securityadmin
-- ⚠ ไม่เก็บรหัสผ่านในไฟล์นี้: แทน <<PASSWORD>> ตอนรันเท่านั้น แล้วเก็บรหัสในที่ปลอดภัย (password manager) · ห้าม commit ไฟล์ที่ใส่รหัสแล้ว
--
-- ตรวจแล้ว 26 พ.ย. 2026: guest ปิดอยู่ในฐาน _db1_… / Conceptual / Public-Zone → login ใหม่เข้าฐานอื่นไม่ได้ (ยกเว้นฐานระบบ master / tempdb / msdb ซึ่งเป็นค่าปกติ)
-- หมายเหตุ: role public ของเครื่องมีสิทธิ์ VIEW ANY DATABASE → ใน SSMS จะ "เห็นชื่อ" ฐานอื่น แต่เปิดเข้าไม่ได้

USE [master];
GO
IF SUSER_ID(N'oper-report-31199') IS NULL
    CREATE LOGIN [oper-report-31199]
        WITH PASSWORD = N'<<PASSWORD>>',
             DEFAULT_DATABASE = [Public-Zone],
             CHECK_POLICY = ON,          -- บังคับนโยบายรหัสผ่านของ Windows (ยาว · ซับซ้อน · lockout)
             CHECK_EXPIRATION = OFF;     -- บัญชีสำหรับรายงาน: ไม่ให้รหัสหมดอายุเอง (เปลี่ยนเป็น ON ถ้านโยบายบริษัทกำหนด)
GO

USE [Public-Zone];
GO
IF DATABASE_PRINCIPAL_ID(N'oper-report-31199') IS NULL
    CREATE USER [oper-report-31199] FOR LOGIN [oper-report-31199] WITH DEFAULT_SCHEMA = [Operation];
GO
-- อ่านได้ทุกตารางในฐาน Public-Zone (รวมตารางที่จะเพิ่มในอนาคต) · เขียน / ลบ / สร้างไม่ได้
ALTER ROLE [db_datareader] ADD MEMBER [oper-report-31199];
GO
-- ถ้าอยากจำกัดแค่ schema Operation แทนทั้งฐาน: ใช้บรรทัดนี้แทน ALTER ROLE ด้านบน
-- GRANT SELECT ON SCHEMA::[Operation] TO [oper-report-31199];

-- ตรวจผล
SELECT p.name, p.type_desc, p.default_database_name, p.is_disabled
FROM sys.server_principals p WHERE p.name = N'oper-report-31199';
SELECT r.name AS role_name FROM sys.database_role_members m
JOIN sys.database_principals r ON r.principal_id = m.role_principal_id
WHERE m.member_principal_id = DATABASE_PRINCIPAL_ID(N'oper-report-31199');

-- ทดสอบด้วยการสวมสิทธิ์ (ไม่ต้อง login ใหม่)
EXECUTE AS LOGIN = N'oper-report-31199';
    SELECT TOP 5 * FROM [Public-Zone].Operation.Ufund_App;              -- ต้องได้
    SELECT TOP 5 * FROM [Public-Zone].Operation.Ufund_Portfolio;        -- ต้องได้
    SELECT HAS_DBACCESS(N'_db1_3f9c2a7e-8b41-4d6f-9c25-1a7e5c0d2b8f') AS ssot_db,   -- ต้องได้ 0
           HAS_DBACCESS(N'Conceptual') AS conceptual_db;                          -- ต้องได้ 0
REVERT;
GO

-- ยกเลิก (ถ้าต้องการ)
-- USE [Public-Zone]; DROP USER [oper-report-31199];
-- USE [master]; DROP LOGIN [oper-report-31199];
