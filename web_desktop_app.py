"""
TTS Web 桌面应用 - 使用 Flask + 浏览器界面

这是一个更可靠的桌面应用方案：
1. 使用 Flask 作为后端
2. 使用浏览器作为界面
3. 自动打开浏览器窗口
4. 支持单个和批量转换
"""

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import os
import threading
import webbrowser
from pathlib import Path
import time
import re

# 导入 PaddleSpeech
from paddlespeech.cli.tts.infer import TTSExecutor

# 导入音频处理库
try:
    from pydub import AudioSegment
    AUDIO_PROCESSING_AVAILABLE = True
except ImportError:
    AUDIO_PROCESSING_AVAILABLE = False
    print("⚠️  pydub 未安装，速度调节功能将不可用")

app = Flask(__name__)
CORS(app)

# 配置
OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 用户自定义输出目录（可通过 API 修改）
user_output_dir = OUTPUT_DIR

# TTS 配置选项 - 完整的声学模型列表
TTS_MODELS = {
    # === 中文模型 ===
    "fastspeech2_csmsc": {
        "name": "标准女声",
        "description": "清晰自然的女声（推荐）",
        "lang": "zh",
        "category": "中文",
        "multi_speaker": False,
        "vocoders": ["pwgan_csmsc", "hifigan_csmsc", "mb_melgan_csmsc"]
    },
    "fastspeech2_male": {
        "name": "标准男声",
        "description": "⚠️ 注意：此模型生成的是女声，不是男声。如需男声请使用多说话人模型 spk_id=10",
        "lang": "zh",
        "category": "中文",
        "multi_speaker": False,
        "vocoders": ["pwgan_male", "hifigan_male"]
    },
    "fastspeech2_aishell3": {
        "name": "多说话人女声",
        "description": "174 种不同音色（需指定 spk_id: 0-173）。男声推荐：spk_id=10, 40, 60, 100",
        "lang": "zh",
        "category": "中文",
        "multi_speaker": True,
        "vocoders": ["pwgan_aishell3", "hifigan_aishell3"]
    },
    "speedyspeech_csmsc": {
        "name": "快速女声",
        "description": "速度更快的女声合成",
        "lang": "zh",
        "category": "中文",
        "multi_speaker": False,
        "vocoders": ["pwgan_csmsc", "hifigan_csmsc", "mb_melgan_csmsc"]
    },
    "tacotron2_csmsc": {
        "name": "Tacotron2 女声",
        "description": "经典端到端模型，音质自然",
        "lang": "zh",
        "category": "中文",
        "multi_speaker": False,
        "vocoders": ["pwgan_csmsc", "hifigan_csmsc"]
    },
    "fastspeech2_mix": {
        "name": "中英混合女声",
        "description": "支持中英文混合语音合成",
        "lang": "zh",  # 注意：fastspeech2_mix 支持 zh/en/mix 三种模式
        "category": "中英混合",
        "multi_speaker": False,
        "vocoders": ["pwgan_csmsc", "hifigan_csmsc", "mb_melgan_csmsc"]
    },
    
    # === 英文模型 ===
    "fastspeech2_ljspeech": {
        "name": "英文女声",
        "description": "高质量英文语音合成",
        "lang": "en",
        "category": "英文",
        "multi_speaker": False,
        "vocoders": ["pwgan_ljspeech", "hifigan_ljspeech"]
    },
    "fastspeech2_vctk": {
        "name": "英文多说话人",
        "description": "多种英文音色（需指定 spk_id）",
        "lang": "en",
        "category": "英文",
        "multi_speaker": True,
        "vocoders": ["pwgan_vctk", "hifigan_vctk"]
    },
    "tacotron2_ljspeech": {
        "name": "Tacotron2 英文",
        "description": "经典英文 TTS 模型",
        "lang": "en",
        "category": "英文",
        "multi_speaker": False,
        "vocoders": ["pwgan_ljspeech", "hifigan_ljspeech", "waveflow_ljspeech"]
    }
}

