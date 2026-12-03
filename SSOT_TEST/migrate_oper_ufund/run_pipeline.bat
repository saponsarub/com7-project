@echo off
rem รัน pipeline อัปเดต UFUND (Ufund_App + Ufund_Portfolio) · ดับเบิลคลิกได้ หรือให้ Task Scheduler เรียก
rem ส่งตัวเลือกต่อได้ เช่น  run_pipeline.bat --quick   /   run_pipeline.bat --only portfolio
rem ต้องรันด้วย user ที่มี env SSOT_TEST_USER / SSOT_TEST_PWD และ Outlook (สำหรับอีเมลสรุป)
chcp 65001 >nul
cd /d "%~dp0"
"C:\Users\Sapon.S\anaconda3\python.exe" -u pipeline_ufund.py %*
exit /b %ERRORLEVEL%
