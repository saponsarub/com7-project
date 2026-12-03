@echo off
rem Closing-letter web on this PC only: http://127.0.0.1:8090
title Closing letters
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"
if "%PORT%"=="" set PORT=8090
"%USERPROFILE%\anaconda3\python.exe" -m uvicorn app:app --host 127.0.0.1 --port %PORT%