VOCODERS = {
    # === 中文声码器 ===
    "pwgan_csmsc": {
        "name": "PWG (标准)",
        "description": "平衡质量和速度（推荐）",
        "category": "中文"
    },
    "hifigan_csmsc": {
        "name": "HiFiGAN (高质量)",
        "description": "最高音质，稍慢",
        "category": "中文"
    },
    "mb_melgan_csmsc": {
        "name": "MelGAN (快速)",
        "description": "最快速度",
        "category": "中文"
    },
    
    # === 男声声码器 ===
    "pwgan_male": {
        "name": "PWG (男声)",
        "description": "男声专用声码器",
        "category": "男声"
    },
    "hifigan_male": {
        "name": "HiFiGAN (男声)",
        "description": "男声高质量",
        "category": "男声"
    },
    
    # === 多说话人声码器 ===
    "pwgan_aishell3": {
        "name": "PWG (多说话人)",
        "description": "AISHELL-3 专用",
        "category": "多说话人"
    },
    "hifigan_aishell3": {
        "name": "HiFiGAN (多说话人)",
        "description": "AISHELL-3 高质量",
        "category": "多说话人"
    },
    
    # === 英文声码器 ===
    "pwgan_ljspeech": {
        "name": "PWG (英文)",
        "description": "英文标准声码器",
        "category": "英文"
    },
    "hifigan_ljspeech": {
        "name": "HiFiGAN (英文)",
        "description": "英文高质量",
        "category": "英文"
    },
    "waveflow_ljspeech": {
        "name": "WaveFlow (英文)",
        "description": "基于流的声码器",
        "category": "英文"
    },
    
    # === 英文多说话人声码器 ===
    "pwgan_vctk": {
        "name": "PWG (英文多说话人)",
        "description": "VCTK 专用",
        "category": "英文多说话人"
    },
    "hifigan_vctk": {
        "name": "HiFiGAN (英文多说话人)",
        "description": "VCTK 高质量",
        "category": "英文多说话人"
    }
}

# 初始化 TTS 引擎
print("正在初始化 TTS 引擎...")

# PaddleSpeech 引擎
tts_executor = TTSExecutor()
print("✅ PaddleSpeech 初始化完成！")

# 全局状态
conversion_status = {
    'current': 0,
    'total': 0,
    'status': 'idle',
    'message': ''
}


@app.route('/')
def index():
    """主页"""
    return render_template('index.html')


def add_pauses_to_text(text, pause_duration=0.3):
    """在标点符号后添加停顿标记"""
    # 在句号、问号、感叹号后添加较长停顿
    text = re.sub(r'([。！？])', r'\1[PAUSE_LONG]', text)
    # 在逗号、分号后添加短停顿
    text = re.sub(r'([，、；])', r'\1[PAUSE_SHORT]', text)
    return text


def adjust_audio_speed(input_file, output_file, speed=1.0):
    """调整音频速度（需要 pydub）- 优化版本保持音质"""
    if not AUDIO_PROCESSING_AVAILABLE or speed == 1.0:
        if input_file != output_file:
            import shutil
            shutil.copy(input_file, output_file)
        return
    
    try:
        from pydub import AudioSegment
        from pydub.effects import speedup
        
        # 读取音频，保持原始质量
        audio = AudioSegment.from_wav(input_file)
        
        # 使用 speedup 效果来改变速度，这样可以保持音调
        if speed > 1.0:
            # 加速：使用 speedup 函数（保持音调）
            playback_speed = speed
            audio_adjusted = speedup(audio, playback_speed=playback_speed)
        elif speed < 1.0:
            # 减速：使用更高质量的重采样方法
            # 通过改变采样率实现减速，然后重采样回原始采样率
            samples = audio.get_array_of_samples()
            new_sample_rate = int(audio.frame_rate / speed)
            audio_adjusted = audio._spawn(samples, overrides={
                "frame_rate": new_sample_rate
            }).set_frame_rate(audio.frame_rate)
        else:
            audio_adjusted = audio
        
        # 保存时使用高质量参数
        audio_adjusted.export(
            output_file, 
            format="wav",
            parameters=["-ar", "24000", "-ac", "1"]  # 24kHz 采样率，单声道
        )
    except Exception as e:
        print(f"速度调节失败: {e}")
        # 如果失败，直接复制原文件
        if input_file != output_file:
            import shutil
            shutil.copy(input_file, output_file)


