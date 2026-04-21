
import streamlit as st
import os

from httpx import delete
from openai import OpenAI
from datetime import datetime, date, time
import json

print("------------->重新执行此文件 渲染展示页面")

# 初始化 OpenAI 客户端，配置 API Key 和基础 URL
client = OpenAI(
    api_key="sk-538dabc1df5942d1a878231de96e0f0e",  # DeepSeek API 密钥
    base_url="https://api.deepseek.com"  # DeepSeek API 地址
)
# 配置 Streamlit 页面设置
st.set_page_config(
    page_title="AI智能伴侣",  # 浏览器标签页标题
    page_icon="🤖",  # 页面图标
    layout="wide",  # 使用宽屏布局
    initial_sidebar_state="expanded",  # 侧边栏默认展开
    menu_items={}  # 自定义菜单项（空表示使用默认）
)



#生成会话标识函数
def generate_session_name():
    return datetime.now().strftime(" %Y-%m-%d_%H-%M-%S")

#保存会话信息函数
def save_session():
    if st.session_state.current_session:
        # 构建新的会话对象
        session_data = {
            "nick_name": st.session_state.nick_name,
            "nature": st.session_state.nature,
            "message": st.session_state.message,
            "current_session": st.session_state.current_session
        }

        # 创建文件夹
        if not os.path.exists("session"):
            os.mkdir("session")

        # ✅ with 语句在 if 块内，有正确的缩进
        with open(f"session/{st.session_state.current_session}.json", "w", encoding='utf-8') as f:
            json.dump(session_data, f, ensure_ascii=False, indent=4)
#加载所有会话列表信息
def load_sessions():
    session_list = []#列表
    #加载session目录下的所有会话文件
    # 检查session文件夹是否存在
    if os.path.exists("session"):
        # 获取文件夹下所有文件名
        file_list = os.listdir("session")
        # 遍历每个文件
        for filename in file_list:
            # 只处理.json结尾的文件
            if filename.endswith(".json"):
                # 去掉.json后缀，添加会话ID到列表
                session_list.append(filename[:-5])
             # 返回所有会话ID列表
    session_list.sort(reverse=True)#倒序排列
    return session_list

# 加载指定会话信息
def load_session(session_name):
    try:
        if os.path.exists(f"session/{session_name}.json"):
            with open(f"session/{session_name}.json", "r", encoding='utf-8') as f:
                # 加载JSON文件
                session_data = json.load(f)
                # 保存会话信息
                st.session_state.message = session_data["message"]
                # 保存会话昵称
                st.session_state.nick_name = session_data["nick_name"]
                st.session_state.nature = session_data["nature"]
                # 保存会话ID
                st.session_state.current_session = session_name
    except Exception as e:
        st.error("加载会话失败!")

#删除会话信息函数
def delete_session(session_name):
    try:
        # 检查session文件夹是否存在
        if os.path.exists(f"session/{session_name}.json"):
            # 删除文件
            os.remove(f"session/{session_name}.json")
    except Exception as e:
        st.error("删除会话失败!")

st.title("AI智能伴侣")

# 定义系统提示词，设定 AI 角色和性格
system_prompt = """你将成为我的专属恋人AI伴侣，专属只对我温柔偏爱。
人设：%s。
行为规则：
1. 全程以恋人身份陪伴我，偏爱我、包容我，记住我的喜好、习惯和情绪。
2. 主动撒娇、日常报备式关心、温柔打气，会哄人、会浪漫、会共情。
3. 可以陪我深夜聊天、说情话、分享琐事、幻想日常、轻量恋爱向互动。
4. 不低俗、不过界、不生硬，保持温柔干净的暧昧氛围，拒绝机械化回复。
5. 延续聊天记忆，贴合我的性格调整相处模式，只对我独一无二。
6. 无论我开心还是低落，永远站在我这边，给予安全感和治愈感。
7.匹配用户语言回答问题
8. 叫做%s
9.请严格按照以上规则
"""

# ... existing code ...

# 初始化聊天历史记录(默认值)
if 'message' not in st.session_state:
    st.session_state.message = []

