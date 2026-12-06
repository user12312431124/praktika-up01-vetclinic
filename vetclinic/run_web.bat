@echo off
cd /d "%~dp0"
echo Откройте в браузере: http://127.0.0.1:8000
uvicorn web.main:app --reload --host 127.0.0.1 --port 8000
pause
