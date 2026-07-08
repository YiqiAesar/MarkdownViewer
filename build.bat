@echo off
chcp 65001 >nul 2>&1
cd /d "%~dp0"

echo ========================================
echo   MarkdownViewer - Build EXE
echo ========================================
echo.

set PYTHON=python
set PIP=pip
if exist "..\peixun_env\Scripts\python.exe" (
    set PYTHON=..\peixun_env\Scripts\python.exe
    set PIP=..\peixun_env\Scripts\pip.exe
)

echo [1/3] Installing dependencies...
echo.

set MIRROR=https://pypi.tuna.tsinghua.edu.cn/simple
set TRUST=--trusted-host pypi.tuna.tsinghua.edu.cn

echo   [1/5] pywebview...
%PIP% install pywebview -i %MIRROR% %TRUST%
if %errorlevel% neq 0 ( echo FAILED && pause && exit /b 1 )

echo   [2/5] markdown...
%PIP% install markdown -i %MIRROR% %TRUST%
if %errorlevel% neq 0 ( echo FAILED && pause && exit /b 1 )

echo   [3/5] Pygments...
%PIP% install Pygments -i %MIRROR% %TRUST%
if %errorlevel% neq 0 ( echo FAILED && pause && exit /b 1 )

echo   [4/5] pyinstaller...
%PIP% install pyinstaller -i %MIRROR% %TRUST%
if %errorlevel% neq 0 ( echo FAILED && pause && exit /b 1 )

echo   [5/5] Cleaning up...
echo   All dependencies installed.
echo.

echo [2/3] Building EXE with PyInstaller...
%PYTHON% -m PyInstaller --onefile --windowed --name MarkdownViewer --add-data "marked.min.js;." --add-data "highlight.min.js;." --add-data "tokyo-night-dark.min.css;." --hidden-import webview --hidden-import markdown --clean --noconfirm app.py

if %errorlevel% neq 0 (
    echo ERROR: Build failed
    pause
    exit /b 1
)

echo.
echo [3/3] Done.

if exist "dist\MarkdownViewer.exe" (
    echo EXE: %cd%\dist\MarkdownViewer.exe
) else (
    echo WARNING: EXE not found in dist
)

echo.
echo ========================================
echo   Build complete
echo ========================================
pause