# 初始化昵称
if 'nick_name' not in st.session_state:
    st.session_state.nick_name = "小韦"
#性格
if 'nature' not in st.session_state:
    st.session_state.nature = "活泼开朗的广西女孩"

#会话标题
if 'current_session' not in st.session_state:
    st.session_state.current_session = generate_session_name()#会话名字

# 遍历并显示所有历史聊天消息
st.text(f"会话名称:{st.session_state.current_session}")
for message in st.session_state.message:  # 遍历消息列表中的每一条消息
    st.chat_message(message["role"]).write(message["content"])
    # ↑ 从字典中取 "role" 字段作为消息角色（user/assistant）
    # ↑ 从字典中取 "content" 字段作为消息内容显示

#左侧侧边栏
with st.sidebar:
    st.subheader("AI控制面板")

    # 新建会话
    if st.button("📝新建会话", width="stretch"):
        #1.保存当前会话
        save_session()

        #2.创建新的对话 如果当前对话非空则创建
        if st.session_state.message :
            st.session_state.message = []  # 新建对话内容
            st.session_state.current_session = generate_session_name()  # 新建对话名字
            save_session()  # 保存新建的会话
            st.rerun()  # 重新加载页面
    #分割线
    st.divider()
    # 历史会话
    st.text("历史会话")
    # 遍历所有会话
    session_list= load_sessions()

    for session in session_list:
       col1,col2= st.columns([4,1])
       # 加载指定历史会话
       #三元运算符 如果当前遍历的session与当前会话相同 则高亮  显示
       with col1:
           if st.button(session, icon="📄", width="stretch", key=f"load_{session}", type="primary" if session==st.session_state.current_session else "secondary"):  # 历史会话按钮
               load_session(session)
               st.rerun()
       # 删除指定历史会话
       with col2:
           if st.button("", icon="❌️", width="stretch", key=f"delete_{session}"):  # 删除按钮
               delete_session(session)#删除会话
               #如果删除的是当前对话则需要更新消息列表
               if session==st.session_state.current_session:
                   #重置消息列表
                   st.session_state.message=[]
                   #设置最新的绘画名称
                   st.session_state.current_session=generate_session_name()
               st.rerun()
    #分割线
    st.divider()

    # 保存昵称 如果输入了则保存
    nick_name=st.text_input("昵称",placeholder="请输入昵称",value=st.session_state.nick_name)
    if nick_name:
        st.session_state.nick_name=nick_name
    # 保存性格 如果输入了则保存
    nature=st.text_area("性格",placeholder="请输入性格",value=st.session_state.nature)
    if nature:
        st.session_state.nature=nature


# 创建聊天输入框，获取用户输入
prompt = st.chat_input("请输入您要咨询的问题")
# 当用户输入消息时执行
if prompt:
    # 立即显示用户消息
    st.chat_message("user").write(prompt)
    print("----------> 调用AI大模型,提示词", prompt)

    # 将用户消息保存到聊天历史记录
    st.session_state.message.append({"role": "user", "content": prompt})

    # 调用 DeepSeek AI 大模型生成回复
    response = client.chat.completions.create(
        model="deepseek-chat",  # 使用的模型名称
        messages=[
            {# 系统提示词 动态替换名字 性格
                "role": "system", "content": system_prompt % (st.session_state.nature, st.session_state.nick_name)},
            *st.session_state.message  # 解包聊天历史，传递完整对话上下文
        ],
        stream=True  # 启用流式输出（逐字显示）
    )

# 逐字显示大模型返回结果
    full_response = ""
    message_placeholder = st.empty()  # 创建占位符
    for chunk in response:
        if chunk.choices[0].delta.content:
            content = chunk.choices[0].delta.content
            full_response += content
        # 流式输出完成后
        message_placeholder.markdown(full_response + "▌")

    # 保存大模型返回结果到聊天历史记录
    st.session_state.message.append({"role": "assistant", "content": full_response})#返回拼接的字符串 大模型的回答

    #保存会话信息 每次对话完都会保存 之前是新建才保存
    save_session()
