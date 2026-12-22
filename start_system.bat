@echo off
title PLTS Monitoring System
cd /d "%~dp0"

echo ==========================================
echo       PLTS MONITORING SYSTEM
echo       ACADEMIC PROTOTYPE
echo ==========================================

echo Starting FastAPI Server...
start "FastAPI Server" cmd /k "venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000"

timeout /t 5 /nobreak >nul

echo Starting Tower Simulator...
start "Tower Simulator" cmd /k "venv\Scripts\python.exe simulator\simulator.py"

timeout /t 3 /nobreak >nul

echo Starting Streamlit Dashboard...
start "Streamlit Dashboard" cmd /k "venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501"

echo ==========================================
echo Launch commands issued. Check each terminal for errors.
echo ==========================================
pause