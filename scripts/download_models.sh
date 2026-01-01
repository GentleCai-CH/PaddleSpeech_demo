#!/bin/bash

# 模型下载脚本
# 此脚本用于预先下载 PaddleSpeech 模型

echo "=============================="
echo "PaddleSpeech 模型下载脚本"
echo "=============================="
echo ""

echo "注意：PaddleSpeech 会在首次使用时自动下载模型。"
echo "此脚本用于提前下载模型，避免首次使用时等待。"
echo ""

# 创建临时测试文件
echo "正在触发模型下载..."
echo ""

# 中文模型
echo "1. 下载中文模型（FastSpeech2 + PWG）..."
paddlespeech tts --input "测试" --output temp_test.wav --lang zh

# 英文模型（可选）
# echo "2. 下载英文模型（FastSpeech2 + PWG）..."
# paddlespeech tts --input "test" --output temp_test_en.wav --lang en

# 清理临时文件
if [ -f "temp_test.wav" ]; then
    rm temp_test.wav
    echo "✅ 临时文件已清理"
fi

if [ -f "temp_test_en.wav" ]; then
    rm temp_test_en.wav
fi

echo ""
echo "=============================="
echo "✅ 模型下载完成！"
echo "=============================="
echo ""
echo "模型存储位置: ~/.paddlespeech/"
echo "您现在可以正常使用 PaddleSpeech 了。"