@app.route('/api/convert', methods=['POST'])
def convert_single():
    """单个文本转换 - 支持 PaddleSpeech"""
    try:
        data = request.json
        text = data.get('text', '').strip()
        engine = data.get('engine', 'paddlespeech')
        am_model = data.get('am_model', 'fastspeech2_csmsc')
        vocoder = data.get('vocoder', 'pwgan_csmsc')
        spk_id = data.get('spk_id', 0)
        speed = float(data.get('speed', 1.0))
        add_pauses = data.get('add_pauses', False)
        use_pinyin = data.get('use_pinyin', False)  # 拼音模式
        
        if not text:
            return jsonify({'success': False, 'message': '文本不能为空'})
        
        # 添加停顿（拼音模式下不添加）
        if add_pauses and not use_pinyin:
            text = add_pauses_to_text(text)
        
        # 使用用户指定的输出目录
        output_dir = user_output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # 生成文件名
        timestamp = int(time.time())
        temp_filename = f"temp_{timestamp}.wav"
        filename = f"single_{timestamp}.wav"
        temp_filepath = os.path.join(output_dir, temp_filename)
        filepath = os.path.join(output_dir, filename)
        
        # 准备 TTS 参数
        # 根据模型类型确定语言参数
        model_info = TTS_MODELS.get(am_model, {})
        model_lang = model_info.get('lang', 'zh')
        
        # 拼音模式：使用 frontend="pinyin"
        if use_pinyin:
            # 拼音模式固定使用 zh 语言
            lang_param = 'zh'
            tts_params = {
                'text': text,
                'output': temp_filepath,
                'am': am_model,
                'voc': vocoder,
                'lang': lang_param,
                'frontend': 'pinyin'  # 关键：显式指定拼音前端
            }
        # fastspeech2_mix 和 fastspeech2_male 支持多种语言模式
        # 根据文本内容智能判断
        elif am_model in ['fastspeech2_mix', 'fastspeech2_male']:
            # 检测文本中是否包含英文和中文
            has_english = any(c.isascii() and c.isalpha() for c in text)
            has_chinese = any('\u4e00' <= c <= '\u9fff' for c in text)
            
            if has_english and has_chinese:
                lang_param = 'mix'  # 中英混合
            elif has_english and not has_chinese:
                lang_param = 'en'   # 纯英文
            else:
                lang_param = 'zh'   # 纯中文
            
            tts_params = {
                'text': text,
                'output': temp_filepath,
                'am': am_model,
                'voc': vocoder,
                'lang': lang_param
            }
        elif model_lang == 'en':
            lang_param = 'en'
            tts_params = {
                'text': text,
                'output': temp_filepath,
                'am': am_model,
                'voc': vocoder,
                'lang': lang_param
            }
        else:
            lang_param = 'zh'
            tts_params = {
                'text': text,
                'output': temp_filepath,
                'am': am_model,
                'voc': vocoder,
                'lang': lang_param
            }
        
        # 如果是多说话人模型，添加 spk_id
        if model_info.get('multi_speaker', False):
            tts_params['spk_id'] = spk_id
        
        # 使用 PaddleSpeech 转换
        tts_executor(**tts_params)
        
        # 调整速度
        adjust_audio_speed(temp_filepath, filepath, speed)
        
        # 删除临时文件
        if os.path.exists(temp_filepath) and temp_filepath != filepath:
            os.remove(temp_filepath)
        
        return jsonify({
            'success': True,
            'message': '转换成功！',
            'filename': filename,
            'filepath': filepath,
            'engine': 'PaddleSpeech',
            'settings': {
                'model': am_model,
                'vocoder': vocoder,
                'spk_id': spk_id,
                'speed': speed,
                'pauses': add_pauses,
                'pinyin_mode': use_pinyin
            }
        })
        
    except Exception as e:
        import traceback
        error_msg = str(e)
        traceback.print_exc()
        
        # 检查是否是 NLTK 数据缺失错误
        if 'averaged_perceptron_tagger' in error_msg or 'punkt' in error_msg or 'nltk' in error_msg.lower():
            return jsonify({
                'success': False, 
                'message': f'❌ NLTK 数据缺失\n\n'
                          f'英文和中英混合模型需要 NLTK 数据。\n\n'
                          f'解决方案：\n'
                          f'1. 运行：.venv_paddle/bin/python download_nltk_data.py\n'
                          f'2. 或暂时使用纯中文模型（标准女声、标准男声等）\n\n'
                          f'详细说明请查看：✅_NLTK数据下载说明.md'
            })
        
        return jsonify({'success': False, 'message': f'转换失败：{error_msg}'})


