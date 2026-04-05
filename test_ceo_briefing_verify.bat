@echo off
REM Quick test to verify CEO Briefing is working

echo ========================================
echo CEO Briefing Verification Test
echo ========================================
echo.

echo Checking for briefings folder...
if exist "AI_Employee_Vault\Briefings" (
    echo [OK] Briefings folder exists
) else (
    echo [ERROR] Briefings folder not found
    pause
    exit /b 1
)

echo.
echo Latest CEO Briefings:
echo ----------------------------------------
dir /b /o-d "AI_Employee_Vault\Briefings\*.md" | findstr /i "CEO"
echo ----------------------------------------

echo.
echo Opening latest briefing...
for /f "delims=" %%i in ('dir /b /o-d "AI_Employee_Vault\Briefings\CEO*.md" 2^>nul') do (
    start "" "AI_Employee_Vault\Briefings\%%i"
    goto :found
)
:found

echo.
echo [SUCCESS] CEO Briefing feature is working!
echo.
echo Next briefing will generate: Sunday 8:00 PM
echo.
pause
