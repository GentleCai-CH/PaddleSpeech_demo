"""
示例 1：基础命令行使用

这个示例展示了如何使用 PaddleSpeech 的命令行工具进行文本转语音。
"""

import os
import subprocess


def run_tts_command(text, output_file, lang="zh"):
    """
    使用命令行方式执行 TTS
    
    参数:
        text: 要转换的文本
        output_file: 输出文件路径
        lang: 语言（zh 或 en）
    """
    print(f"\n正在转换文本: {text}")
    print(f"输出文件: {output_file}")
    
    # 构建命令
    cmd = [
        "paddlespeech", "tts",
        "--input", text,
        "--output", output_file,
        "--lang", lang
    ]
    
    # 执行命令
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        print(f"✅ 转换成功！音频已保存到: {output_file}")
    else:
        print(f"❌ 转换失败: {result.stderr}")
    
    return result.returncode == 0


def main():
    """主函数"""
    print("=" * 60)
    print("PaddleSpeech TTS - 基础命令行示例")
    print("=" * 60)
    
    # 确保输出目录存在
    os.makedirs("../output", exist_ok=True)
    
    # 示例 1：简单中文文本
    run_tts_command(
        text="你好，欢迎使用 PaddleSpeech 文本转语音系统！",
        output_file="../output/example1_hello.wav",
        lang="zh"
    )
    
    # 示例 2：较长的中文文本
    run_tts_command(
        text="人工智能技术正在改变我们的生活。语音合成是其中重要的一部分。",
        output_file="../output/example1_long.wav",
        lang="zh"
    )
    
    # 示例 3：英文文本
    run_tts_command(
        text="Hello, welcome to PaddleSpeech text to speech system!",
        output_file="../output/example1_english.wav",
        lang="en"
    )
    
    print("\n" + "=" * 60)
    print("所有示例已完成！请查看 output 目录中的音频文件。")
    print("=" * 60)


if __name__ == "__main__":
    main()
