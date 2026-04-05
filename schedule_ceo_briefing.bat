@echo off
REM Schedule Weekly CEO Briefing
REM Runs every Sunday at 11:59 PM

echo Scheduling Weekly CEO Briefing...

schtasks /create /tn "CEO_Briefing_Weekly" /tr "python \"E:\Personal AI Employee Hackathon 0\ceo_briefing_weekly.py\"" /sc weekly /d SUN /st 23:59 /f

if %errorlevel% equ 0 (
    echo.
    echo ✅ CEO Briefing scheduled successfully!
    echo    Task Name: CEO_Briefing_Weekly
    echo    Schedule: Every Sunday at 11:59 PM
    echo.
    echo To verify:
    echo    schtasks /query /tn "CEO_Briefing_Weekly"
    echo.
    echo To delete:
    echo    schtasks /delete /tn "CEO_Briefing_Weekly" /f
) else (
    echo.
    echo ❌ Failed to schedule task
    echo    Make sure you run this as Administrator
)

pause
