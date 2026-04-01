@echo off
echo ============================================================
echo LinkedIn Poster - Running Interactively
echo ============================================================
echo.
echo This will open a browser window to post to LinkedIn.
echo The browser will stay visible so you can see what's happening.
echo.
echo Press Ctrl+C to cancel, or press any key to continue...
pause > nul

cd "E:\Personal AI Employee Hackathon 0"
python linkedin_poster_debug.py post

echo.
echo ============================================================
echo Done! Check the output above for results.
echo ============================================================
pause
