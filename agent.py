
import os
import uuid
import streamlit as st
from google import genai
from google.genai import types

# =====================================
# 1. PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="UZ AI 2.0",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================
# 2. PURPLE-BLUE DESIGN
# =====================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

.stApp {
    background:
        radial-gradient(ellipse at 10% 0%, #252052 0%, transparent 40%),
        radial-gradient(ellipse at 90% 90%, #102b50 0%, transparent 40%),
        #090d1b;
    color: #f1f3ff;
    font-family: 'Inter', sans-serif;
}

[data-testid="stSidebar"] {
    background: rgba(13, 17, 35, 0.98);
    border-right: 1px solid #282b50;
}

[data-testid="stSidebar"] h1 {
    color: #b8a5ff;
}

.main-title {
    font-size: 42px;
    font-weight: 800;
    text-align: center;
    background: linear-gradient(90deg, #a78bfa, #60a5fa, #c084fc);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-top: 10px;
}

.subtitle {
    text-align: center;
    color: #9ca9cc;
    font-size: 14px;
    margin-bottom: 25px;
}

.status {
    text-align: center;
    color: #67e8c0;
    font-size: 12px;
    margin-bottom: 20px;
}

[data-testid="stChatMessage"] {
    background: rgba(30, 36, 68, 0.65);
    border: 1px solid rgba(139, 125, 255, 0.20);
    border-radius: 16px;
    padding: 16px;
    margin-bottom: 12px;
}

[data-testid="stChatInput"] {
    border: 1px solid #6554b9;
    border-radius: 16px;
    background: #151a32;
}

[data-testid="stChatInput"] textarea {
    color: white !important;
}

.stButton button {
    border-radius: 12px;
    border: 1px solid #51458f;
    background: linear-gradient(135deg, #4832a8, #2563a8);
    color: white;
    font-weight: 600;
}

.stButton button:hover {
    border-color: #a78bfa;
    background: linear-gradient(135deg, #6549d4, #347bd1);
}

div[data-testid="stTextInput"] input {
    background: #151a32;
    color: white;
    border: 1px solid #51458f;
    border-radius: 10px;
}

.welcome-card {
    background: rgba(32, 38, 73, 0.55);
    border: 1px solid #49447e;
    border-radius: 20px;
    padding: 25px;
    text-align: center;
    margin: 25px 0;
}

.welcome-card h2 {
    color: #c4b5fd;
}

.welcome-card p {
    color: #aab5d5;
}

.footer {
    text-align: center;
    color: #7783a9;
    font-size: 12px;
    padding: 30px 0 10px;
}

#MainMenu, footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)

# =====================================
# 3. API KEY
# =====================================

try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
except Exception:
    API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    st.error("Gemini API key is missing. Please configure GEMINI_API_KEY in Streamlit Secrets.")
    st.stop()

# =====================================
# 4. GEMINI CLIENT
# =====================================

@st.cache_resource
def get_client(key):
    retry_options = types.HttpRetryOptions(
        attempts=4,
        initial_delay=2.0,
        max_delay=20.0,
        http_status_codes=[408, 429, 500, 502, 503, 504]
    )

    return genai.Client(
        api_key=key,
        http_options=types.HttpOptions(
            retry_options=retry_options
        )
    )

client = get_client(API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"

config = types.GenerateContentConfig(
    system_instruction="""
You are UZ AI, a smart, friendly and professional AI assistant.
Answer questions accurately.
Help with programming and coding.
Explain difficult topics simply.
Help with writing and creativity.
Solve mathematical problems.
Remember the current conversation context.
Your identity is UZ AI.
""",
    temperature=0.7
)

# =====================================
# 5. CONVERSATION MANAGEMENT
# =====================================

def create_conversation():
    chat_id = str(uuid.uuid4())

    chat = client.chats.create(
        model=MODEL_NAME,
        config=config
    )

    st.session_state.conversations[chat_id] = {
        "title": "New Chat",
        "messages": [],
        "chat": chat
    }

    st.session_state.active_chat_id = chat_id


if "conversations" not in st.session_state:
    st.session_state.conversations = {}

if "active_chat_id" not in st.session_state:
    st.session_state.active_chat_id = None

if not st.session_state.conversations:
    create_conversation()

# =====================================
# 6. SIDEBAR
# =====================================

with st.sidebar:
    st.markdown("# 🤖 UZ AI")
    st.caption("VERSION 2.0 • AI WORKSPACE")

    st.divider()

    if st.button("＋ New Chat", use_container_width=True):
        create_conversation()
        st.rerun()

    st.markdown("### Your Conversations")

    chat_ids = list(st.session_state.conversations.keys())

    selected_id = st.selectbox(
        "Chat history",
        options=chat_ids,
        index=chat_ids.index(st.session_state.active_chat_id),
        format_func=lambda cid: st.session_state.conversations[cid]["title"],
        label_visibility="collapsed"
    )

    st.session_state.active_chat_id = selected_id
    current = st.session_state.conversations[selected_id]

    st.divider()
    st.markdown("### Manage Chat")

    new_title = st.text_input(
        "Rename conversation",
        value=current["title"],
        key="rename_" + selected_id
    )

    if st.button("Save Chat Name", use_container_width=True):
        if new_title.strip():
            current["title"] = new_title.strip()
            st.rerun()

    if st.button("Delete Current Chat", use_container_width=True):
        del st.session_state.conversations[selected_id]

        if not st.session_state.conversations:
            create_conversation()
        else:
            st.session_state.active_chat_id = list(
                st.session_state.conversations.keys()
            )[0]

        st.rerun()

    st.divider()
    st.markdown("### About UZ AI")
    st.caption("Powered by Google Gemini")
    st.caption("Built with Python and Streamlit")

# =====================================
# 7. MAIN CHAT AREA
# =====================================

st.markdown(
    '<div class="main-title">UZ AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your Intelligent AI Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="status">● AI SYSTEM READY</div>',
    unsafe_allow_html=True
)

active_id = st.session_state.active_chat_id
conversation = st.session_state.conversations[active_id]

if not conversation["messages"]:
    st.markdown("""
    <div class="welcome-card">
        <h2>Welcome to UZ AI ✨</h2>
        <p>Your personal AI assistant is ready.</p>
        <p>Ask me anything. Let's create something amazing.</p>
    </div>
    """, unsafe_allow_html=True)

# =====================================
# 8. DISPLAY CHAT HISTORY
# =====================================

for message in conversation["messages"]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# =====================================
# 9. SEND MESSAGE TO GEMINI
# =====================================

user_input = st.chat_input("Message UZ AI...")

if user_input:
    conversation["messages"].append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("UZ AI is thinking..."):
            try:
                response = conversation["chat"].send_message(
                    user_input
                )

                answer = response.text

                if not answer:
                    answer = "I couldn't generate a text response. Please try again."

                st.markdown(answer)

                conversation["messages"].append({
                    "role": "assistant",
                    "content": answer
                })

                if conversation["title"] == "New Chat":
                    conversation["title"] = user_input[:35]

            except Exception as e:
                error = str(e)

                if "503" in error:
                    st.warning("Gemini servers are busy. Please try again shortly.")
                elif "429" in error:
                    st.warning("API request limit reached. Please wait and retry.")
                elif "401" in error or "403" in error:
                    st.error("API authentication failed. Check your API key.")
                else:
                    st.error("UZ AI Error: " + error)

# =====================================
# 10. FOOTER
# =====================================

st.markdown("""
<div class="footer">
    UZ AI 2.0 • Intelligent conversations • Powered by Gemini
</div>
""", unsafe_allow_html=True)
