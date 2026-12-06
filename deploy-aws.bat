@echo off
REM SignalScout AWS Deployment Script
REM Run this on your AWS EC2 instance (Windows/WSL)

setlocal enabledelayedexpansion

echo.
echo ================================
echo SignalScout AWS Deployment
echo ================================
echo.

REM Check if docker-compose exists
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker is not installed
    echo Please install Docker Desktop from https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
)

echo OK: Docker is installed

REM Build Docker images
echo.
echo Building Docker images...
docker-compose -f docker-compose.prod.yml build --no-cache

if errorlevel 1 (
    echo ERROR: Docker build failed
    pause
    exit /b 1
)

echo OK: Docker images built

REM Start services
echo.
echo Starting services...
docker-compose -f docker-compose.prod.yml down 2>nul
docker-compose -f docker-compose.prod.yml up -d

if errorlevel 1 (
    echo ERROR: Failed to start services
    pause
    exit /b 1
)

echo OK: Services started

REM Wait for database
timeout /t 10 /nobreak

REM Show status
echo.
echo ================================
echo Deployment Status
echo ================================
docker-compose -f docker-compose.prod.yml ps

echo.
echo ================================
echo Access Points
echo ================================
echo Frontend:  http://localhost:5202
echo Backend:   http://localhost:8202
echo API Docs:  http://localhost:8202/docs
echo.
echo Demo Login:
echo   Email: user@signalscout.demo
echo   Password: Scout@2026
echo.
echo View logs: docker-compose -f docker-compose.prod.yml logs -f
echo ================================
echo.
pause
