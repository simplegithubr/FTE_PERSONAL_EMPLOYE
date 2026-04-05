@echo off
REM ========================================
REM Local Agent Startup Script (Windows)
REM ========================================
REM Run this on your laptop to start the local agent

echo ========================================
echo AI Employee - Local Agent Startup
echo ========================================
echo.

cd /d "%~dp0"

REM Check if .env.local exists
if not exist .env.local (
    echo ERROR: .env.local not found!
    echo Please create .env.local with your credentials.
    pause
    exit /b 1
)

REM Copy local environment
copy /Y .env.local .env

echo Starting Local Agent...
echo.
echo Services:
echo - Local Agent: Processes approvals
echo - Health Monitor: Monitors services
echo.
echo Press Ctrl+C to stop
echo.

REM Start local agent
start "Local Agent" python local_agent.py

REM Wait a bit
timeout /t 3 /nobreak

REM Start health monitor
start "Health Monitor" python health_monitor.py --mode local --interval 30

echo.
echo ========================================
echo Local Agent Started!
echo ========================================
echo.
echo Check windows for logs:
echo - Local Agent window
echo - Health Monitor window
echo.
echo To sync vault:
echo 1. Run: sync_oracle.bat
echo 2. Review /Pending_Approval
echo 3. Move to /Approved
echo 4. Run: push_approvals_oracle.bat
echo.
pause
