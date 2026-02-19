# 🎬 视频分析器 Skill - 创建完成总结

## ✅ 已创建的文件

### 1. Skill定义文件
```
~/.claude/skills/video-analyzer.md
```
- Skill功能说明
- 使用场景描述
- 触发关键词
- 技术实现细节

### 2. Python分析脚本
```
~/.claude/skills/video-analyzer-script.py (可执行)
```
- 完整的视频分析功能
- 支持命令行直接调用
- Base64视频编码
- API调用与结果保存

### 3. 使用指南
```
~/.claude/skills/README-video-analyzer.md
```
- 快速开始指南
- 配置说明
- 使用技巧
- 故障排除

### 4. 快捷命令
```
~/.claude/skills/va.sh (可执行)
```
- 简化的命令行工具
- 使用 `va <视频路径>` 快速分析

### 5. 测试脚本
```
~/.claude/skills/test-video-analyzer.sh (可执行)
```
- 环境检查
- 依赖验证
- 配置测试

## 🚀 使用方法

### 方式1：在Claude Code中使用（推荐）

```
分析这个视频：~/Downloads/我的视频.mp4
```

Claude会自动调用video-analyzer skill。

### 方式2：快捷命令

```bash
# 添加到PATH（可选）
export PATH="$PATH:$HOME/.claude/skills"

# 使用快捷命令
va ~/Downloads/video.mp4
```

### 方式3：直接运行Python脚本

```bash
python3 ~/.claude/skills/video-analyzer-script.py ~/Downloads/video.mp4
```

## 📊 分析内容

每次分析会提供：

### 1. 爆款原因分析
- ✓ 心理学层面：情绪共鸣、集体记忆、焦虑释放
- ✓ 传播学层面：社交货币属性、转发逻辑
- ✓ 内容创意层面：差异化融合、创新点

### 2. 角色深度分析
- ✓ 外在特征与行为细节
- ✓ 性格特征与心理画像
- ✓ 角色关系与互动模式

### 3. 专业镜头分析
- ✓ 分段镜头语言解读
- ✓ 影调、构图、运镜分析
- ✓ 剪辑点与节奏控制

### 4. 剧情预测
- ✓ 故事主线梳理
- ✓ 核心冲突分析
- ✓ 后续发展预测

### 5. 下一集设计建议
- ✓ 具体剧情设计
- ✓ 预期违背情节
- ✓ 传播点预埋

## 📁 输出文件

每次分析会生成：

```
/Users/ajtoy/Downloads/
├── video_analysis_result_[时间戳].txt   # 文本报告
└── 视频分析报告_[视频名称].html         # 精美HTML报告
```

## 🎨 HTML报告特点

- 🎨 赛博朋克风格设计
- 📊 数据可视化展示
- 🏷️ 标签云
- 🎭 角色卡片
- 🎬 时间戳标注
- 📱 响应式布局
- ✨ 滚动动画效果
- 🌈 渐变色彩系统

## ⚙️ 系统要求

- ✓ Python 3.x
- ✓ openai 库 >= 1.0
- ✓ 火山引擎 API Key
- ✓ 稳定的网络连接

## 📦 依赖安装

```bash
# 安装openai库
pip3 install --upgrade "openai>=1.0"

# 或使用用户目录安装
pip3 install --upgrade --user "openai>=1.0"
```

## 🔧 配置API密钥

### 方式1：环境变量（推荐）

```bash
# 编辑 ~/.zshrc 或 ~/.bash_profile
export VOLC_API_KEY="your_api_key_here"
export VOLC_BASE_URL="https://ark.cn-beijing.volces.com/api/v3"
export VOLC_MODEL="doubao-seed-2-0-pro-260215"
```

### 方式2：直接修改脚本

编辑 `~/.claude/skills/video-analyzer-script.py`，修改配置区域：

```python
VOLC_API_KEY = "your_api_key_here"
VOLC_BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"
VOLC_MODEL = "doubao-seed-2-0-pro-260215"
```

## 🧪 测试Skill

运行测试脚本验证配置：

```bash
~/.claude/skills/test-video-analyzer.sh
```

## 💡 使用技巧

### 技巧1：压缩大视频

```bash
# 使用ffmpeg压缩
ffmpeg -i input.mp4 -c:v libx264 -crf 28 -preset medium output.mp4
```

### 技巧2：批量分析

```bash
# 创建批处理脚本
for video in ~/Downloads/*.mp4; do
    va "$video"
done
```

### 技巧3：自定义统计数据

修改脚本中的stats参数来匹配你的视频数据：

```python
stats = {
    "likes": 5000,      # 点赞数
    "shares": 8000,     # 转发数
    "recommends": 3000  # 推荐数
}
```

## 📚 相关资源

- [火山引擎API文档](https://www.volcengine.com/docs/82379)
- [Seedance 2.0产品页](https://www.volcengine.com/product/seedance)
- [OpenAI Python SDK](https://github.com/openai/openai-python)

## 🐛 故障排除

| 问题 | 解决方法 |
|------|---------|
| API返回400错误 | 压缩视频或使用云端URL |
| 找不到视频文件 | 使用绝对路径 |
| HTML无法打开 | 手动打开HTML文件 |
| openai库未安装 | pip3 install --upgrade "openai>=1.0" |
| 权限被拒绝 | chmod +x ~/.claude/skills/*.sh |

## 📝 版本信息

- **版本**: v1.0
- **创建日期**: 2026-02-15
- **创建者**: Claude Sonnet 4.5
- **模型**: doubao-seed-2-0-pro-260215
- **状态**: ✅ 已测试并可用

---

**🎉 恭喜！视频分析器Skill已成功创建并配置完成！**

现在你可以：
1. 在Claude Code中直接说"分析这个视频"
2. 使用 `va <视频路径>` 快速分析
3. 生成精美的HTML分析报告
