import streamlit as st
import requests

st.set_page_config(page_title="我的知识库助手", page_icon="📚")

st.title("📚 个人专属文献/笔记知识库助手")
st.markdown("上传你的笔记，AI 帮你提取摘要！")

# 获取 API Key (兼容本地和云端)
try:
    API_KEY = st.secrets["API_KEY"]
except:
    # 如果本地没有配置，这里留空
    API_KEY = "在这里填入你的API_KEY_仅用于本地测试"

# 文本输入框
text_input = st.text_area("请粘贴你的笔记内容：", height=200)

if st.button("生成摘要"):
    if not text_input:
        st.warning("请先输入文本！")
    elif not API_KEY:
        st.error("未配置 API Key！")
    else:
        with st.spinner("AI 正在思考中..."):
            # 构造请求 (以 DeepSeek 为例)
            url = "https://api.deepseek.com/chat/completions"
            headers = {
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            }
            data = {
                "model": "deepseek-chat",
                "messages": [
                    {"role": "system", "content": "你是一个专业的笔记助手，请用3句话总结以下内容的核心要点。"},
                    {"role": "user", "content": text_input}
                ]
            }
            
            try:
                response = requests.post(url, headers=headers, json=data, timeout=30)
                result = response.json()
                summary = result['choices'][0]['message']['content']
                st.success("生成成功！")
                st.info(summary)
            except Exception as e:
                st.error(f"请求失败：{e}")
