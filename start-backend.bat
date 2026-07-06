@echo off
title Backend FastAPI Server
cd /d "%~dp0backend"

:: 1. Check if virtual environment exists, if not create it
if not exist venv (
    echo [INFO] Dang tao virtual environment...
    python -m venv venv
)

:: 2. Activate virtual environment
call venv\Scripts\activate

:: 3. Install requirements
echo [INFO] Dang cai dat thu vien Python...
python -m pip install --upgrade pip
pip install -r requirements.txt

:: 4. Check database connection string
findstr /C:"username:password" .env >nul
if %errorlevel%==0 (
    echo.
    echo ==============================================================
    echo [WARNING] BAN CHUA CAU HINH DATABASE URL TRONG backend/.env!
    echo Vui long mo file [backend/.env] va dien Neon Connection String cua ban.
    echo Vi du: DATABASE_URL="postgresql://username:password@ep-xxxx.neon.tech/neondb?sslmode=require"
    echo ==============================================================
    echo.
    pause
    exit /b
)

:: 5. Generate and sync Prisma database
echo [INFO] Dang khoi tao Prisma Client (generate)...
set "PATH=%CD%\venv\Scripts;%PATH%"
python -m prisma generate
if %errorlevel% neq 0 (
    echo [ERROR] Loi khi tao Prisma Client!
    pause
    exit /b
)

echo [INFO] Dang dong bo database schema qua Prisma (db push)...
python -m prisma db push
if %errorlevel% neq 0 (
    echo [ERROR] Loi khi dong bo database. Vui long kiem tra lai DATABASE_URL trong backend/.env!
    pause
    exit /b
)

:: 6. Seed database
echo [INFO] Dang nap du lieu san pham tu AppContext vao database...
python seed.py
if %errorlevel% neq 0 (
    echo [WARNING] Co loi khi chay seed.py, nhung server van se khoi dong.
)

:: 7. Run backend server
echo [INFO] Dang khoi dong FastAPI backend server (http://0.0.0.0:8000)...
uvicorn main:app --host 0.0.0.0 --reload --port 8000
pause
