# Video Psychoanalysis - 使用示例

## 快速开始

### 1. 分析单个视频（URL）

```bash
python -m scripts.main --url "https://www.bilibili.com/video/BV1xx411c7mD/"
```

### 2. 分析本地视频

```bash
python -m scripts.main --video "/path/to/video.mp4"
```

### 3. 批量分析

```bash
# 创建包含URL的文件
cat > urls.txt << EOF
https://www.bilibili.com/video/BV1xx411c7mD/
https://www.youtube.com/watch?v=xxxxx
https://www.bilibili.com/video/BV1yy411c7nE/
EOF

# 批量分析
python -m scripts.main --batch urls.txt
```

### 4. 自定义选项

```bash
# 跳过音频转录
python -m scripts.main --url "https://..." --no-audio

# 只生成Markdown报告
python -m scripts.main --url "https://..." --no-html

# 指定输出目录
python -m scripts.main --url "https://..." --output "/custom/path"
```

## Python API 使用

### 基础使用

```python
from pathlib import Path
from scripts.video_downloader import VideoDownloader
from scripts.frame_extractor import FrameExtractor
from scripts.doubao_client import DoubaoClient
from scripts.character_tracker import track_characters
from scripts.emotion_analyzer import analyze_emotions
from scripts.shot_detector import analyze_shots
from scripts.report_generator import generate_reports

# 1. 下载视频
downloader = VideoDownloader("https://www.bilibili.com/video/BV1xx411c7mD/")
video_path = downloader.download()
work_dir = downloader.output_dir

# 2. 提取帧
frame_extractor = FrameExtractor(video_path, work_dir)
frame_paths = frame_extractor.extract()

# 3. 初始化AI客户端
client = DoubaoClient()

# 4. 分析角色
character_data = track_characters(frame_paths, work_dir, client)

# 5. 分析情感
emotion_data = analyze_emotions(
    frame_paths,
    character_data["characters"],
    work_dir,
    client
)

# 6. 分析镜头
shot_data = analyze_shots(frame_paths, work_dir, client)

# 7. 生成报告
analysis_data = {
    "characters": character_data,
    "psychology": emotion_data.get("psychology", {}),
    "shots": shot_data
}

reports = generate_reports(analysis_data, work_dir, downloader.video_id)
print(f"报告已生成: {reports}")
```

### 批量分析

```python
from scripts.batch_analyzer import BatchAnalyzer

# 创建批量分析器
analyzer = BatchAnalyzer(max_workers=3)

# 添加视频到队列
analyzer.add_videos([
    "https://www.bilibili.com/video/BV1xx411c7mD/",
    "https://www.bilibili.com/video/BV1yy411c7nE/",
    "https://www.youtube.com/watch?v=xxxxx"
])

# 处理所有视频
import asyncio
results = asyncio.run(analyzer.process_all())

# 生成对比报告
analyzer.generate_comparison_report()
```

## 环境配置

### 1. 安装系统依赖

```bash
# macOS
brew install ffmpeg yt-dlp

# Ubuntu/Debian
sudo apt update
sudo apt install ffmpeg python3-pip
pip3 install yt-dlp

# Windows
# 从官网下载 FFmpeg: https://ffmpeg.org/download.html
# 使用 pip 安装 yt-dlp
pip install yt-dlp
```

### 2. 安装Python依赖

```bash
# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置API密钥

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件
# 填入你的豆包API密钥
```

## 输出示例

### 控制台输出

