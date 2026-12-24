# 🌤️ 智能天气 Agent APP
一个基于大语言模型（LLM）的智能天气问答助手。用户可以输入自然语言，Agent 会自主判断意图、调用天气 API，并通过 Streamlit 渲染 Web 界面。
## 🛠️ 技术栈
- **核心框架**：Python、Streamlit
- **大模型**：DeepSeek API (Function Calling 机制)
- **数据源**：和风天气 API (QWeather)
- **网络请求**：urllib、gzip (自动处理数据解压)
## 🚀 核心功能
- **自然语言交互**：无需特定格式，像聊天一样查天气。
- **自主工具调用**：基于大模型，自主拆解任务并调用外部 API 获取真实数据。
- **异常容错机制**：网络中断或接口异常时，Agent 可自动捕获异常并回复用户，不崩溃。
- **上下文记忆**：支持多轮对话，保留历史记录。
## 💻 本地运行说明
1. 安装依赖：`pip install openai streamlit`
2. 在 `weather_app.py` 中配置你的 `DEEPSEEK_API_KEY`、`QWEATHER_KEY` 和 `QWEATHER_HOST`。
3. 启动应用：`streamlit run weather_app.py`
