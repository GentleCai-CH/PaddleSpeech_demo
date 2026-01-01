"""
示例 5：高级功能

这个示例展示了 PaddleSpeech TTS 的一些高级功能。
"""

import os
import json
from paddlespeech.cli.tts.infer import TTSExecutor


class AdvancedTTS:
    """高级 TTS 功能"""
    
    def __init__(self):
        """初始化"""
        print("正在初始化高级 TTS...")
        self.tts_executor = TTSExecutor()
        self.load_config()
        print("✅ 初始化完成！\n")
    
    def load_config(self):
        """加载配置文件"""
        config_path = "../config/tts_config.json"
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
            print(f"✅ 配置文件加载成功: {config_path}")
        except Exception as e:
            print(f"⚠️  配置文件加载失败: {e}")
            self.config = {}
    
    def convert_with_model(self, text, model_name, output_path):
        """
        使用指定模型转换
        
        参数:
            text: 文本
            model_name: 模型名称（在配置文件中定义）
            output_path: 输出路径
        """
        if model_name not in self.config.get('models', {}):
            print(f"❌ 未找到模型配置: {model_name}")
            return False
        
        model_config = self.config['models'][model_name]
        
        print(f"正在使用模型 '{model_name}' 转换...")
        print(f"  配置: {model_config}")
        
        try:
            self.tts_executor(
                text=text,
                output=output_path,
                am=model_config['am'],
                voc=model_config['voc'],
                lang=model_config['lang']
            )
            print(f"✅ 转换成功: {output_path}\n")
            return True
        except Exception as e:
            print(f"❌ 转换失败: {e}\n")
            return False
    
    def compare_models(self, text, output_dir="../output/comparison"):
        """
        对比不同模型的效果
        
        参数:
            text: 测试文本
            output_dir: 输出目录
        """
        os.makedirs(output_dir, exist_ok=True)
        
        print("=" * 60)
        print("模型对比测试")
        print("=" * 60 + "\n")
        print(f"测试文本: {text}\n")
        
        models = self.config.get('models', {})
        
        for model_name in models:
            output_path = os.path.join(output_dir, f"{model_name}.wav")
            self.convert_with_model(text, model_name, output_path)
        
        print("=" * 60)
        print("模型对比完成！请听取不同模型的效果差异。")
        print(f"输出目录: {output_dir}")
        print("=" * 60)
    
    def convert_long_text(self, text, output_path, chunk_size=100):
        """
        转换长文本（分段处理）
        
        参数:
            text: 长文本
            output_path: 输出路径
            chunk_size: 每段字符数
        """
        print(f"正在处理长文本（共 {len(text)} 字符）...")
        
        # 简单分段（按句号分割）
        sentences = text.replace('。', '。\n').replace('！', '！\n').replace('？', '？\n').split('\n')
        sentences = [s.strip() for s in sentences if s.strip()]
        
        print(f"分为 {len(sentences)} 个句子\n")
        
        # 逐句转换
        temp_files = []
        for i, sentence in enumerate(sentences, 1):
            temp_file = f"temp_{i}.wav"
            print(f"[{i}/{len(sentences)}] {sentence}")
            
            try:
                self.tts_executor(
                    text=sentence,
                    output=temp_file,
                    am="fastspeech2_csmsc",
                    voc="pwgan_csmsc",
                    lang="zh"
                )
                temp_files.append(temp_file)
            except Exception as e:
                print(f"  ❌ 失败: {e}")
        
        print(f"\n✅ 长文本处理完成！")
        print(f"生成了 {len(temp_files)} 个音频片段")
        print("注意：音频合并功能需要额外的库（如 pydub），这里仅演示分段生成。")


def main():
    """主函数"""
    print("=" * 60)
    print("PaddleSpeech TTS - 高级功能示例")
    print("=" * 60 + "\n")
    
    tts = AdvancedTTS()
    
    # 示例 1：使用不同模型
    print("\n示例 1：使用不同模型配置\n")
    
    test_text = "这是一个测试文本。"
    
    tts.convert_with_model(
        text=test_text,
        model_name="chinese",
        output_path="../output/advanced_chinese.wav"
    )
    
    tts.convert_with_model(
        text=test_text,
        model_name="chinese_fast",
        output_path="../output/advanced_fast.wav"
    )
    
    # 示例 2：模型对比
    print("\n示例 2：模型效果对比\n")
    
    tts.compare_models(
        text="人工智能技术正在改变世界。",
        output_dir="../output/comparison"
    )
    
    # 示例 3：长文本处理
    print("\n示例 3：长文本处理\n")
    
    long_text = """
    人工智能是计算机科学的一个分支。它企图了解智能的实质。
    并生产出一种新的能以人类智能相似的方式做出反应的智能机器。
    该领域的研究包括机器人、语言识别、图像识别、自然语言处理和专家系统等。
    """
    
    tts.convert_long_text(
        text=long_text.strip(),
        output_path="../output/advanced_long.wav"
    )
    
    print("\n" + "=" * 60)
    print("所有高级功能示例已完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()
