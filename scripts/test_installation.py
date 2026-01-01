"""
测试安装脚本

运行此脚本以验证 PaddleSpeech 是否正确安装。
"""

import sys


def test_import():
    """测试导入"""
    print("=" * 60)
    print("测试 1：检查依赖包")
    print("=" * 60 + "\n")
    
    packages = [
        ('paddlepaddle', 'paddle'),
        ('paddlespeech', 'paddlespeech'),
        ('numpy', 'numpy'),
        ('flask', 'flask'),
    ]
    
    success = True
    
    for package_name, import_name in packages:
        try:
            __import__(import_name)
            print(f"✅ {package_name:20s} - 已安装")
        except ImportError:
            print(f"❌ {package_name:20s} - 未安装")
            success = False
    
    return success


def test_tts():
    """测试 TTS 功能"""
    print("\n" + "=" * 60)
    print("测试 2：测试 TTS 功能")
    print("=" * 60 + "\n")
    
    try:
        from paddlespeech.cli.tts.infer import TTSExecutor
        
        print("正在初始化 TTS 执行器...")
        tts = TTSExecutor()
        print("✅ TTS 执行器初始化成功！")
        
        print("\n正在生成测试音频...")
        output_file = "test_output.wav"
        tts(
            text="这是一个测试。",
            output=output_file,
            am="fastspeech2_csmsc",
            voc="pwgan_csmsc",
            lang="zh"
        )
        
        import os
        if os.path.exists(output_file):
            print(f"✅ 测试音频生成成功: {output_file}")
            file_size = os.path.getsize(output_file)
            print(f"   文件大小: {file_size / 1024:.2f} KB")
            
            # 清理测试文件
            os.remove(output_file)
            print("   测试文件已清理")
            
            return True
        else:
            print("❌ 测试音频生成失败")
            return False
            
    except Exception as e:
        print(f"❌ TTS 测试失败: {e}")
        return False


def test_version():
    """测试版本信息"""
    print("\n" + "=" * 60)
    print("测试 3：版本信息")
    print("=" * 60 + "\n")
    
    try:
        import paddle
        print(f"PaddlePaddle 版本: {paddle.__version__}")
        
        import paddlespeech
        print(f"PaddleSpeech 版本: {paddlespeech.__version__}")
        
        print(f"Python 版本: {sys.version}")
        
        return True
    except Exception as e:
        print(f"❌ 获取版本信息失败: {e}")
        return False


def main():
    """主函数"""
    print("\n" + "🔍 PaddleSpeech 安装测试\n")
    
    results = []
    
    # 运行测试
    results.append(("依赖包检查", test_import()))
    results.append(("版本信息", test_version()))
    results.append(("TTS 功能", test_tts()))
    
    # 显示结果
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60 + "\n")
    
    all_passed = True
    for test_name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{test_name:20s} - {status}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("🎉 所有测试通过！PaddleSpeech 已正确安装。")
    else:
        print("⚠️  部分测试失败，请检查安装。")
    print("=" * 60 + "\n")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
