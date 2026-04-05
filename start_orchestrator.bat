@echo off
REM AI Employee Orchestrator Launcher
REM This script starts the orchestrator with proper error handling

cd /d "%~dp0"

REM Check if .env exists
if not exist ".env" (
    echo ERROR: .env file not found!
    echo Please copy .env.example to .env and configure it.
    pause
    exit /b 1
)

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found in PATH!
    echo Please install Python 3.13+ and add to PATH.
    pause
    exit /b 1
)

REM Check if vault exists
if not exist "AI_Employee_Vault" (
    echo ERROR: AI_Employee_Vault directory not found!
    echo Please ensure vault is in the correct location.
    pause
    exit /b 1
)

REM Start orchestrator
echo Starting AI Employee Orchestrator...
echo Press Ctrl+C to stop
echo.

python orchestrator_gold.py

REM If orchestrator exits with error
if errorlevel 1 (
    echo.
    echo ERROR: Orchestrator exited with error code %errorlevel%
    echo Check logs in AI_Employee_Vault\Logs\
    pause
    exit /b %errorlevel%
)
