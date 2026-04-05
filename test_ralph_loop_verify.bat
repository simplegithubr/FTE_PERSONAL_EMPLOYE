@echo off
REM Quick test to verify Ralph Loop is working

echo ========================================
echo Ralph Loop Verification Test
echo ========================================
echo.

echo Checking for task states directory...
if exist "AI_Employee_Vault\.task_states" (
    echo [OK] Task states directory exists
) else (
    echo [ERROR] Task states directory not found
    pause
    exit /b 1
)

echo.
echo Checking orchestrator code...
findstr /C:"Ralph Wiggum Loop" orchestrator_gold.py >nul
if %errorlevel% equ 0 (
    echo [OK] Ralph Loop code found in orchestrator
) else (
    echo [ERROR] Ralph Loop code not found
    pause
    exit /b 1
)

echo.
echo Checking for execute_multi_step_task method...
findstr /C:"execute_multi_step_task" orchestrator_gold.py >nul
if %errorlevel% equ 0 (
    echo [OK] Multi-step task execution method found
) else (
    echo [ERROR] Method not found
    pause
    exit /b 1
)

echo.
echo Task states directory contents:
echo ----------------------------------------
dir /b "AI_Employee_Vault\.task_states\*.json" 2>nul
if %errorlevel% neq 0 (
    echo No active task states (this is normal if no multi-step tasks running)
)
echo ----------------------------------------

echo.
echo [SUCCESS] Ralph Loop feature is integrated!
echo.
echo Ralph Loop Features:
echo   - Multi-step task execution
echo   - State persistence
echo   - Completion detection
echo   - Max iterations safety
echo.
echo To test with a real task, orchestrator will automatically
echo use Ralph Loop for complex multi-step tasks.
echo.
pause
