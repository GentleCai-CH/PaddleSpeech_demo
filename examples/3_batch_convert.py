"""
示例 3：批量转换文本

这个示例展示了如何批量处理多个文本文件，将它们转换为语音。
"""

import os
from paddlespeech.cli.tts.infer import TTSExecutor
from pathlib import Path


class BatchTTSConverter:
    """批量文本转语音转换器"""
    
    def __init__(self):
        """初始化批量转换器"""
        print("正在初始化批量 TTS 转换器...")
        self.tts_executor = TTSExecutor()
        print("✅ 初始化完成！\n")
    
    def convert_text_list(self, texts, output_dir="../output/batch"):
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
            output_path = os.path.join(output_dir, f"batch_{i:03d}.wav")
            
            print(f"[{i}/{len(texts)}] 正在转换: {text[:30]}...")
            
            try:
                self.tts_executor(
                    text=text,
                    output=output_path,
                    am="fastspeech2_csmsc",
                    voc="pwgan_csmsc",
                    lang="zh"
                )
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
    
    def convert_from_file(self, file_path, output_dir="../output/batch"):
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
    print("PaddleSpeech TTS - 批量转换示例")
    print("=" * 60 + "\n")
    
    # 创建批量转换器
    converter = BatchTTSConverter()
    
    # 示例 1：批量转换文本列表
    texts = [
        "欢迎使用 PaddleSpeech 批量转换功能。",
        "这是第二条测试文本。",
        "人工智能让生活更美好。",
        "语音合成技术日新月异。",
        "感谢您的使用！"
    ]
    
    converter.convert_text_list(texts, output_dir="../output/batch_list")
    
    # 示例 2：从文件批量转换
    # 首先创建示例文本文件
    sample_file = "../texts/sample.txt"
    os.makedirs("../texts", exist_ok=True)
    
    with open(sample_file, 'w', encoding='utf-8') as f:
        f.write("今天天气很好。\n")
        f.write("明天会下雨吗？\n")
        f.write("周末我们去爬山吧。\n")
        f.write("这个想法听起来不错。\n")
        f.write("那就这么决定了！\n")
    
    print("\n" + "=" * 60)
    print("从文件批量转换")
    print("=" * 60 + "\n")
    
    converter.convert_from_file(sample_file, output_dir="../output/batch_file")


if __name__ == "__main__":
    main()
