@echo off
title NavAI - Starter
echo ========================================
echo     Starting NavAI Project...
echo ========================================
echo.

cd /d "%~dp0"

echo [1/3] Starting Backend...
start "NavAI - Backend" cmd /k "cd /d "%~dp0backend" && "%~dp0.venv\Scripts\activate.bat" && uvicorn main:app --reload --host 0.0.0.0 --port 8000"

echo [2/3] Starting Frontend...
start "NavAI - Frontend" cmd /k "cd /d "%~dp0frontend" && if exist .next (rmdir /s /q .next) && npm run dev"

echo [3/3] Starting CLI Assistant (Jarvis)...
start "NavAI - Jarvis" cmd /k "cd /d "%~dp0cli_assistant" && "%~dp0.venv\Scripts\activate.bat" && python main.py"

echo.
echo ========================================
echo All three modules have been launched!
echo.
echo Backend:       http://localhost:8000
echo Frontend:      http://localhost:3000
echo CLI Assistant: [Active in separate window]
echo ========================================
pause