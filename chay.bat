@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
py -3.10 database\khoi_tao.py
if errorlevel 1 goto loi
echo.
echo Mo trinh duyet tai http://127.0.0.1:8026  (dong cua so nay de tat may chu)
start "" http://127.0.0.1:8026
py -3.10 -m uvicorn main:app --app-dir server --host 127.0.0.1 --port 8026
:loi
pause
