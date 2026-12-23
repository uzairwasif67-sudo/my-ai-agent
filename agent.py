
import os
import re
import uuid
import base64
import streamlit as st
from google import genai
from google.genai import types

# =========================================
# UZ AI 5.0 - ADVANCED VISUAL AI
# =========================================

st.set_page_config(
    page_title="UZ AI 5.0",
    page_icon="✨",
    layout="wide"
)

TEXT_MODEL = "gemini-3.5-flash-lite"  # Existing working text model
IMAGE_MODEL = "gemini-3.1-flash-lite-image"

# API KEY
try:
    API_KEY = st.secrets.get("GEMINI_API_KEY")
except Exception:
    API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    st.error("GEMINI_API_KEY missing. Add it in Streamlit Secrets.")
    st.stop()

client = genai.Client(api_key=API_KEY)

# =========================================
# DESIGN
# =========================================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg,#080b18,#11152c,#17102d);
    color: white;
}
.block-container {
    max-width: 1100px;
    padding-top: 2rem;
}
.uz-title {
    text-align:center;
    font-size:44px;
    font-weight:900;
    background:linear-gradient(90deg,#a78bfa,#38bdf8);
    -webkit-background-clip:text;
    -webkit-text-fill-color:transparent;
}
.uz-subtitle {
    text-align:center;
    color:#a5b4fc;
    margin-bottom:25px;
}
[data-testid="stSidebar"] {
    background:#0c1022;
}
[data-testid="stChatMessage"] {
    background:rgba(35,39,75,.65);
    border:1px solid rgba(139,92,246,.25);
    border-radius:16px;
    padding:14px;
}
.stButton button {
    background:linear-gradient(90deg,#6d28d9,#2563eb);
    color:white;
    border:0;
    border-radius:10px;
    font-weight:600;
}
.stButton button:hover {
    border:1px solid #a78bfa;
    color:white;
}
</style>
""", unsafe_allow_html=True)

# =========================================
# SESSION STATE
# =========================================

if "chats" not in st.session_state:
    first_id = str(uuid.uuid4())
    st.session_state.chats = {
        first_id: {"name": "New Chat", "messages": []}
    }
    st.session_state.active_chat = first_id

if st.session_state.active_chat not in st.session_state.chats:
    st.session_state.active_chat = next(iter(st.session_state.chats))

active_id = st.session_state.active_chat
active_chat = st.session_state.chats[active_id]

# =========================================
# SIDEBAR
# =========================================

with st.sidebar:
    st.markdown("## ✨ UZ AI 5.0")
    st.caption("Advanced Visual AI Assistant")
    st.divider()

    if st.button("＋ New Chat", use_container_width=True):
        new_id = str(uuid.uuid4())
        st.session_state.chats[new_id] = {
            "name": "New Chat", "messages": []
        }
        st.session_state.active_chat = new_id
        st.rerun()

    chat_ids = list(st.session_state.chats.keys())

    selected = st.selectbox(
        "Chat History",
        chat_ids,
        index=chat_ids.index(active_id),
        format_func=lambda x: st.session_state.chats[x]["name"]
    )

    if selected != active_id:
        st.session_state.active_chat = selected
        st.rerun()

    st.divider()
    st.markdown("### Manage Chat")

    rename = st.text_input(
        "Chat name",
        value=active_chat["name"],
        key=f"rename_{active_id}"
    )

    if st.button("Rename Chat", use_container_width=True):
        if rename.strip():
            active_chat["name"] = rename.strip()
            st.rerun()

    if st.button("Delete Current Chat", use_container_width=True):
        del st.session_state.chats[active_id]
        if not st.session_state.chats:
            new_id = str(uuid.uuid4())
            st.session_state.chats[new_id] = {
                "name": "New Chat", "messages": []
            }
        st.session_state.active_chat = next(iter(st.session_state.chats))
        st.rerun()

    st.divider()
    st.caption("💬 AI Chat")
    st.caption("🖼️ Image generation")
    st.caption("📎 Image / PDF / TXT uploads")

# =========================================
# AI TEXT RESPONSE
# =========================================

def get_text_response(prompt, file_parts=None, file_text=None):
    history = []

    for msg in active_chat["messages"][-16:]:
        history.append(
            f"{msg['role'].upper()}: {msg['content']}"
        )

    instructions = """
You are UZ AI 5.0, a helpful, smart and friendly AI assistant.
Answer in the user's language.
Explain difficult topics clearly and use examples.

If the user explicitly asks you to create, draw, generate,
or show a picture, append one image instruction at the end:

[[UZ_IMAGE: detailed English description of the image]]

You may also append this instruction when a diagram or picture
would substantially improve an educational explanation.
Do not append it for greetings or ordinary text answers.
Never display the instruction as normal text.
"""

    full_prompt = (
        instructions
        + "\n\nConversation:\n"
        + "\n".join(history)
        + "\n\nCurrent message:\n"
        + prompt
    )

    if file_text:
        full_prompt += "\n\nUploaded text:\n" + file_text[:15000]

    contents = [full_prompt]
    if file_parts:
        contents.extend(file_parts)

    response = client.models.generate_content(
        model=TEXT_MODEL,
        contents=contents
    )

    return response.text or "Sorry, I couldn't generate a response."

# =========================================
# IMAGE GENERATION
# =========================================

def generate_image(prompt, uploaded_image=None):
    contents = [prompt]

    if uploaded_image is not None:
        contents.append(uploaded_image)

    response = client.models.generate_content(
        model=IMAGE_MODEL,
        contents=contents,
        config=types.GenerateContentConfig(
            response_modalities=["TEXT", "IMAGE"]
        )
    )

    for part in response.parts:
        if part.inline_data:
            return (
                part.inline_data.data,
                part.inline_data.mime_type or "image/png"
            )

    return None, None

def is_quota_error(error):
    message = str(error).upper()
    return (
        "429" in message
        or "RESOURCE_EXHAUSTED" in message
        or "QUOTA" in message
    )

# =========================================
# HEADER
# =========================================

st.markdown(
    '<div class="uz-title">✨ UZ AI 5.0</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="uz-subtitle">'
    'Think • Create • Learn • Imagine'
    '</div>',
    unsafe_allow_html=True
)

# =========================================
# SHOW CHAT HISTORY
# =========================================

for msg in active_chat["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

        if msg.get("image"):
            image_data = base64.b64decode(msg["image"])
            st.image(image_data, use_container_width=True)

            st.download_button(
                "⬇️ Download Image",
                data=image_data,
                file_name="uz_ai_image.png",
                mime=msg.get("mime", "image/png"),
                key=f"download_{msg['id']}"
            )

# =========================================
# FILE UPLOAD
# =========================================

uploaded = st.file_uploader(
    "📎 Attach an image, PDF or TXT",
    type=["png", "jpg", "jpeg", "webp", "pdf", "txt"],
    key=f"file_{active_id}"
)

file_parts = []
file_text = None
uploaded_image = None

if uploaded:
    raw = uploaded.getvalue()

    if uploaded.type.startswith("image/"):
        st.image(raw, width=280)
        uploaded_image = types.Part.from_bytes(
            data=raw, mime_type=uploaded.type
        )
        file_parts.append(uploaded_image)

    elif uploaded.type == "application/pdf":
        file_parts.append(
            types.Part.from_bytes(
                data=raw, mime_type="application/pdf"
            )
        )
        st.success("PDF attached: " + uploaded.name)

    elif uploaded.type == "text/plain":
        file_text = raw.decode("utf-8", errors="replace")
        st.success("TXT attached: " + uploaded.name)

# =========================================
# IMAGE MODE
# =========================================

image_mode = st.toggle(
    "🎨 Create an image",
    value=False,
    help="Turn this on to request a new AI-generated image."
)

# =========================================
# CHAT INPUT
# =========================================

user_prompt = st.chat_input("Message UZ AI 5.0...")

if user_prompt:

    user_msg = {
        "id": str(uuid.uuid4()),
        "role": "user",
        "content": user_prompt
    }

    if uploaded and uploaded.type.startswith("image/"):
        user_msg["image"] = base64.b64encode(
            uploaded.getvalue()
        ).decode("utf-8")
        user_msg["mime"] = uploaded.type

    active_chat["messages"].append(user_msg)

    if active_chat["name"] == "New Chat":
        active_chat["name"] = user_prompt[:32]

    with st.chat_message("user"):
        st.markdown(user_prompt)
        if uploaded and uploaded.type.startswith("image/"):
            st.image(uploaded.getvalue(), width=250)
        elif uploaded:
            st.caption("📎 " + uploaded.name)

    with st.chat_message("assistant"):
        try:
            with st.spinner("UZ AI is thinking..."):
                answer = get_text_response(
                    user_prompt,
                    file_parts=file_parts,
                    file_text=file_text
                )

            match = re.search(
                r"\[\[UZ_IMAGE:\s*(.*?)\]\]",
                answer,
                re.DOTALL
            )

            image_prompt = match.group(1).strip() if match else None

            answer = re.sub(
                r"\[\[UZ_IMAGE:\s*.*?\]\]",
                "",
                answer,
                flags=re.DOTALL
            ).strip()

            if answer:
                st.markdown(answer)

            should_generate = image_mode or bool(image_prompt)

            generated = None
            mime = None

            if should_generate:
                final_image_prompt = (
                    image_prompt
                    or "Create a high-quality image of: " + user_prompt
                )

                with st.spinner("🎨 Creating your image..."):
                    try:
                        generated, mime = generate_image(
                            final_image_prompt,
                            uploaded_image=uploaded_image
                        )

                    except Exception as image_error:
                        if is_quota_error(image_error):
                            st.warning(
                                "Image generation ki quota abhi available "
                                "nahi hai. Text chat bilkul working hai. "
                                "Baad mein dobara try karna."
                            )
                        else:
                            st.warning(
                                "Image generate nahi hui. "
                                "Image model access check karo."
                            )
                            st.caption(str(image_error))

                if generated:
                    st.image(
                        generated,
                        caption="Created by UZ AI 5.0",
                        use_container_width=True
                    )

                    st.download_button(
                        "⬇️ Download Image",
                        data=generated,
                        file_name="uz_ai_image.png",
                        mime=mime,
                        key=f"new_{uuid.uuid4()}"
                    )

            assistant_msg = {
                "id": str(uuid.uuid4()),
                "role": "assistant",
                "content": answer
            }

            if generated:
                assistant_msg["image"] = base64.b64encode(
                    generated
                ).decode("utf-8")
                assistant_msg["mime"] = mime

            active_chat["messages"].append(assistant_msg)

        except Exception as error:
            st.error("UZ AI text service mein error aaya.")
            st.caption(str(error))

st.divider()
st.markdown(
    "<center style='color:#818cf8'>UZ AI 5.0 • Powered by Gemini</center>",
    unsafe_allow_html=True
)
