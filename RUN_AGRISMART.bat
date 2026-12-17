@echo off
title AgriSmart AI Launcher
cd /d "%~dp0"
echo Starting AgriSmart AI Backend and Frontend...
start "AgriSmart Backend" cmd /k "cd /d "%~dp0backend" && .\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8005"
start "AgriSmart Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev"
timeout /t 4 /nobreak >nul
start "" "http://127.0.0.1:5173"
echo AgriSmart AI is opening in your browser at http://127.0.0.1:5173
pause
