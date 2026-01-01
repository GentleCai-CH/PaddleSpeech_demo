# PaddleSpeech TTS 工具

使用 PaddleSpeech 实现的文本转语音（TTS）桌面应用。

## 📋 项目结构

```
TTS_notPinyin/
├── README.md                      # 项目说明文档
├── start                          # 快速启动脚本（推荐）
├── web_desktop_app.py             # Web 桌面应用（主程序）
├── 启动TTS工具.command            # 双击启动脚本
├── run_paddlespeech_app.command   # PaddleSpeech 启动脚本
├── run_web_app.command            # Web 应用启动脚本
├── config/                        # 配置文件
│   └── tts_config.json
├── templates/                     # Web 界面模板
│   └── index.html
├── examples/                      # 示例代码
├── output/                        # 输出音频文件目录
├── texts/                         # 示例文本文件
└── scripts/                       # 工具脚本
```

## 🚀 快速开始

### 方式 1：命令行启动（推荐）

```bash
# 进入项目目录
cd /path/to/TTS_notPinyin

# 启动项目
./start
```

### 方式 2：双击启动

在 Finder 中双击：
```
启动TTS工具.command
```

### 方式 3：直接运行

```bash
python3 web_desktop_app.py
```

浏览器会自动打开应用界面：http://127.0.0.1:5001

### 首次使用

首次运行会自动下载 PaddleSpeech 模型，可能需要几分钟。

## 📖 功能特性

### Web 界面
- 单个文本转语音
- 批量文本转语音
- 实时进度显示
- 音频播放和下载
- 自定义输出目录

### PaddleSpeech 引擎
- 高质量中文语音合成
- 完全离线运行
- 多种声学模型支持
- 多种声码器选项
- 支持多说话人
- 语速调节
- 自动停顿

### 支持的模型

**声学模型：**
- fastspeech2_csmsc - 标准女声（推荐）
- fastspeech2_male - 标准男声
- fastspeech2_aishell3 - 多说话人（174 种音色）
- fastspeech2_mix - 中英混合
- speedyspeech_csmsc - 快速女声
- tacotron2_csmsc - Tacotron2 女声

**声码器：**
- pwgan_csmsc - 平衡质量和速度（推荐）
- hifigan_csmsc - 最高音质
- mb_melgan_csmsc - 最快速度

## ⚙️ 使用说明

### 基本操作

1. **单个转换**
   - 在文本框输入文本
   - 选择声学模型和声码器
   - 点击"生成语音"
   - 点击"播放"试听

2. **批量转换**
   - 切换到"批量转换"标签
   - 每行输入一个文本
   - 点击"批量生成"
   - 查看进度和结果

3. **高级设置**
   - 语速调节（0.5-2.0 倍速）
   - 自动添加停顿
   - 多说话人选择（spk_id）
   - 自定义输出目录

### 快捷键

- 关闭应用：在终端按 `Ctrl+C`
- 刷新页面：`Cmd+R`

## 🎯 常见问题

### 1. 首次启动很慢

首次运行会自动下载模型文件（约 200-500 MB），请耐心等待。

### 2. 浏览器没有自动打开

手动访问：http://127.0.0.1:5000

### 3. 端口被占用

修改 `web_desktop_app.py` 中的端口号：
```python
app.run(host='127.0.0.1', port=5000)  # 改为其他端口
```

### 4. 如何关闭应用

在终端窗口按 `Ctrl+C`

### 5. 输出文件在哪里

默认在 `output/` 目录，可在设置中修改。

## 📚 参考资源

- [PaddleSpeech 官方文档](https://paddlespeech.readthedocs.io/)
- [PaddleSpeech GitHub](https://github.com/PaddlePaddle/PaddleSpeech)
- [PaddlePaddle 官网](https://www.paddlepaddle.org.cn/)

## 📝 许可证

本项目仅供学习参考使用。
