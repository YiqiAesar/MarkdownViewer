#!/bin/bash
# MarkdownViewer - macOS Build Script
set -e

cd "$(dirname "$0")"

echo "========================================"
echo "  MarkdownViewer - Build macOS App"
echo "========================================"
echo ""

PYTHON="python3"
PIP="pip3"

# Try to find a virtual environment
if [ -d "../peixun_env" ]; then
    PYTHON="../peixun_env/bin/python"
    PIP="../peixun_env/bin/pip"
fi

echo "[1/3] Installing dependencies..."
$PIP install pywebview markdown Pygments pyinstaller 2>&1 | tail -1
echo "  Done."
echo ""

echo "[2/3] Building macOS App Bundle with PyInstaller..."
$PYTHON -m PyInstaller \
    --onefile --windowed \
    --icon=icon.ico \
    --name MarkdownViewer \
    --add-data "marked.min.js:." \
    --add-data "highlight.min.js:." \
    --add-data "tokyo-night-dark.min.css:." \
    --add-data "katex.min.js:." \
    --add-data "katex.min.css:." \
    --add-data "mermaid.min.js:." \
    --hidden-import webview \
    --hidden-import markdown \
    --clean --noconfirm \
    app.py

echo ""
echo "[3/3] Done."

if [ -f "dist/MarkdownViewer" ]; then
    echo "App: $(pwd)/dist/MarkdownViewer"
    echo ""
    echo "To create a .app bundle:"
    echo "  mkdir -p dist/MarkdownViewer.app/Contents/MacOS"
    echo "  cp dist/MarkdownViewer dist/MarkdownViewer.app/Contents/MacOS/"
fi

echo ""
echo "========================================"
echo "  Build complete"
echo "========================================"
