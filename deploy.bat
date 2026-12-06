@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"
title SignalScout Deployment

echo ==================================
echo SignalScout Deployment
echo ==================================
echo.

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo Error: Docker is not installed. Please install Docker Desktop first.
    echo Download from: https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
)

REM Check if Docker Compose is installed
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo Error: Docker Compose is not installed.
    pause
    exit /b 1
)

REM Check if .env exists
if not exist ".env" (
    echo Creating .env from .env.production...
    copy .env.production .env
    echo.
    echo WARNING: Edit .env and set at minimum:
    echo    - JWT_SECRET ^(generate with: python -c "import secrets; print(secrets.token_urlsafe(48))"^)
    echo    - PUBLIC_API_URL
    echo    - DASHBOARD_URL
    echo.
    pause
)

echo.
echo Choose deployment mode:
echo 1^) Development ^(SQLite, single container^)
echo 2^) Production ^(PostgreSQL, Nginx, full stack^)
set /p choice="Enter choice [1-2]: "

if "%choice%"=="1" (
    echo Deploying in development mode...
    docker-compose down
    docker-compose build
    docker-compose up -d
    
    echo.
    echo ✓ Development deployment complete!
    echo    Dashboard: http://localhost:8202
    echo    API Docs:  http://localhost:8202/docs
    
    echo.
    echo To view logs, run: docker-compose logs -f
    echo To stop, run: docker-compose down
) else if "%choice%"=="2" (
    echo Deploying in production mode...
    
    REM Check if POSTGRES_PASSWORD is set
    findstr /C:"POSTGRES_PASSWORD=" .env >nul
    if errorlevel 1 (
        echo POSTGRES_PASSWORD=changeme>> .env
        echo WARNING: Added default POSTGRES_PASSWORD. Please change it in .env
    )
    
    docker-compose -f docker-compose.prod.yml down
    docker-compose -f docker-compose.prod.yml build
    docker-compose -f docker-compose.prod.yml up -d
    
    echo.
    echo ✓ Production deployment complete!
    echo    Dashboard: http://localhost ^(via Nginx^)
    echo    Direct API: http://localhost:8202 ^(not exposed^)
    
    echo.
    echo To view logs, run: docker-compose -f docker-compose.prod.yml logs -f
    echo To stop, run: docker-compose -f docker-compose.prod.yml down
) else (
    echo Invalid choice. Exiting.
    pause
    exit /b 1
)

echo.
echo Waiting for services to start...
timeout /t 5 /nobreak >nul

echo.
echo Service status:
docker-compose ps

echo.
pause
