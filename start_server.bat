@echo off
setlocal
cd /d "%~dp0"

where py >nul 2>nul
if not errorlevel 1 (
    py -3 "%~dp0run.py" %*
) else (
    where python >nul 2>nul
    if not errorlevel 1 (
        python "%~dp0run.py" %*
    ) else (
        echo Python 3 was not found. Install Python and enable the Windows py launcher or add python to PATH.
        pause
        exit /b 1
    )
)

if errorlevel 1 pause