@app.route('/api/convert_batch', methods=['POST'])
def convert_batch():
    """批量转换 - 支持 PaddleSpeech"""
    try:
        data = request.json
        texts = data.get('texts', [])
        engine = data.get('engine', 'paddlespeech')
        am_model = data.get('am_model', 'fastspeech2_csmsc')
        vocoder = data.get('vocoder', 'pwgan_csmsc')
        spk_id = data.get('spk_id', 0)
        speed = float(data.get('speed', 1.0))
        add_pauses = data.get('add_pauses', False)
        use_pinyin = data.get('use_pinyin', False)  # 拼音模式
        
        if not texts:
            return jsonify({'success': False, 'message': '文本列表不能为空'})
        
        # 使用用户指定的输出目录
        output_dir = user_output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # 创建批量输出目录
        batch_dir = os.path.join(output_dir, f"batch_{int(time.time())}")
        os.makedirs(batch_dir, exist_ok=True)
        
        # 更新状态
        conversion_status['total'] = len(texts)
        conversion_status['current'] = 0
        conversion_status['status'] = 'processing'
        
        results = []
        
        for i, text in enumerate(texts, 1):
            try:
                # 添加停顿（拼音模式下不添加）
                processed_text = add_pauses_to_text(text) if (add_pauses and not use_pinyin) else text
                
                temp_filename = f"temp_batch_{i:03d}.wav"
                filename = f"batch_{i:03d}.wav"
                temp_filepath = os.path.join(batch_dir, temp_filename)
                filepath = os.path.join(batch_dir, filename)
                
                # 准备 TTS 参数
                # 根据模型类型确定语言参数
                model_info = TTS_MODELS.get(am_model, {})
                model_lang = model_info.get('lang', 'zh')
                
                # 拼音模式：使用 frontend="pinyin"
                if use_pinyin:
                    # 拼音模式固定使用 zh 语言
                    lang_param = 'zh'
                    tts_params = {
                        'text': processed_text,
                        'output': temp_filepath,
                        'am': am_model,
                        'voc': vocoder,
                        'lang': lang_param,
                        'frontend': 'pinyin'  # 关键：显式指定拼音前端
                    }
                # fastspeech2_mix 和 fastspeech2_male 支持多种语言模式
                # 根据文本内容智能判断
                elif am_model in ['fastspeech2_mix', 'fastspeech2_male']:
                    # 检测文本中是否包含英文和中文
                    has_english = any(c.isascii() and c.isalpha() for c in processed_text)
                    has_chinese = any('\u4e00' <= c <= '\u9fff' for c in processed_text)
                    
                    if has_english and has_chinese:
                        lang_param = 'mix'  # 中英混合
                    elif has_english and not has_chinese:
                        lang_param = 'en'   # 纯英文
                    else:
                        lang_param = 'zh'   # 纯中文
                    
                    tts_params = {
                        'text': processed_text,
                        'output': temp_filepath,
                        'am': am_model,
                        'voc': vocoder,
                        'lang': lang_param
                    }
                elif model_lang == 'en':
                    lang_param = 'en'
                    tts_params = {
                        'text': processed_text,
                        'output': temp_filepath,
                        'am': am_model,
                        'voc': vocoder,
                        'lang': lang_param
                    }
                else:
                    lang_param = 'zh'
                    tts_params = {
                        'text': processed_text,
                        'output': temp_filepath,
                        'am': am_model,
                        'voc': vocoder,
                        'lang': lang_param
                    }
                
                # 如果是多说话人模型，添加 spk_id
                if model_info.get('multi_speaker', False):
                    tts_params['spk_id'] = spk_id
                
                # 使用 PaddleSpeech 转换
                tts_executor(**tts_params)
                
                # 调整速度
                adjust_audio_speed(temp_filepath, filepath, speed)
                
                # 删除临时文件
                if os.path.exists(temp_filepath) and temp_filepath != filepath:
                    os.remove(temp_filepath)
                
                results.append({
                    'index': i,
                    'text': text[:30] + '...' if len(text) > 30 else text,
                    'success': True,
                    'filename': filename
                })
                
                # 更新进度
                conversion_status['current'] = i
                conversion_status['message'] = f'正在转换 {i}/{len(texts)}'
                
            except Exception as e:
                results.append({
                    'index': i,
                    'text': text[:30] + '...' if len(text) > 30 else text,
                    'success': False,
                    'error': str(e)
                })
        
        conversion_status['status'] = 'completed'
        conversion_status['message'] = '批量转换完成'
        
        success_count = sum(1 for r in results if r['success'])
        
        return jsonify({
            'success': True,
            'message': f'批量转换完成！成功：{success_count}/{len(texts)}',
            'results': results,
            'output_dir': batch_dir,
            'engine': 'PaddleSpeech',
            'settings': {
                'model': am_model,
                'vocoder': vocoder,
                'spk_id': spk_id,
                'speed': speed,
                'pauses': add_pauses,
                'pinyin_mode': use_pinyin
            }
        })
        
    except Exception as e:
        conversion_status['status'] = 'error'
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'批量转换失败：{str(e)}'})


