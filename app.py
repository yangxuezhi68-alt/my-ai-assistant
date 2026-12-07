import streamlit as st
import requests
import json
import os

# ==========================================
# 1. 页面基本配置与初始化
# ==========================================
st.set_page_config(
    page_title="个人专属文献/笔记知识库助手",
    page_icon="📚",
    layout="wide"
)

# 初始化 Session State (用于保存历史记录)
if "history" not in st.session_state:
    st.session_state.history = []

# ==========================================
# 2. 读取 API Key (兼容云端和本地)
# ==========================================
try:
    # 优先从 Streamlit Cloud 的 Secrets 读取
    API_KEY = st.secrets["API_KEY"]
except Exception:
    # 如果本地运行，尝试从环境变量读取（或者你在本地测试时直接写死）
    API_KEY = os.getenv("API_KEY", "你的本地测试Key")

if not API_KEY or "你的本地测试Key" in API_KEY:
    st.warning("⚠️ 未检测到有效的 API Key，请在后台配置 Secrets 或环境变量。")

# ==========================================
# 3. AI 调用核心函数
# ==========================================
def call_llm_api(text, prompt_type):
    """
    调用大模型 API 的核心函数
    :param text: 用户输入的文本
    :param prompt_type: 选择的模式（摘要/问答/关键词）
    :return: AI 返回的文本结果
    """
    url = "https://api.deepseek.com/chat/completions"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    # 根据模式动态生成 System Prompt
    system_prompts = {
        "生成摘要": "你是一个专业的文献助手。请用简明扼要的语言，提取以下文本的3-5个核心要点：",
        "提取关键词": "你是一个知识图谱专家。请提取以下文本中最关键的5个名词作为关键词，用逗号隔开：",
        "AI 智能问答": "你是一个耐心的AI导师。请针对以下文本内容，回答用户提出的事实性问题。如果文本未提及，请回答不知道。文本内容："
    }
    
    sys_msg = system_prompts.get(prompt_type, "你是一个专业的文本处理助手。")
    
    data = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": sys_msg},
            {"role": "user", "content": text}
        ],
        "temperature": 0.7
    }
    
    try:
        # 发送请求，设置 30 秒超时
        response = requests.post(url, headers=headers, json=data, timeout=30)
        response.raise_for_status() # 如果状态码不是 200，抛出异常
        result = response.json()
        return result['choices'][0]['message']['content']
    except requests.exceptions.Timeout:
        return "❌ 请求超时，请检查网络或稍后重试。"
    except requests.exceptions.RequestException as e:
        return f"❌ 网络请求错误: {str(e)}"
    except KeyError:
        return "❌ 解析错误：API 返回格式异常，请检查密钥是否有效或额度是否耗尽。"
    except Exception as e:
        return f"❌ 未知错误: {str(e)}"

# ==========================================
# 4. UI 界面布局 (侧边栏 + 主内容区)
# ==========================================

# --- 侧边栏 ---
with st.sidebar:
    st.image("https://streamlit.io/images/brand/streamlit-logo-secondary-colormark-darktext.png", width=200)
    st.header("功能导航")
    
    # 导航选择
    mode = st.radio(
        "请选择你要使用的 AI 功能：",
        ("生成摘要", "提取关键词", "AI 智能问答")
    )
    
    st.divider()
    st.markdown("### ⚙️ 系统状态")
    st.success("API 服务: 在线")
    st.info("数据安全: 加密传输")
    
    st.divider()
    if st.button("清空历史记录", use_container_width=True):
        st.session_state.history = []
        st.rerun()

# --- 主界面 ---
st.title("📚 个人专属文献/笔记知识库助手")
st.markdown("上传你的笔记，AI 帮你提取摘要、整理思路！")

# 文本输入区
text_input = st.text_area("请粘贴你的笔记内容：", height=200, placeholder="在这里输入长文本...")

# 交互逻辑
if st.button("开始处理", type="primary"):
    if not text_input.strip():
        st.warning("请先输入文本内容！")
    else:
        with st.spinner(f"AI 正在【{mode}】中，请稍候..."):
            # 调用封装的函数
            ai_result = call_llm_api(text_input, mode)
            
            # 将结果存入历史记录
            if not ai_result.startswith("❌"):
                st.session_state.history.append({
                    "mode": mode,
                    "input": text_input,
                    "output": ai_result
                })
            
            # 显示结果
            if ai_result.startswith("❌"):
                st.error(ai_result)
            else:
                st.success(f"【{mode}】生成成功！")
                st.info(ai_result)

# ==========================================
# 5. 历史记录展示区
# ==========================================
if st.session_state.history:
    st.divider()
    st.subheader("📝 本次运行历史记录")
    # 倒序展示
    for i, record in enumerate(reversed(st.session_state.history)):
        with st.expander(f"记录 {len(st.session_state.history) - i} - {record['mode']}"):
            st.markdown(f"**原始文本：** {record['input'][:100]}...")
            st.markdown(f"**AI 结果：** {record['output']}")
