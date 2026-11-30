@echo off
title Job Hunter Agent - Saikrishna
echo =========================================================
echo       Job Hunter Agent - Saikrishna (Web Chat UI)
echo =========================================================
echo.
echo Launching your local ChatGPT/Gemini-style chat window...
echo URL: http://localhost:8000
echo.

set "PYTHONUTF8=1"
cd /d "%~dp0"

where python >nul 2>nul
if %ERRORLEVEL% equ 0 (
    set "PYTHON=python"
) else (
    set "PYTHON=C:\Users\admin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
)

"%PYTHON%" app.py

pause
