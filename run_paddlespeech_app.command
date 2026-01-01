#!/bin/bash
# PaddleSpeech TTS 桌面应用启动脚本
# 双击此文件即可启动应用

cd "$(dirname "$0")"

PYTHON=".venv_paddle/bin/python"

if [ ! -f "$PYTHON" ]; then
    echo "❌ 错误：PaddleSpeech 虚拟环境不存在"
    echo "请先运行安装脚本"
    exit 1
fi

echo "🎤 启动 PaddleSpeech TTS 桌面应用..."
echo ""

$PYTHON web_desktop_app.py
