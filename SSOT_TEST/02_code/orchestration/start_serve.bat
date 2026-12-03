@echo off
rem Wait for Prefect server, then run scheduled flows (CRM 01:00, UFUND 02:00 Thai time)
rem Closing this window stops the schedule
title Prefect serve
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"
:wait
if "%PREFECT_API_AUTH_STRING%"=="" (set CURLAUTH=) else (set CURLAUTH=-u "%PREFECT_API_AUTH_STRING%")
curl -s -f -m 3 %CURLAUTH% http://127.0.0.1:4200/api/health >nul 2>&1 || (echo waiting for Prefect server ... & timeout /t 5 /nobreak >nul & goto wait)
"%USERPROFILE%\anaconda3\python.exe" flows.py serve
