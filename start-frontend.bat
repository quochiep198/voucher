@echo off
title Frontend Dev Server
cd /d "%~dp0"
echo Dang khoi dong frontend (Vite)...
npm run dev -- --host
pause
