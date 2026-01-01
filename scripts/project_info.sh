#!/bin/bash

# 项目信息脚本
# 显示项目的统计信息

echo "=============================="
echo "PaddleSpeech TTS 项目信息"
echo "=============================="
echo ""

# 统计文件数量
echo "📊 文件统计："
echo "  Python 文件: $(find . -name "*.py" | wc -l | tr -d ' ')"
echo "  Markdown 文档: $(find . -name "*.md" | wc -l | tr -d ' ')"
echo "  配置文件: $(find . -name "*.json" -o -name "*.txt" | wc -l | tr -d ' ')"
echo "  Shell 脚本: $(find . -name "*.sh" | wc -l | tr -d ' ')"
echo ""

# 统计代码行数
echo "📝 代码行数："
if command -v wc &> /dev/null; then
    py_lines=$(find . -name "*.py" -exec wc -l {} + 2>/dev/null | tail -1 | awk '{print $1}')
    md_lines=$(find . -name "*.md" -exec wc -l {} + 2>/dev/null | tail -1 | awk '{print $1}')
    echo "  Python 代码: ${py_lines:-0} 行"
    echo "  文档: ${md_lines:-0} 行"
fi
echo ""

# 列出主要文件
echo "📂 项目结构："
echo ""
tree -L 2 -I '__pycache__|*.pyc|.git' . 2>/dev/null || find . -maxdepth 2 -type f -o -type d | sort

echo ""
echo "=============================="
echo "✅ 项目信息显示完成"
echo "=============================="
