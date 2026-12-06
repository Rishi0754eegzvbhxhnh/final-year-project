@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"
title SignalScout Backup

REM Create backup directory if it doesn't exist
if not exist "backups" mkdir backups

REM Generate timestamp
for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set datetime=%%I
set timestamp=%datetime:~0,8%-%datetime:~8,6%

echo SignalScout Backup - %timestamp%
echo ======================================

REM Backup database
if exist "data\app.db" (
    echo Backing up database...
    copy "data\app.db" "backups\app.db.%timestamp%"
    echo   ✓ Database backed up: backups\app.db.%timestamp%
) else (
    echo   ⚠ No database found to backup
)

REM Backup .env file
if exist ".env" (
    echo Backing up configuration...
    copy ".env" "backups\.env.%timestamp%"
    echo   ✓ Configuration backed up: backups\.env.%timestamp%
) else (
    echo   ⚠ No .env file found
)

REM Backup logs (if any)
if exist "logs\*" (
    echo Backing up logs...
    if not exist "backups\logs" mkdir "backups\logs"
    xcopy /E /I /Y "logs" "backups\logs\%timestamp%"
    echo   ✓ Logs backed up: backups\logs\%timestamp%
)

REM Create full backup archive (requires tar or 7zip)
echo Creating full backup archive...
where tar >nul 2>&1
if %errorlevel% equ 0 (
    tar -czf "backups\signalscout_full_%timestamp%.tar.gz" data logs models .env 2>nul
    if %errorlevel% equ 0 (
        echo   ✓ Full backup created: backups\signalscout_full_%timestamp%.tar.gz
    )
) else (
    echo   ⚠ tar not found - skipping archive creation
    echo     Install Git for Windows to get tar, or use 7-Zip manually
)

REM Clean old backups (keep last 30 days)
echo.
echo Cleaning old backups (keeping last 30)...
for /f "skip=30 delims=" %%F in ('dir /b /o-d "backups\app.db.*" 2^>nul') do (
    del "backups\%%F"
    echo   Deleted old backup: %%F
)

echo.
echo ======================================
echo Backup complete!
echo Location: %cd%\backups
echo.
echo To restore:
echo   1. Stop the application: Ctrl+C in run.bat window
echo   2. Copy desired backup to data\app.db
echo   3. Start the application: run.bat
echo.
pause
