@echo off
rem EV7 map + GI Sales Pulse + AI assistant on this machine only: http://127.0.0.1:8080  (GI dashboard: /gi.html)
rem The API key is read from the file below at start - it is never copied into the web files.
rem To let other PCs open it: set HOST=0.0.0.0 and set EV7_USER / EV7_PASS first (basic auth) - the map data has plates.
title EV7 server
set PYTHONIOENCODING=utf-8
if "%ANTHROPIC_API_KEY_FILE%"=="" set ANTHROPIC_API_KEY_FILE=D:\token_claude_tan.txt
if "%WEB_DIR%"=="" set WEB_DIR=D:\Taxi\dashboard_v5
if "%GI_AGG_DB%"=="" set GI_AGG_DB=D:\Taxi\gicore\gicore_agg.db
if "%EV7_MODEL%"=="" set EV7_MODEL=claude-sonnet-5-5
if "%EV7_DAILY_USD%"=="" set EV7_DAILY_USD=2
if "%HOST%"=="" set HOST=127.0.0.1
if "%PORT%"=="" set PORT=8080
"%USERPROFILE%\anaconda3\python.exe" -m uvicorn app:app --app-dir "%~dp0." --host %HOST% --port %PORT%
