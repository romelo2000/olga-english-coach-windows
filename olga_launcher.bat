@echo off
chcp 65001 >nul 2>&1
title Olga English Coach

REM ─── Olga English Coach Launcher for Windows ───
REM Finds Python, installs deps if needed, runs the app.

set "APP_DIR=%~dp0"
set "LOG_DIR=%USERPROFILE%\.OlgaEnglishCoach"
if not exist "%LOG_DIR%" mkdir "%LOG_DIR%"
set "LOG_FILE=%LOG_DIR%\launcher.log"

echo [%date% %time%] Launching Olga English Coach... > "%LOG_FILE%"

REM Find Python
set "PYTHON="
for %%p in (python3 python py) do (
    where %%p >nul 2>&1 && (
        %%p -c "import tkinter" >nul 2>&1 && (
            set "PYTHON=%%p"
            echo [%date% %time%] Selected: %%p >> "%LOG_FILE%"
            goto :found_python
        )
    )
)

REM Check common install locations
if exist "C:\Python312\python.exe" (
    set "PYTHON=C:\Python312\python.exe"
    goto :found_python
)
if exist "C:\Python311\python.exe" (
    set "PYTHON=C:\Python311\python.exe"
    goto :found_python
)
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    set "PYTHON=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    goto :found_python
)
if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" (
    set "PYTHON=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    goto :found_python
)

echo [%date% %time%] ERROR: Python 3 with tkinter not found >> "%LOG_FILE%"
msg * "Python 3 с Tk не найден. Установите Python 3.12 с python.org (отметьте 'Add to PATH')."
exit /b 1

:found_python
REM Install dependencies if missing
%PYTHON% -c "import customtkinter" >nul 2>&1 || (
    echo [%date% %time%] Installing customtkinter... >> "%LOG_FILE%"
    %PYTHON% -m pip install customtkinter >> "%LOG_FILE%" 2>&1
)

%PYTHON% -c "from PIL import Image" >nul 2>&1 || (
    echo [%date% %time%] Installing Pillow... >> "%LOG_FILE%"
    %PYTHON% -m pip install Pillow >> "%LOG_FILE%" 2>&1
)

REM Run the app
echo [%date% %time%] Starting app... >> "%LOG_FILE%"
%PYTHON% "%APP_DIR%app.py" 2>> "%LOG_FILE%"
