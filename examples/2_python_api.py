"""
示例 2：Python API 使用

这个示例展示了如何在 Python 代码中使用 PaddleSpeech 的 API。
"""

import os
from paddlespeech.cli.tts.infer import TTSExecutor


class TTSConverter:
    """文本转语音转换器"""
    
    def __init__(self, am="fastspeech2_csmsc", voc="pwgan_csmsc", lang="zh", device="cpu"):
        """
        初始化 TTS 转换器
        
        参数:
            am: 声学模型
            voc: 声码器
            lang: 语言
            device: 设备（cpu 或 gpu）
        """
        print(f"正在初始化 TTS 转换器...")
        print(f"  声学模型: {am}")
        print(f"  声码器: {voc}")
        print(f"  语言: {lang}")
        print(f"  设备: {device}")
        
        self.tts_executor = TTSExecutor()
        self.am = am
        self.voc = voc
        self.lang = lang
        self.device = device
        
        print("✅ 初始化完成！\n")
    
    def convert(self, text, output_path):
        """
        将文本转换为语音
        
        参数:
            text: 要转换的文本
            output_path: 输出文件路径
        """
        print(f"正在转换: {text}")
        
        try:
            self.tts_executor(
                text=text,
                output=output_path,
                am=self.am,
                voc=self.voc,
                lang=self.lang,
                device=self.device
            )
            print(f"✅ 转换成功: {output_path}\n")
            return True
        except Exception as e:
            print(f"❌ 转换失败: {e}\n")
            return False


def main():
    """主函数"""
    print("=" * 60)
    print("PaddleSpeech TTS - Python API 示例")
    print("=" * 60 + "\n")
    
    # 确保输出目录存在
    os.makedirs("../output", exist_ok=True)
    
    # 创建 TTS 转换器
    converter = TTSConverter(
        am="fastspeech2_csmsc",
        voc="pwgan_csmsc",
        lang="zh",
        device="cpu"
    )
    
    # 示例 1：简单问候
    converter.convert(
        text="你好，我是智能语音助手。",
        output_path="../output/example2_greeting.wav"
    )
    
    # 示例 2：天气播报
    converter.convert(
        text="今天天气晴朗，气温二十五摄氏度，适合外出活动。",
        output_path="../output/example2_weather.wav"
    )
    
    # 示例 3：新闻播报
    converter.convert(
        text="据最新消息，人工智能技术在各个领域都取得了突破性进展。",
        output_path="../output/example2_news.wav"
    )
    
    # 示例 4：诗歌朗诵
    converter.convert(
        text="床前明月光，疑是地上霜。举头望明月，低头思故乡。",
        output_path="../output/example2_poem.wav"
    )
    
    print("=" * 60)
    print("所有示例已完成！请查看 output 目录中的音频文件。")
    print("=" * 60)


if __name__ == "__main__":
    main()
