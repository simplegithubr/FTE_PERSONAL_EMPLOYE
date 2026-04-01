@echo off
:loop
echo Starting Watchdog Health Monitor...
python "E:\Personal AI Employee Hackathon 0\watchdog.py" "E:/Personal AI Employee Hackathon 0/AI_Employee_Vault"
echo Watchdog stopped. Restarting in 5 seconds...
timeout /t 5 /nobreak
goto loop
