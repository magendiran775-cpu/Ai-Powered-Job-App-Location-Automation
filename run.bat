@echo off
TITLE Vanmam Job Assistant
color 0c
cd /d "%~dp0"

echo.
echo ==================================================
echo      STARTING JOB SEARCH ASSISTANT...
echo ==================================================
echo.
:: Try to run the manager script
python telegram_manager.py

:: Check if the previous command failed (Error Level not equal to 0)
IF %ERRORLEVEL% NEQ 0 (
    echo.
    echo !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
    echo      CRITICAL ERROR ENCOUNTERED
    echo !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
    echo.
    echo Opening error report...
    
    :: Open the alert HTML file in the default browser
    start alert.html
    
    pause
    exit /b
)

echo.
echo ==================================================
echo      PROCESS COMPLETE
echo ==================================================
pause