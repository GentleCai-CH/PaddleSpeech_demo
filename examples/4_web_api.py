"""
示例 4：Web API 服务

这个示例展示了如何创建一个 Web API 服务，提供文本转语音功能。
"""

from flask import Flask, request, send_file, jsonify, render_template_string
from flask_cors import CORS
from paddlespeech.cli.tts.infer import TTSExecutor
import os
import uuid
import time

app = Flask(__name__)
CORS(app)

# 全局 TTS 执行器
tts_executor = None
TEMP_DIR = "../output/temp"

# 确保临时目录存在
os.makedirs(TEMP_DIR, exist_ok=True)


def init_tts():
    """初始化 TTS 执行器"""
    global tts_executor
    if tts_executor is None:
        print("正在初始化 TTS 执行器...")
        tts_executor = TTSExecutor()
        print("✅ TTS 执行器初始化完成！")


# 简单的 HTML 页面
HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>PaddleSpeech TTS Web Demo</title>
    <meta charset="utf-8">
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 50px auto;
            padding: 20px;
        }
        h1 { color: #333; }
        textarea {
            width: 100%;
            height: 150px;
            padding: 10px;
            font-size: 16px;
        }
        button {
            background-color: #4CAF50;
            color: white;
            padding: 10px 20px;
            font-size: 16px;
            border: none;
            cursor: pointer;
            margin-top: 10px;
        }
        button:hover { background-color: #45a049; }
        #status { margin-top: 20px; padding: 10px; }
        .success { background-color: #d4edda; color: #155724; }
        .error { background-color: #f8d7da; color: #721c24; }
        audio { width: 100%; margin-top: 20px; }
    </style>
</head>
<body>
    <h1>🎙️ PaddleSpeech TTS Web Demo</h1>
    <p>输入文本，点击"生成语音"按钮，即可将文本转换为语音。</p>
    
    <textarea id="text" placeholder="请输入要转换的文本...">你好，欢迎使用 PaddleSpeech 文本转语音系统！</textarea>
    <br>
    <button onclick="generateSpeech()">🎵 生成语音</button>
    
    <div id="status"></div>
    <audio id="audio" controls style="display:none;"></audio>
    
    <script>
        async function generateSpeech() {
            const text = document.getElementById('text').value;
            const status = document.getElementById('status');
            const audio = document.getElementById('audio');
            
            if (!text.trim()) {
                status.className = 'error';
                status.textContent = '❌ 请输入文本！';
                return;
            }
            
            status.className = '';
            status.textContent = '⏳ 正在生成语音，请稍候...';
            audio.style.display = 'none';
            
            try {
                const response = await fetch('/api/tts', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text: text })
                });
                
                if (response.ok) {
                    const blob = await response.blob();
                    const url = URL.createObjectURL(blob);
                    audio.src = url;
                    audio.style.display = 'block';
                    status.className = 'success';
                    status.textContent = '✅ 语音生成成功！';
                } else {
                    const error = await response.json();
                    status.className = 'error';
                    status.textContent = '❌ 生成失败: ' + error.error;
                }
            } catch (error) {
                status.className = 'error';
                status.textContent = '❌ 请求失败: ' + error.message;
            }
        }
    </script>
</body>
</html>
"""


@app.route('/')
def index():
    """首页"""
    return render_template_string(HTML_PAGE)


@app.route('/api/tts', methods=['POST'])
def text_to_speech():
    """
    文本转语音 API
    
    请求体:
        {
            "text": "要转换的文本",
            "lang": "zh",  # 可选，默认 zh
            "am": "fastspeech2_csmsc",  # 可选
            "voc": "pwgan_csmsc"  # 可选
        }
    
    返回:
        音频文件（WAV 格式）
    """
    try:
        data = request.json
        text = data.get('text', '')
        lang = data.get('lang', 'zh')
        am = data.get('am', 'fastspeech2_csmsc')
        voc = data.get('voc', 'pwgan_csmsc')
        
        if not text:
            return jsonify({"error": "文本不能为空"}), 400
        
        # 生成唯一文件名
        filename = f"tts_{uuid.uuid4().hex[:8]}_{int(time.time())}.wav"
        output_path = os.path.join(TEMP_DIR, filename)
        
        # 执行 TTS
        print(f"正在转换文本: {text[:50]}...")
        tts_executor(
            text=text,
            output=output_path,
            am=am,
            voc=voc,
            lang=lang,
            device="cpu"
        )
        
        print(f"✅ 转换成功: {output_path}")
        
        # 返回音频文件
        return send_file(
            output_path,
            mimetype='audio/wav',
            as_attachment=True,
            download_name='output.wav'
        )
    
    except Exception as e:
        print(f"❌ 转换失败: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        "status": "ok",
        "service": "PaddleSpeech TTS API",
        "version": "1.0.0"
    })


def cleanup_old_files():
    """清理旧的临时文件"""
    try:
        current_time = time.time()
        for filename in os.listdir(TEMP_DIR):
            filepath = os.path.join(TEMP_DIR, filename)
            if os.path.isfile(filepath):
                file_age = current_time - os.path.getmtime(filepath)
                if file_age > 3600:
                    os.remove(filepath)
                    print(f"清理旧文件: {filename}")
    except Exception as e:
        print(f"清理文件时出错: {e}")


def main():
    """主函数"""
    print("=" * 60)
    print("PaddleSpeech TTS - Web API 服务")
    print("=" * 60 + "\n")
    
    # 初始化 TTS
    init_tts()
    
    # 清理旧文件
    cleanup_old_files()
    
    print("\n" + "=" * 60)
    print("🚀 服务已启动！")
    print("=" * 60)
    print(f"📍 Web 界面: http://localhost:5000")
    print(f"📍 API 端点: http://localhost:5000/api/tts")
    print(f"📍 健康检查: http://localhost:5000/api/health")
    print("=" * 60 + "\n")
    
    # 启动服务
    app.run(host='0.0.0.0', port=5000, debug=False)


if __name__ == "__main__":
    main()