```
📥 Downloading video from: https://www.bilibili.com/video/BV1xx411c7mD/
   Video ID: BV1xx411c7mD
✅ Video downloaded: /path/to/video.mp4

============================================================
🎬 Analyzing video: BV1xx411c7mD
============================================================

[1/6] Extracting audio...
🎵 Extracting audio...
✅ Audio extracted: /path/to/audio.mp3

[2/6] Extracting frames...
🖼️  Extracting key frames...
✅ Extracted 623 frames

[3/6] Analyzing characters...
👥 Identifying characters...
✅ Identified 3 characters

[4/6] Analyzing emotions...
😊 Analyzing emotions...
✅ Analyzed emotions for 3 characters

[5/6] Analyzing shots...
🎬 Analyzing cinematography...
✅ Analyzed 20 shots

[6/6] Generating reports...
📊 Generating HTML report...
✅ HTML report saved to /path/to/report.html
📝 Generating Markdown report...
✅ Markdown report saved to /path/to/report.md

============================================================
✅ Analysis complete!
============================================================

📁 Working directory: /path/to/BV1xx411c7mD

📊 Reports:
   HTML: /path/to/BV1xx411c7mD/reports/analysis_report.html
   MARKDOWN: /path/to/BV1xx411c7mD/reports/analysis_report.md

👥 Characters: 3
🖼️  Frames: 623
🎬 Shots: 20

💡 Tip: Open the HTML report for interactive visualizations
```

### HTML报告特性

生成的HTML报告包含：
- 📊 交互式图表（使用Chart.js）
- 👥 角色立体画像
- 🧠 心理状态分析
- 🎬 镜头语言可视化
- 💡 剧情预测与创作建议
- 🎨 色彩方案展示
- 😊 情感时间轴

### JSON数据结构

```json
{
  "characters": {
    "characters": [
      {
        "id": "char_001",
        "name": "角色A",
        "appearance": "外貌描述",
        "personality": ["特质1", "特质2"],
        "role": "主角",
        "signature": "标志性特征",
        "frame_count": 45
      }
    ],
    "relationships": {},
    "appearances": {}
  },
  "psychology": {
    "char_001": {
      "personality_traits": ["果断", "有同理心"],
      "inner_conflicts": ["想要成功 vs 害怕失败"],
      "motivations": "渴望获得认可",
      "emotional_journey": [
        {
          "timestamp": "00:12",
          "emotion": "好奇",
          "intensity": 0.7
        }
      ]
    }
  },
  "shots": {
    "shot_analysis": {
      "shots": [...],
      "statistics": {
        "shot_types": {
          "特写镜头": 15,
          "中景": 8
        },
        "total_shots": 23
      }
    }
  }
}
```

## 常见问题

### Q: 如何获取豆包API密钥？
A: 访问 [火山引擎](https://console.volcengine.com/ark) 注册并创建API密钥。

### Q: 支持哪些视频平台？
A: 支持yt-dlp支持的所有平台，包括：
- Bilibili
- YouTube
- 抖音
- 快手
- 优酷
- 爱奇艺
- 等等

### Q: 分析一个视频需要多长时间？
A: 取决于视频长度和服务器性能：
- 10分钟视频：约3-5分钟
- 包含网络下载时间
- AI分析为主要耗时

### Q: 可以分析本地视频吗？
A: 可以，使用 `--video` 参数指定本地视频路径。

### Q: 如何提高分析速度？
A:
1. 减少 `MAX_CONCURRENT_REQUESTS`（但可能触发限流）
2. 禁用音频转录（`--no-audio`）
3. 降低帧提取频率（修改 `FRAME_EXTRACTION_FPS`）

## 性能优化建议

### 短视频（<5分钟）
- 可以全量分析
- 建议保持默认设置

### 中视频（5-30分钟）
- 考虑禁用音频转录
- 降低帧提取频率到0.5 fps

### 长视频（>30分钟）
- 建议分段分析
- 只分析关键片段
- 使用批量处理功能

## 进阶用法

### 自定义Prompt

```python
from scripts.doubao_client import DoubaoClient

client = DoubaoClient()

# 自定义分析prompt
custom_prompt = """
请分析这个画面的色彩构成和情感基调。
"""

result = client.analyze_image(
    image_path="/path/to/frame.png",
    prompt=custom_prompt
)
```

### 导出原始数据

```python
import json
from pathlib import Path

# 加载分析结果
with open("work_dir/analysis/characters.json") as f:
    data = json.load(f)

# 自定义处理
for char in data["characters"]:
    print(f"{char['name']}: {', '.join(char['personality'])}")
```

## 技术支持

如有问题，请检查：
1. 系统依赖是否正确安装
2. API密钥是否配置
3. 网络连接是否正常
4. 视频URL是否可访问
