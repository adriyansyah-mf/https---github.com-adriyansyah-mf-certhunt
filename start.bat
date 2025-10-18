@echo off
REM CertHunt Quick Start Script for Windows

echo ================================
echo   CertHunt - Quick Start
echo ================================
echo.

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not installed. Please install Docker Desktop first.
    pause
    exit /b 1
)

REM Check if Docker Compose is installed
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker Compose is not installed. Please install Docker Desktop first.
    pause
    exit /b 1
)

echo [OK] Docker and Docker Compose are installed
echo.

REM Check if .env file exists
if not exist .env (
    echo [INFO] Creating .env file from .env.example...
    copy .env.example .env >nul
    echo [OK] Created .env file
    echo [WARN] Please update SECRET_KEY in .env file before running in production
) else (
    echo [OK] .env file already exists
)

echo.
echo [INFO] Starting CertHunt services...
echo.

REM Start services
docker-compose up -d

echo.
echo [INFO] Waiting for services to be ready...
timeout /t 10 /nobreak >nul

REM Check service status
echo.
echo [INFO] Checking service status...
docker-compose ps

echo.
echo ================================
echo   CertHunt is now running!
echo ================================
echo.
echo Frontend:  http://localhost:3000
echo Backend:   http://localhost:8000
echo API Docs:  http://localhost:8000/docs
echo.
echo Useful commands:
echo   docker-compose logs -f           # View all logs
echo   docker-compose logs -f backend   # View backend logs
echo   docker-compose logs -f worker    # View worker logs
echo   docker-compose down              # Stop all services
echo.
echo For more information, see README.md
echo.
pause
