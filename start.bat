@echo off
REM ORION Quick Start Script for Windows

setlocal enabledelayedexpansion

echo.
echo ===============================================
echo  ORION AI - Research Pipeline
echo ===============================================
echo.
echo Select a mode:
echo.
echo 1. Interactive Mode (Enter your research topic)
echo 2. Automated Test (Run with predefined topic)
echo 3. Demo Mode (Show pipeline simulation)
echo 4. Health Check (Verify system readiness)
echo 5. View Setup Guide
echo.

set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" (
    echo.
    echo Starting ORION in interactive mode...
    echo.
    python main.py
) else if "%choice%"=="2" (
    echo.
    echo Starting ORION automated test...
    echo.
    python run_test.py
) else if "%choice%"=="3" (
    echo.
    echo Starting ORION demo simulation...
    echo.
    python demo.py
) else if "%choice%"=="4" (
    echo.
    echo Running system health check...
    echo.
    python health_check.py
) else if "%choice%"=="5" (
    echo.
    echo Opening setup guide...
    echo.
    if exist "SETUP_GUIDE.md" (
        notepad SETUP_GUIDE.md
    ) else (
        echo SETUP_GUIDE.md not found
        pause
    )
) else (
    echo Invalid choice. Please enter 1-5.
    pause
    goto start
)

echo.
echo Done.
pause
