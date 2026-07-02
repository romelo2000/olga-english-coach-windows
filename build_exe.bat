@echo off
chcp 65001 >nul 2>&1
title Build Olga English Coach — EXE + Installer

REM ─── Complete build script ───
REM Produces: dist\OlgaEnglishCoach.exe (standalone, Python bundled)
REM Optionally: installer_output\OlgaEnglishCoach-Setup-2.1.1.exe (Inno Setup)
REM
REM PREREQUISITES:
REM   - Python 3.12+ installed and in PATH
REM   - Inno Setup 6+ (optional, for installer EXE)
REM   - Run this script on a Windows 10/11 x64 machine

set "APP_DIR=%~dp0"
cd /d "%APP_DIR%"

echo ============================================
echo   Olga English Coach — Full Build
echo ============================================
echo.

REM ── Find Python ──
set "PYTHON="
for %%p in (python3 python py) do (
    where %%p >nul 2>&1 && (
        set "PYTHON=%%p"
        goto :found_python
    )
)
echo [ERROR] Python not found!
echo Install Python 3.12+ from https://python.org (check "Add to PATH")
pause
exit /b 1

:found_python
echo [OK] Python: %PYTHON%
%PYTHON% --version
echo.

REM ── Step 1: Install dependencies ──
echo [1/5] Installing Python dependencies...
%PYTHON% -m pip install --upgrade pip >nul 2>&1
%PYTHON% -m pip install pyinstaller customtkinter Pillow fpdf
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies.
    pause
    exit /b 1
)
echo [OK] Dependencies installed.
echo.

REM ── Step 2: Clean previous build ──
echo [2/5] Cleaning previous build...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "installer_output" rmdir /s /q "installer_output"
echo [OK] Clean.
echo.

REM ── Step 3: Build EXE with PyInstaller ──
echo [3/5] Building EXE with PyInstaller (onefile mode)...
echo This may take 3-5 minutes...
echo.
%PYTHON% -m PyInstaller --noconfirm --clean olga.spec
if errorlevel 1 (
    echo [ERROR] PyInstaller build failed!
    echo Check the error above.
    pause
    exit /b 1
)
echo.
echo [OK] EXE built: dist\OlgaEnglishCoach.exe
echo.

REM ── Step 4: Verify EXE exists ──
echo [4/5] Verifying build...
if not exist "dist\OlgaEnglishCoach.exe" (
    echo [ERROR] EXE not found after build!
    pause
    exit /b 1
)
for %%A in ("dist\OlgaEnglishCoach.exe") do echo [OK] EXE size: %%~zA bytes
echo.

REM ── Step 5: Build installer with Inno Setup (optional) ──
echo [5/5] Building installer with Inno Setup...
set "ISCC="
for %%p in (
    "C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
    "C:\Program Files\Inno Setup 6\ISCC.exe"
) do (
    if exist %%p (
        set "ISCC=%%~p"
        goto :found_iscc
    )
)
echo [SKIP] Inno Setup not found. EXE is ready in dist\ folder.
echo        To create installer: install Inno Setup 6 from https://jrsoftware.org
echo        Then run this script again.
echo.
echo ============================================
echo   Build complete! 
echo   EXE: dist\OlgaEnglishCoach.exe
echo ============================================
pause
exit /b 0

:found_iscc
echo [OK] Inno Setup found: %ISCC%
"%ISCC%" olga_installer.iss
if errorlevel 1 (
    echo [ERROR] Inno Setup compilation failed!
    pause
    exit /b 1
)
echo.
echo ============================================
echo   Build complete!
echo   EXE:       dist\OlgaEnglishCoach.exe
echo   Installer: installer_output\OlgaEnglishCoach-Setup-2.1.1.exe
echo ============================================
echo.
echo The installer EXE is ready for distribution.
echo Users just run it — the app's wizard handles
echo Ollama + model download automatically.
echo.
pause
