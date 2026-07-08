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

echo [2/4] Downloading WebView2 bootstrapper...
set BOOTSTRAP=MicrosoftEdgeWebview2Setup.exe
if not exist "%BOOTSTRAP%" (
    echo   Downloading from Microsoft...
    powershell -Command "Invoke-WebRequest -Uri 'https://go.microsoft.com/fwlink/p/?LinkId=2124703' -OutFile '%BOOTSTRAP%'"
    if %errorlevel% neq 0 (
        echo   WARNING: Failed to download WebView2 bootstrapper
        echo   The EXE will still work on systems with WebView2 pre-installed
    ) else (
        echo   WebView2 bootstrapper downloaded
    )
) else (
    echo   WebView2 bootstrapper already exists
)
echo.

echo [3/4] Building EXE with PyInstaller...
set ADD_BOOTSTRAP=
if exist "%BOOTSTRAP%" set ADD_BOOTSTRAP=--add-data "%BOOTSTRAP%;."
%PYTHON% -m PyInstaller --onefile --windowed --icon=icon.ico --name MarkdownViewer --add-data "marked.min.js;." --add-data "highlight.min.js;." --add-data "tokyo-night-dark.min.css;." --add-data "katex.min.js;." --add-data "katex.min.css;." --add-data "mermaid.min.js;." %ADD_BOOTSTRAP% --hidden-import webview --hidden-import markdown --clean --noconfirm app.py

if %errorlevel% neq 0 (
    echo ERROR: Build failed
    pause
    exit /b 1
)

echo.
echo [4/4] Done.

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