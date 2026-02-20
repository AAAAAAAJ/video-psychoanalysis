# 视频深度分析 Skill

使用AI进行专业级视频心理学和电影学分析的工具。

## 功能特性

- 🎬 **视频下载**：支持B站、YouTube等主流平台
- 🖼️ **关键帧提取**：智能场景检测和人脸识别
- 🧠 **多维AI分析**：
  - 角色识别与心理画像
  - 表情与微表情分析
  - 镜头语言专业解读
  - 音频转写与情感分析
- 💡 **创作建议**：剧情预测与下一集设计方案
- 📊 **交互报告**：HTML可视化报告与视频联动

## 快速开始

### 1. 安装依赖

```bash
# 系统依赖
brew install ffmpeg yt-dlp

# Python依赖
pip install -r requirements.txt
```

### 2. 配置环境

```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 DOUBAO_API_KEY
```

### 3. 运行分析

```bash
# 分析单个视频
python -m scripts.main --url "https://www.bilibili.com/video/BV1xx411c7mD/"

# 分析本地视频
python -m scripts.main --video "/path/to/video.mp4"

# 批量分析
python -m scripts/batch_analyzer --urls urls.txt
```

## 使用示例

```
$ python -m scripts.main --url "https://www.bilibili.com/video/BV1xx411c7mD/"

[1/6] 正在下载视频... ✓
[2/6] 提取关键帧... 623帧
[3/6] 分析角色... 识别到3位角色
[4/6] 分析心理状态... 完成
[5/6] 分析镜头语言... 完成
[6/6] 生成报告... ✓

✅ 分析完成！

报告已保存至：~/Videos/Analysis/BV1xx411c7mD/report.html

📊 核心发现：
- 识别3位角色，主角情感复杂度评分8.5/10
- 镜头语言专业度7.5/10，擅长使用特写表现内心
- 剧情类型：心理惊悚，核心冲突为身份认同
```

## 项目结构

```
video-psychoanalysis/
├── SKILL.md                    # Skill定义文件
├── README.md                   # 本文件
├── VERSION                     # 版本号
├── .env.example                # 环境变量模板
├── requirements.txt             # Python依赖
├── scripts/                    # Python脚本
│   ├── config.py               # 配置管理
│   ├── video_downloader.py     # 视频下载
│   ├── frame_extractor.py      # 帧提取
│   ├── doubao_client.py        # 豆包API客户端
│   ├── character_tracker.py    # 角色追踪
│   ├── emotion_analyzer.py     # 表情分析
│   ├── shot_detector.py        # 镜头检测
│   ├── audio_analyzer.py       # 音频分析
│   ├── report_generator.py     # 报告生成
│   ├── batch_analyzer.py       # 批量分析
│   └── main.py                 # 主入口
└── templates/                  # 报告模板
    ├── analysis_report.html    # HTML报告模板
    └── report_styles.css        # 样式文件
```

## 分析维度

### 1. 角色识别
- 外貌特征提取
- 性格特质推断
- 角色定位分析
- 标志性动作识别

### 2. 心理状态分析
- 情感轨迹追踪
- 性格特质评估
- 内心冲突识别
- 动机层次分析

### 3. 表情与微表情
- 主要情绪识别
- 微表情捕捉
- 眼神方向分析
- 情绪真实性判断

### 4. 镜头语言分析
- 景别分析（远景/全景/中景/近景/特写）
- 拍摄角度（平视/仰视/俯视/荷兰角）
- 运镜方式（推拉/摇移/跟/升降）
- 构图原则（三分法/黄金分割/对称）
- 光线设计（光位/光质/光比）
- 色彩方案（主色/辅色/对比）
- 剪辑节奏分析

### 5. 创作建议
- 剧情主线预测
- 下一集标题建议
- 剧情反转设计
- 角色弧光规划
- 情感节奏规划
- 电影语言建议

## 输出报告

### HTML交互报告（主要）
- 交互式时间轴
- 视频播放器联动
- 角色关系图谱
- 情感曲线图
- 镜头语言可视化

### Markdown文本报告（次要）
- 结构化分析文本
- 专业术语解读
- 创作建议详述

## 性能指标

- 视频下载成功率：>95%
- 关键帧提取准确率：>90%
- 角色识别准确率：>85%
- 报告生成时间：<5分钟（10分钟视频）

## 技术栈

- **视频处理**：FFmpeg, yt-dlp, OpenCV
- **AI分析**：Doubao-Seed-2.0 Pro (豆包)
- **音频转写**：OpenAI Whisper
- **报告生成**：Jinja2, Chart.js, D3.js

## 注意事项

- 首次使用需要配置豆包API密钥
- 长视频分析可能需要较长时间
- API调用有频率限制
- 分析结果仅供参考

## 版本

v1.0.0 - 初始版本

## 许可

仅供学习使用，请勿用于商业用途

## 截图学英语 Web 应用（MVP）

新增了一个独立应用：`apps/screenshot_english_app`，支持：
- 上传英文截图
- 直接粘贴剪贴板截图（Ctrl/Cmd + V）
- 自动分句翻译 + 语法要点
- 单词/句子发音（浏览器朗读）
- 词汇候选一键加入生词本
- 在句子中选中单词可直接加入生词本
- 本地 SQLite 生词本查看
- 批量截图分析（最多 10 张）
- SRS 复习（Again/Hard/Good/Easy）
- 生词本 CSV 导出（`/vocab/export.csv`）

### 启动方式

```bash
pip install -r requirements.txt
cp .env.example .env
# 在 .env 填写 OPENAI_API_KEY
python apps/screenshot_english_app/app.py
```

浏览器打开：`http://127.0.0.1:5050`

### 使用豆包 OpenAI 兼容接口（ARK）示例

```bash
OPENAI_API_KEY=your_ark_api_key
OPENAI_BASE_URL=https://ark.cn-beijing.volces.com/api/v3
OPENAI_MODEL=doubao-seed-2-0-pro-260215
```

也支持沿用 `DOUBAO_API_KEY/DOUBAO_BASE_URL/DOUBAO_MODEL` 变量。
