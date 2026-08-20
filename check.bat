@echo off

title AI Project Analyzer - Check

echo.
echo ============================================================
echo              AI PROJECT ANALYZER CHECK
echo ============================================================
echo.

echo Python:
python --version

echo.
echo Node:
node --version

echo.
echo npm:
npm --version

echo.
echo Ollama:
ollama --version

echo.
echo Ollama Server:

curl -s http://127.0.0.1:11434/api/tags >nul 2>&1

if errorlevel 1 (
    echo OFFLINE
) else (
    echo ONLINE
)

echo.
echo Backend:

curl -s http://127.0.0.1:8000/api/health >nul 2>&1

if errorlevel 1 (
    echo OFFLINE
) else (
    echo ONLINE
)

echo.
echo Frontend:

curl -s http://localhost:3000 >nul 2>&1

if errorlevel 1 (
    echo OFFLINE
) else (
    echo ONLINE
)

echo.
echo ============================================================

pause