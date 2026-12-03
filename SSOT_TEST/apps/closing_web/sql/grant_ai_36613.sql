/* สิทธิ์ฐานข้อมูลของเว็บออกหนังสือปิดสัญญา · บัญชี AI-36613 (SQL login บนเครื่อง 250)
   ตรวจเมื่อ 3 ธ.ค. 2026: login มีอยู่แล้ว · เป็น user ในฐาน Public-Zone · อยู่ในกลุ่ม db_datareader
   = อ่านได้ทุกตารางใน Public-Zone (รวม collection.closed) แก้/เขียนไม่ได้ → เว็บใช้ได้ทันที ไม่ต้องรันอะไร

   ผู้ดูแลฐานข้อมูลเป็นคนรัน (SSMS) · เลือกแบบเดียว */

USE [Public-Zone];
GO

/* ── แบบ A: ระบุสิทธิ์ตารางนี้ไว้ชัด ๆ (ไม่กระทบสิทธิ์เดิม) ─────────────────── */
IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = N'AI-36613')
    CREATE USER [AI-36613] FOR LOGIN [AI-36613];
GRANT SELECT ON OBJECT::[collection].[closed] TO [AI-36613];
GO

/* ── แบบ B: ให้อ่านได้ "เฉพาะ" ตารางนี้ ตารางอื่นใน Public-Zone อ่านไม่ได้ ─────────
   ⚠️ ถ้า AI-36613 ใช้ที่อื่นด้วย (เช่น MCP หรือรายงาน) ที่อ่านตารางอื่นอยู่ จะใช้ไม่ได้ทันที — ถามเจ้าของบัญชีก่อน
ALTER ROLE db_datareader DROP MEMBER [AI-36613];
GRANT SELECT ON OBJECT::[collection].[closed] TO [AI-36613];
GO
*/

/* ── ตรวจผล ─────────────────────────────────────────────────────────────── */
SELECT u.name AS [user], r.name AS [role]
FROM sys.database_role_members m
JOIN sys.database_principals r ON r.principal_id = m.role_principal_id
JOIN sys.database_principals u ON u.principal_id = m.member_principal_id
WHERE u.name = N'AI-36613';

SELECT u.name AS [user], p.permission_name, p.state_desc,
       OBJECT_SCHEMA_NAME(p.major_id) + '.' + OBJECT_NAME(p.major_id) AS [object]
FROM sys.database_permissions p
JOIN sys.database_principals u ON u.principal_id = p.grantee_principal_id
WHERE u.name = N'AI-36613';
