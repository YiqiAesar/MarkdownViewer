#!/bin/bash
# MarkdownViewer - macOS 一键运行脚本
set -e

cd "$(dirname "$0")"

echo "========================================"
echo "  MarkdownViewer v4"
echo "========================================"

# 检查 Python3
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到 python3，请先安装 Python 3.9+"
    echo "   下载地址：https://www.python.org/downloads/"
    exit 1
fi

echo "✅ Python: $(python3 --version)"

# 创建虚拟环境（首次）
if [ ! -d ".venv" ]; then
    echo "📦 首次运行，创建虚拟环境..."
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
else
    source .venv/bin/activate
fi

echo "🚀 启动中..."
echo ""

python3 app.py "$@"
