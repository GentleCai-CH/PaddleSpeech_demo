"""
示例 6：使用 gTTS 进行简单批量转换

这是一个备选方案，使用 Google Text-to-Speech (gTTS) 库
优点：安装简单，无需复杂依赖
缺点：需要网络连接，音质可能不如 PaddleSpeech

安装：pip install gtts
"""

import os
from gtts import gTTS


class SimpleBatchTTS:
    """简单的批量 TTS 转换器（使用 gTTS）"""
    
    def __init__(self, lang='zh-cn'):
        """
        初始化转换器
        
        参数:
            lang: 语言代码 ('zh-cn' 中文, 'en' 英文)
        """
        self.lang = lang
        print(f"✅ 初始化 gTTS 转换器（语言: {lang}）\n")
    
    def convert_text_list(self, texts, output_dir="output/gtts_batch"):
        """
        批量转换文本列表
        
        参数:
            texts: 文本列表
            output_dir: 输出目录
        """
        os.makedirs(output_dir, exist_ok=True)
        
        success_count = 0
        fail_count = 0
        
        print(f"开始批量转换 {len(texts)} 个文本...\n")
        
        for i, text in enumerate(texts, 1):
            output_path = os.path.join(output_dir, f"gtts_{i:03d}.mp3")
            
            print(f"[{i}/{len(texts)}] 正在转换: {text[:30]}...")
            
            try:
                tts = gTTS(text=text, lang=self.lang, slow=False)
                tts.save(output_path)
                print(f"  ✅ 成功: {output_path}\n")
                success_count += 1
            except Exception as e:
                print(f"  ❌ 失败: {e}\n")
                fail_count += 1
        
        print("=" * 60)
        print(f"批量转换完成！")
        print(f"  成功: {success_count} 个")
        print(f"  失败: {fail_count} 个")
        print(f"  输出目录: {output_dir}")
        print("=" * 60)
    
    def convert_from_file(self, file_path, output_dir="output/gtts_batch"):
        """
        从文本文件批量转换
        
        参数:
            file_path: 文本文件路径（每行一个文本）
            output_dir: 输出目录
        """
        print(f"正在读取文件: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                texts = [line.strip() for line in f if line.strip()]
            
            print(f"✅ 读取到 {len(texts)} 行文本\n")
            self.convert_text_list(texts, output_dir)
        except Exception as e:
            print(f"❌ 读取文件失败: {e}")


def main():
    """主函数"""
    print("=" * 60)
    print("简单批量 TTS 转换示例（使用 gTTS）")
    print("=" * 60 + "\n")
    
    # 创建转换器
    converter = SimpleBatchTTS(lang='zh-cn')
    
    # 示例 1：批量转换文本列表
    texts = [
        "欢迎使用简单的批量转换功能。",
        "这是第二条测试文本。",
        "人工智能让生活更美好。",
        "语音合成技术日新月异。",
        "感谢您的使用！"
    ]
    
    converter.convert_text_list(texts, output_dir="output/gtts_list")
    
    # 示例 2：从文件批量转换
    sample_file = "texts/sample.txt"
    
    if os.path.exists(sample_file):
        print("\n" + "=" * 60)
        print("从文件批量转换")
        print("=" * 60 + "\n")
        
        converter.convert_from_file(sample_file, output_dir="output/gtts_file")
    else:
        print(f"\n提示：文件 {sample_file} 不存在，跳过文件批量转换")
    
    print("\n" + "=" * 60)
    print("提示：")
    print("1. gTTS 生成的是 MP3 格式")
    print("2. 需要网络连接才能使用")
    print("3. 如需离线使用，请安装 PaddleSpeech")
    print("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except ImportError:
        print("❌ 错误：未安装 gTTS 库")
        print("\n请先安装：")
        print("  pip install gtts")
        print("\n或者使用 PaddleSpeech：")
        print("  python examples/3_batch_convert.py")
