@echo off
TITLE Job Bot - First Run Setup
color 0a
cd /d "%~dp0"

echo ==================================================
echo      INSTALLING REQUIRED LIBRARIES...
echo ==================================================
python -m pip install -r requirements.txt
IF %ERRORLEVEL% NEQ 0 (
    echo Dependency installation failed. Check your Python installation and internet connection.
    pause
    exit /b 1
)

echo.
echo ==================================================
echo      STARTING CONFIGURATION FORM...
echo ==================================================
echo Please fill in your details in the browser window that opens.
echo.

python app.py
IF %ERRORLEVEL% NEQ 0 (
    echo The setup app stopped with an error.
    pause
    exit /b 1
)

pause