@app.route('/api/models')
def get_models():
    """获取可用的 TTS 模型和声码器"""
    return jsonify({
        'models': TTS_MODELS,
        'vocoders': VOCODERS,
        'audio_processing': AUDIO_PROCESSING_AVAILABLE
    })


@app.route('/api/engines')
def get_engines():
    """获取可用的 TTS 引擎"""
    engines = [
        {
            'id': 'paddlespeech',
            'name': 'PaddleSpeech',
            'description': '高质量中文语音合成，完全离线',
            'available': True
        }
    ]
    
    return jsonify({
        'engines': engines,
        'default': 'paddlespeech'
    })


@app.route('/api/status')
def get_status():
    """获取转换状态"""
    return jsonify(conversion_status)


@app.route('/api/play/<path:filename>')
def play_audio(filename):
    """播放音频"""
    try:
        # 先尝试用户输出目录
        filepath = os.path.join(user_output_dir, filename)
        if not os.path.exists(filepath):
            # 如果不存在，尝试默认输出目录
            filepath = os.path.join(OUTPUT_DIR, filename)
        
        if os.path.exists(filepath):
            return send_file(filepath, mimetype='audio/mpeg')
        else:
            return jsonify({'success': False, 'message': '文件不存在'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})


@app.route('/api/open_output')
def open_output():
    """打开输出目录"""
    try:
        os.system(f"open '{user_output_dir}'")
        return jsonify({'success': True, 'message': '已打开输出目录'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})


@app.route('/api/output_dir', methods=['GET', 'POST'])
def output_dir_api():
    """获取或设置输出目录"""
    global user_output_dir
    
    if request.method == 'GET':
        # 获取当前输出目录
        return jsonify({
            'success': True,
            'output_dir': user_output_dir,
            'absolute_path': os.path.abspath(user_output_dir)
        })
    
    elif request.method == 'POST':
        # 设置新的输出目录
        try:
            data = request.json
            new_dir = data.get('output_dir', '').strip()
            
            if not new_dir:
                return jsonify({'success': False, 'message': '输出目录不能为空'})
            
            # 展开用户目录（~）
            new_dir = os.path.expanduser(new_dir)
            
            # 创建目录（如果不存在）
            os.makedirs(new_dir, exist_ok=True)
            
            # 更新全局变量
            user_output_dir = new_dir
            
            return jsonify({
                'success': True,
                'message': '输出目录已更新',
                'output_dir': user_output_dir,
                'absolute_path': os.path.abspath(user_output_dir)
            })
        except Exception as e:
            return jsonify({'success': False, 'message': f'设置失败：{str(e)}'})


@app.route('/api/select_directory', methods=['POST'])
def select_directory():
    """使用系统对话框选择目录"""
    try:
        import tkinter as tk
        from tkinter import filedialog
        
        # 创建隐藏的 Tk 窗口
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        
        # 打开目录选择对话框
        directory = filedialog.askdirectory(
            title='选择输出目录',
            initialdir=user_output_dir
        )
        
        root.destroy()
        
        if directory:
            return jsonify({
                'success': True,
                'directory': directory
            })
        else:
            return jsonify({
                'success': False,
                'message': '未选择目录'
            })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'选择目录失败：{str(e)}'
        })


def open_browser():
    """延迟打开浏览器"""
    time.sleep(1.5)
    webbrowser.open('http://127.0.0.1:5001')


def main():
    """主函数"""
    print("=" * 60)
    print("🎤 PaddleSpeech TTS 桌面应用")
    print("=" * 60)
    print("\n✅ 使用 PaddleSpeech 引擎")
    print("   - 高质量中文语音合成")
    print("   - 完全离线运行")
    print("   - 支持多种声学模型")
    print("\n正在启动服务器...")
    print("浏览器将自动打开应用界面")
    print("\n访问地址：http://127.0.0.1:5001")
    print("按 Ctrl+C 停止服务\n")
    print("=" * 60)
    
    # 在新线程中打开浏览器
    threading.Thread(target=open_browser, daemon=True).start()
    
    # 启动 Flask 应用
    app.run(host='127.0.0.1', port=5001, debug=False)


if __name__ == '__main__':
    main()
