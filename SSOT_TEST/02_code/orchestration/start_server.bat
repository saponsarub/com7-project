@echo off
rem Prefect server (web UI :4200) - closing this window stops the server
rem No password set  -> this PC only (http://127.0.0.1:4200)
rem Password set     -> also other PCs on the office network (http://<this PC's IP>:4200), login required
rem   set once (PowerShell):  $a = 'admin:' + (Read-Host 'Prefect password')
rem                           [Environment]::SetEnvironmentVariable('PREFECT_SERVER_API_AUTH_STRING',$a,'User')
rem                           [Environment]::SetEnvironmentVariable('PREFECT_API_AUTH_STRING',$a,'User')
rem   Windows Firewall must allow TCP 4200 from the local subnet.
title Prefect server
if "%PREFECT_SERVER_API_AUTH_STRING%"=="" goto local
for /f "usebackq delims=" %%i in (`powershell -NoProfile -Command "(Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -like '192.168.*' -or $_.IPAddress -like '172.*' } | Select-Object -First 1).IPAddress"`) do set LANIP=%%i
set PREFECT_SERVER_API_HOST=0.0.0.0
set PREFECT_SERVER_UI_API_URL=http://%LANIP%:4200/api
echo Prefect UI for other PCs: http://%LANIP%:4200  (login required)
:local
"%USERPROFILE%\anaconda3\python.exe" -m prefect server start
