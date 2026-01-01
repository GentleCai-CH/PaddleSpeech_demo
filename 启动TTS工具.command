#!/bin/bash
cd "$(dirname "$0")"

echo "🎤 启动 TTS 工具..."
echo ""

# 尝试使用 .venv_paddle 环境（如果存在且可用）
if [ -d ".venv_paddle" ]; then
    echo "检测到 .venv_paddle 环境"
    
    # 查找环境中的 Python
    PYTHON_PATH=$(find .venv_paddle -name "python3*" -type f -executable 2>/dev/null | head -1)
    
    if [ -n "$PYTHON_PATH" ]; then
        echo "使用虚拟环境: $PYTHON_PATH"
        PYTHON="$PYTHON_PATH"
    else
        echo "⚠️  虚拟环境损坏，使用系统 Python"
        PYTHON="python3"
    fi
else
    echo "使用系统 Python"
    PYTHON="python3"
fi

# 检查依赖
echo "检查依赖..."
$PYTHON -c "import flask; import paddlespeech" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "❌ 缺少依赖"
    echo ""
    echo "请先安装依赖："
    echo "  pip install flask flask-cors paddlespeech"
    echo ""
    read -p "按任意键退出..."
    exit 1
fi

echo "✅ 依赖检查通过"
echo ""
echo "正在启动服务器..."
echo "浏览器将自动打开"
echo ""
echo "关闭此窗口将停止服务"
echo ""

$PYTHON web_desktop_app.py
