# PPTMaster

本地运行的Python工具，用于根据用户输入自动生成结构化PPT内容，并导出为符合公司模板的.pptx文件。

## 特点

- **结论先行**: 所有标题必须是结论句，符合高效汇报原则
- **结构清晰**: 固定的5段式结构 (Context → Architecture → Modules → Deep Dive → Actions)
- **快速生成**: 1分钟内获得完整的PPT内容和文件
- **本地运行**: 数据不离开本地环境

## 安装

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置Qwen API Key

```bash
export QWEN_API_KEY="your-api-key-here"
```

### 3. 生成PPT模板

```bash
python create_template.py
```

这将在项目目录下创建 `template.pptx` 文件，包含4种预定义布局。

## 使用方法

### 启动应用

```bash
streamlit run app.py
```

应用将在浏览器中打开，通常在 `http://localhost:8501`

### 输入信息

在Web界面中填写以下信息:

- **Audience**: 受众对象 (例如: Executive Team, Technical Leads)
- **Stage**: 汇报阶段 (例如: Proposal, Progress Update, Final Review)
- **Expected Action**: 希望对方做什么 (例如: Approval, Feedback, Funding)
- **Raw Content**: 原始材料 (项目笔记、技术文档、会议记录等)

### 生成和下载

1. 点击 "🚀 Generate PPT" 按钮
2. 等待30-60秒 (AI处理时间)
3. 查看生成的Markdown内容
4. 点击 "📥 Download PowerPoint File" 下载PPT文件

## 项目结构

```
PPTMaster/
├── app.py                 # Streamlit前端应用
├── llm.py                 # Qwen API集成
├── ppt_generator.py       # PPT生成逻辑
├── prompt.txt             # LLM提示词模板
├── create_template.py     # 模板生成脚本
├── template.pptx          # PPT模板文件 (运行create_template.py生成)
├── requirements.txt       # Python依赖
├── CLAUDE.md              # Claude Code开发指南
└── README.md              # 本文件
```

## 模板布局说明

模板包含4种布局:

| Layout | 用途 | 适用内容 |
|--------|------|----------|
| 0 | 标题 + 要点 | Context, Action Items |
| 1 | 标题 + 表格 | Architecture, Modules |
| 2 | 章节标题 | Section分隔 |
| 3 | 深入分析 | 单个关键模块的详细说明 |

## 开发

### 运行测试

```bash
# 手动测试各个模块
python -c "from llm import load_prompt_template; print(load_prompt_template())"
python -c "from ppt_generator import PPTGenerator; print('PPT module OK')"
```

### 自定义提示词

编辑 `prompt.txt` 文件来修改AI的输出格式和内容要求。

### 修改模板

1. 使用PowerPoint打开 `template.pptx`
2. 修改样式、颜色、字体等
3. 保持4种布局的结构不变
4. 保存文件

## 常见问题

### Q: API调用失败怎么办？

A: 检查以下几点:
- QWEN_API_KEY 环境变量是否正确设置
- 网络连接是否正常
- API key是否有足够的配额

### Q: 生成的PPT内容不符合预期？

A: 可以:
- 在 `prompt.txt` 中调整提示词
- 在原始材料中提供更详细的信息
- 明确指定受众和期望行动

### Q: 如何修改PPT模板？

A:
- 方法1: 直接用PowerPoint编辑 template.pptx
- 方法2: 修改 create_template.py 然后重新生成

## 技术栈

- **Python 3.10+**
- **Streamlit**: Web前端框架
- **python-pptx**: PowerPoint文件生成
- **Qwen API**: 阿里云通义千问大模型

## 许可证

MIT License
