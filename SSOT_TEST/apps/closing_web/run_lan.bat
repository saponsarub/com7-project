@echo off
rem Closing-letter web for other PCs on the office network (login required - the page shows customer names)
rem set once (PowerShell):  [Environment]::SetEnvironmentVariable('CLOSING_USER','staff','User')
rem                         [Environment]::SetEnvironmentVariable('CLOSING_PASS',(Read-Host 'password'),'User')
rem firewall (admin):       New-NetFirewallRule -DisplayName 'Closing web 8090 (LAN)' -Direction Inbound -Protocol TCP -LocalPort 8090 -Action Allow -Profile Private,Domain -RemoteAddress LocalSubnet
title Closing letters (LAN)
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"
if "%CLOSING_USER%"=="" goto nologin
if "%CLOSING_PASS%"=="" goto nologin
if "%PORT%"=="" set PORT=8090
for /f "usebackq delims=" %%i in (`powershell -NoProfile -Command "(Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -like '192.168.*' -or $_.IPAddress -like '172.*' } | Select-Object -First 1).IPAddress"`) do set LANIP=%%i
echo Open from other PCs: http://%LANIP%:%PORT%  (user %CLOSING_USER%)
"%USERPROFILE%\anaconda3\python.exe" -m uvicorn app:app --host 0.0.0.0 --port %PORT%
goto :eof
:nologin
echo CLOSING_USER / CLOSING_PASS not set - refusing to open customer data to the network.
pause
