@echo off
setlocal
cd /d "%~dp0"

echo [CapCap Studio] Starting local client with Studio UI...
set "PATH=%~dp0bin\ffmpeg;%PATH%"
"%~dp0.venv\Scripts\python.exe" "%~dp0ui\gui_studio.py"

if errorlevel 1 (
    echo.
    echo [CapCap Studio] Local client exited with an error.
    pause
)
