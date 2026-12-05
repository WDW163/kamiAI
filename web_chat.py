import streamlit as st
import urllib.request
import json

# 网页的标题和图标
st.set_page_config(page_title="我的专属AI", page_icon="🤖")
st.title("🤖 我的专属 AI 助手")

# 从云端保险箱自动读取密钥
api_key = st.secrets["DEEPSEEK_API_KEY"]

# 侧边栏控制面板
with st.sidebar:
    st.header("控制面板")
    if st.button("🧹 清空聊天记录"):
        st.session_state.messages = []
        st.rerun()
# 初始化聊天记录
if "messages" not in st.session_state:
    st.session_state.messages = []

# 把之前的聊天记录展示在页面上
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 底部输入框
if prompt := st.chat_input("你好，有什么我可以帮你的吗？"):
    
    # 把你的话存进记录并显示出来
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 准备发给 API 的数据
    url = "https://api.deepseek.com/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    # 组装历史对话，让 AI 有记忆
    messages_for_api = [{"role": "system", "content": "你是一个幽默、耐心的AI学习助手，专门辅导大二学生。"}]
    for msg in st.session_state.messages:
        messages_for_api.append({"role": msg["role"], "content": msg["content"]})
        
    data = {
        "model": "deepseek-chat",
        "messages": messages_for_api
    }

    # 显示“思考中”动画，并请求
    with st.chat_message("assistant"):
        with st.spinner("AI 正在思考..."):
            try:
                req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers, method='POST')
                with urllib.request.urlopen(req) as response:
                    result = json.loads(response.read().decode('utf-8'))
                    reply = result['choices'][0]['message']['content']
                    st.markdown(reply)
                    st.session_state.messages.append({"role": "assistant", "content": reply})
            except Exception as e:
                st.error(f"出错了，请检查云端密钥配置是否正确: {e}")
