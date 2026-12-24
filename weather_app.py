import streamlit as st
import json
import urllib.request
import urllib.parse
import gzip
from openai import OpenAI

# ================= 1. 配置密钥 =================
DEEPSEEK_API_KEY = st.secrets["DEEPSEEK_API_KEY"]
QWEATHER_KEY = st.secrets["QWEATHER_KEY"]
QWEATHER_HOST = st.secrets["QWEATHER_HOST"]

client = OpenAI(api_key=DEEPSEEK_API_KEY, base_url="https://api.deepseek.com")

# ================= 2. 工具函数 =================
def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        raw = resp.read()
        if raw[:2] == b'\x1f\x8b':
            return json.loads(gzip.decompress(raw).decode('utf-8'))
        else:
            return json.loads(raw.decode('utf-8'))

def get_weather(city: str):
    try:
        geo_url = f"https://{QWEATHER_HOST}/geo/v2/city/lookup?location={urllib.parse.quote(city)}&key={QWEATHER_KEY}"
        geo_data = fetch_json(geo_url)
        if geo_data.get("code") != "200" or not geo_data.get("location"):
            return {"错误": f"找不到城市：{city}"}
        
        location_id = geo_data["location"][0]["id"]
        real_city_name = geo_data["location"][0]["name"]

        weather_url = f"https://{QWEATHER_HOST}/v7/weather/now?location={location_id}&key={QWEATHER_KEY}"
        weather_data = fetch_json(weather_url)

        if weather_data.get("code") == "200":
            now = weather_data["now"]
            return {
                "城市": real_city_name, "天气": now["text"], "温度": f"{now['temp']}℃",
                "体感温度": f"{now['feelsLike']}℃", "湿度": f"{now['humidity']}%"
            }
        return {"错误": "天气获取失败"}
    except Exception as e:
        return {"错误": str(e)}

tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "获取指定城市的实时天气。",
        "parameters": {
            "type": "object",
            "properties": {"city": {"type": "string", "description": "城市名称"}},
            "required": ["city"],
        },
    },
}]

# ================= 3. 核心 Agent 逻辑 =================
def chat_agent(user_input):
    messages = [{"role": "user", "content": user_input}]
    for _ in range(5): 
        response = client.chat.completions.create(
            model="deepseek-chat", messages=messages, tools=tools,
            extra_body={"thinking": {"type": "disabled"}},
        )
        message = response.choices[0].message
        messages.append(message)

        if not message.tool_calls:
            return message.content

        for tool_call in message.tool_calls:
            if tool_call.function.name == "get_weather":
                args = json.loads(tool_call.function.arguments)
                result = get_weather(args["city"])
                messages.append({
                    "role": "tool", "tool_call_id": tool_call.id,
                    "content": json.dumps(result, ensure_ascii=False),
                })
    return "抱歉，大脑短路了。"

# ================= 4. Streamlit 界面渲染 =================
st.set_page_config(page_title="我的天气 Agent", page_icon="🌤️")
st.title("🌤️ 智能天气 Agent APP")
st.caption("Powered by DeepSeek & QWeather")

# 初始化聊天记录
if "messages" not in st.session_state:
    st.session_state.messages = []

# 展示历史聊天记录
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 底部输入框
if prompt := st.chat_input("问问天气吧，比如：北京今天适合跑步吗？"):
    # 显示用户提问
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Agent 思考并回答
    with st.chat_message("assistant"):
        with st.spinner("Agent 正在查询天气..."):
            response_text = chat_agent(prompt)
            st.markdown(response_text)
    
    # 保存回答
    st.session_state.messages.append({"role": "assistant", "content": response_text})
