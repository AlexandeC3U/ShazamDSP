@echo off
REM Shazam Clone - Quick Start Script for Windows
REM This script starts the complete Shazam clone system using Docker Compose

echo 🎵 Starting Shazam Clone Music Recognition System...
echo ==================================================

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Error: Docker is not running. Please start Docker Desktop first.
    pause
    exit /b 1
)

REM Check if Docker Compose is available
docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Error: Docker Compose is not installed.
    pause
    exit /b 1
)

echo 📦 Pulling latest images...
docker-compose pull

echo 🚀 Starting services...
docker-compose up -d

echo ⏳ Waiting for services to be ready...
timeout /t 10 /nobreak >nul

echo 🔍 Checking service health...
docker-compose ps

echo 🗄️ Initializing database...
docker-compose exec -T api python cli.py init-db

echo.
echo 🎉 Shazam Clone is now running!
echo ================================
echo.
echo 📱 Frontend:     http://localhost:3000
echo 🔌 API:          http://localhost:8000
echo 📚 API Docs:     http://localhost:8000/docs
echo 🏥 Health:       http://localhost:8000/health
echo.
echo 🎵 To add songs:
echo    - Use the web interface at http://localhost:3000
echo    - Or use CLI: docker-compose exec api python cli.py --help
echo.
echo 🔧 Useful commands:
echo    - View logs:     docker-compose logs -f
echo    - Stop system:   docker-compose down
echo    - View status:   docker-compose ps
echo.
echo Happy music recognition! 🎶
echo.
pause
