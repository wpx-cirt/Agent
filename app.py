import streamlit as st
from agent.react_agent import ReactAgent
import time

# 页面配置
st.set_page_config(
    page_title="React Agent 智能助手",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# 自定义CSS样式
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stChatMessage {
        border-radius: 10px;
        margin-bottom: 10px;
    }
    .info-box {
        background-color: #f0f2f6;
        padding: 10px;
        border-radius: 5px;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# 页面标题
st.markdown('<p class="main-header">🤖 React Agent 智能助手</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">基于 ReAct 框架的智能对话系统</p>', unsafe_allow_html=True)
st.divider()

# 初始化会话状态
if "agent" not in st.session_state:
    with st.spinner("正在初始化智能助手..."):
        st.session_state["agent"] = ReactAgent()
        time.sleep(0.5)  # 给用户一个视觉反馈

if "messages" not in st.session_state:
    st.session_state["messages"] = []

if "chat_count" not in st.session_state:
    st.session_state["chat_count"] = 0

# 侧边栏 - 对话管理
with st.sidebar:
    st.header("⚙️ 设置")
    
    # 显示对话统计
    st.markdown(f"**对话轮数**: {st.session_state['chat_count']}")
    st.markdown(f"**消息总数**: {len(st.session_state['messages'])}")
    
    st.divider()
    
    # 清除对话按钮
    if st.button("🗑️ 清除对话历史", use_container_width=True, type="secondary"):
        st.session_state["messages"] = []
        st.session_state["chat_count"] = 0
        st.rerun()
    
    st.divider()
    
    # 使用说明
    st.markdown("### 📖 使用说明")
    st.markdown("""
    - 在下方输入框输入您的问题
    - 助手会基于 ReAct 框架进行推理
    - 支持流式输出，实时显示回答
    - 可随时清除对话历史
    """)

# 显示聊天历史
for message in st.session_state["messages"]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 聊天输入框
prompt = st.chat_input("输入您的问题...", key="chat_input")

if prompt:
    # 显示用户消息
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state["messages"].append({"role": "user", "content": prompt})
    
    # 显示助手思考和回答
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        try:
            with st.spinner("🤔 正在思考..."):
                res_stream = st.session_state["agent"].execute_stream(prompt)
                
                # 流式输出
                for chunk in res_stream:
                    full_response += chunk
                    message_placeholder.markdown(full_response + "▌")
                
                # 完成输出
                message_placeholder.markdown(full_response)
                
                # 保存到会话状态
                st.session_state["messages"].append({
                    "role": "assistant", 
                    "content": full_response
                })
                st.session_state["chat_count"] += 1
                
        except Exception as e:
            error_msg = f"❌ 发生错误: {str(e)}"
            message_placeholder.markdown(error_msg)
            st.session_state["messages"].append({
                "role": "assistant", 
                "content": error_msg
            })
            st.error(f"详细错误信息: {str(e)}")
    
    st.rerun()