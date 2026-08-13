@echo off
REM Starts the IPL dashboard: Flask API + React frontend in two windows.
start "IPL API"      cmd /k "cd /d %~dp0backend && python app.py"
start "IPL Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"
echo Two windows opened. When the frontend says "Local: http://localhost:5173/",
echo open that link in your browser.
pause
