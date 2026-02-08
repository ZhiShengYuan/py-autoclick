@echo off
echo ============================================================
echo   Building Auto Video Play Monitor Executable
echo ============================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python first.
    pause
    exit /b 1
)

REM Install required packages
echo Installing dependencies...
pip install pyinstaller opencv-python pyautogui pyyaml mss --quiet

echo.
echo Building executable...
pyinstaller --clean auto_video_monitor.spec

echo.
if exist "dist\AutoVideoMonitor.exe" (
    echo ============================================================
    echo   BUILD SUCCESSFUL!
    echo ============================================================
    echo.
    echo Executable created at: dist\AutoVideoMonitor.exe
    echo.
    echo To use:
    echo   1. Copy AutoVideoMonitor.exe to any folder
    echo   2. Place your play_button.png in the same folder
    echo   3. Optionally add config.yaml for custom settings
    echo   4. Run AutoVideoMonitor.exe
    echo.
) else (
    echo BUILD FAILED! Check the error messages above.
)

pause
