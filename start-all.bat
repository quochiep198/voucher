@echo off
title SmartBuy - Launcher
cd /d "%~dp0"

echo ==============================================================
echo     KHOI DONG HE THONG SMARTBUY (FRONTEND & BACKEND)
echo ==============================================================
echo.

echo [INFO] Dang khoi dong Backend FastAPI trong cua so moi...
start "SmartBuy Backend" cmd /c "start-backend.bat"

echo [INFO] Dang khoi dong Frontend Vite trong cua so moi...
start "SmartBuy Frontend" cmd /c "start-frontend.bat"

echo.
echo ==============================================================
echo [SUCCESS] Da gui lenh khoi dong cho ca hai server!
echo - API Backend dang chay tai: http://localhost:8000
echo - Web Frontend dang chay tai:  http://localhost:5173 (hoac cong tuong ung)
echo ==============================================================
echo.
echo Cua so nay se tu dong dong sau 5 giay...
timeout /t 5
