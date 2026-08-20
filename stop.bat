@echo off
setlocal

title AI Project Analyzer - Stop

echo.
echo ============================================================
echo             PARANDO AI PROJECT ANALYZER
echo ============================================================
echo.

echo Encerrando Backend...

taskkill /FI "WINDOWTITLE eq AI Analyzer - Backend*" /T /F >nul 2>&1

echo Encerrando Frontend...

taskkill /FI "WINDOWTITLE eq AI Analyzer - Frontend*" /T /F >nul 2>&1

echo Encerrando Ollama...

taskkill /FI "WINDOWTITLE eq AI Analyzer - Ollama*" /T /F >nul 2>&1

echo.
echo ============================================================
echo                    SISTEMA PARADO
echo ============================================================
echo.

pause