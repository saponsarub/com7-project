@echo off
rem EV7 map + GI Sales Pulse for OTHER PCs on the office network: http://<this PC's IP>:8080
rem Refuses to start without a login (EV7_USER / EV7_PASS) - the map data has plates and positions (PDPA).
rem Set the login once (PowerShell):  [Environment]::SetEnvironmentVariable('EV7_USER','ops','User')
rem                                   [Environment]::SetEnvironmentVariable('EV7_PASS',(Read-Host 'password'),'User')
rem Windows Firewall must allow TCP 8080 from the local subnet (see scripts\taxi\server\README.md).
title EV7 server (LAN)
if "%EV7_USER%"=="" goto nologin
if "%EV7_PASS%"=="" goto nologin
set HOST=0.0.0.0
for /f "usebackq delims=" %%i in (`powershell -NoProfile -Command "(Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -like '192.168.*' -or $_.IPAddress -like '172.*' } | Select-Object -First 1).IPAddress"`) do set LANIP=%%i
echo.
echo   Open from other PCs:  http://%LANIP%:8080/          (map)
echo                         http://%LANIP%:8080/gi.html   (GI dashboard + AI chat)
echo   Login: user %EV7_USER% + the password you set
echo.
call "%~dp0run_local.bat"
goto :eof
:nologin
echo EV7_USER / EV7_PASS are not set - not opening the web to other PCs.
echo Set them once in PowerShell (then open a NEW window):
echo   [Environment]::SetEnvironmentVariable('EV7_USER','ops','User')
echo   [Environment]::SetEnvironmentVariable('EV7_PASS',(Read-Host 'password'),'User')
pause
