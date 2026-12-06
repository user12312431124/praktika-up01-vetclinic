@echo off
chcp 65001 >nul
echo === Остановка зависших установщиков PostgreSQL ===
taskkill /F /IM postgresql-18.7-2-windows-x64.exe >nul 2>&1
taskkill /F /IM winget.exe >nul 2>&1
timeout /t 2 /nobreak >nul

echo === Запуск чистой установки PostgreSQL 18 ===
set "EXE=%LOCALAPPDATA%\Temp\WinGet\PostgreSQL.PostgreSQL.18.18.7-2\postgresql-18.7-2-windows-x64.exe"
if not exist "%EXE%" (
  echo Инсталлятор не найден. Скачиваю через winget...
  winget install --id PostgreSQL.PostgreSQL.18 -e --accept-package-agreements --accept-source-agreements
  goto :after
)

"%EXE%" --mode unattended --unattendedmodeui minimal --superpassword postgres --serverport 5432 --disable-components stackbuilder

:after
echo.
if exist "C:\Program Files\PostgreSQL\18\bin\psql.exe" (
  echo BIN OK
) else (
  echo BIN MISSING
)
if exist "C:\Program Files\PostgreSQL\18\data" (
  echo DATA OK
) else (
  echo DATA MISSING - возможно сервис ещё стартует
)

echo.
echo Пароль пользователя postgres: postgres
echo Порт: 5432
echo.
pause
