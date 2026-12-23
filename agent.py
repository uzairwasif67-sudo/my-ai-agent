import os
import re
import uuid
import base64
import streamlit as st

from google import genai
from google.genai import types


# ==========================================
# 1. PAGE CONFIG
# ==========================================

st.set_page_config(
    page_title="UZ AI 4.0",
    page_icon="✨",
    layout="wide"
)

TEXT_MODEL = "gemini-3.5-flash-lite"
IMAGE_MODEL = "gemini-2.5-flash-image"


# ==========================================
# 2. API KEY
# ==========================================

API_KEY = None

try:
    API_KEY = st.secrets.get("GEMINI_API_KEY")
except Exception:
    API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    st.error("GEMINI_API_KEY nahi mili. Streamlit Secrets mein API key add karo.")
    st.stop()

client = genai.Client(api_key=API_KEY)


# ==========================================
# 3. FUTURISTIC PURPLE-BLUE DESIGN
# ==========================================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #080b18, #11152c, #17102d);
    color: #ffffff;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1100px;
    padding-top: 2rem;
}

h1, h2, h3, p, label {
    color: #f5f3ff;
}

.uz-title {
    font-size: 42px;
    font-weight: 800;
    text-align: center;
    background: linear-gradient(90deg, #8b5cf6, #38bdf8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.uz-subtitle {
    text-align: center;
    color: #a5b4fc;
    margin-bottom: 25px;
}

[data-testid="stChatMessage"] {
    background: rgba(35, 39, 75, 0.65);
    border: 1px solid rgba(139, 92, 246, 0.25);
    border-radius: 16px;
    padding: 15px;
    margin-bottom: 12px;
}

[data-testid="stSidebar"] {
    background: #0c1022;
    border-right: 1px solid #29264c;
}

.stButton button {
    background: linear-gradient(90deg, #6d28d9, #2563eb);
    color: white;
    border: 0;
    border-radius: 10px;
    font-weight: 600;
}

.stButton button:hover {
    border: 1px solid #a78bfa;
    color: white;
}

[data-testid="stChatInput"] {
    border: 1px solid #6d5bd0;
    border-radius: 14px;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# 4. SESSION STATE
# ==========================================

if "chats" not in st.session_state:
    first_id = str(uuid.uuid4())

    st.session_state.chats = {
        first_id: {
            "name": "New Chat",
            "messages": []
        }
    }

    st.session_state.active_chat = first_id

if "active_chat" not in st.session_state:
    st.session_state.active_chat = next(iter(st.session_state.chats))

if st.session_state.active_chat not in st.session_state.chats:
    st.session_state.active_chat = next(iter(st.session_state.chats))

active_id = st.session_state.active_chat
active_chat = st.session_state.chats[active_id]


# ==========================================
# 5. SIDEBAR: CHAT MANAGEMENT
# ==========================================

with st.sidebar:
    st.markdown("## ✨ UZ AI 4.0")
    st.caption("Your Visual AI Assistant")

    st.divider()

    if st.button("＋ New Chat", use_container_width=True):
        new_id = str(uuid.uuid4())

        st.session_state.chats[new_id] = {
            "name": "New Chat",
            "messages": []
        }

        st.session_state.active_chat = new_id
        st.rerun()

    st.markdown("### Chat History")

    chat_ids = list(st.session_state.chats.keys())

    selected_id = st.selectbox(
        "Your conversations",
        options=chat_ids,
        index=chat_ids.index(st.session_state.active_chat),
        format_func=lambda x: st.session_state.chats[x]["name"],
        label_visibility="collapsed"
    )

    if selected_id != st.session_state.active_chat:
        st.session_state.active_chat = selected_id
        st.rerun()

    st.divider()

    st.markdown("### Manage Current Chat")

    new_name = st.text_input(
        "Rename chat",
        value=active_chat["name"],
        key=f"rename_{active_id}"
    )

    if st.button("Rename Chat", use_container_width=True):
        clean_name = new_name.strip()

        if clean_name:
            active_chat["name"] = clean_name
            st.success("Chat renamed!")
            st.rerun()

    if st.button("Delete Current Chat", use_container_width=True):
        del st.session_state.chats[active_id]

        if not st.session_state.chats:
            new_id = str(uuid.uuid4())

            st.session_state.chats[new_id] = {
                "name": "New Chat",
                "messages": []
            }

        st.session_state.active_chat = next(
            iter(st.session_state.chats)
        )

        st.rerun()

    st.divider()

    st.caption("🖼️ Image generation enabled")
    st.caption("📎 Image, PDF and TXT uploads supported")


# ==========================================
# 6. GEMINI TEXT RESPONSE
# ==========================================

def get_ai_response(user_prompt, uploaded_part=None, uploaded_text=None):

    history = ""

    for message in active_chat["messages"][-12:]:
        role = "User" if message["role"] == "user" else "UZ AI"
        history += f"\n{role}: {message['content']}\n"

    instructions = """
You are UZ AI, a helpful and friendly AI assistant.

Answer the user's question clearly and naturally.

IMPORTANT VISUAL RULE:
If a picture, illustration, or educational diagram would genuinely
help explain the answer, add exactly one image instruction at the
VERY END of your response in this format:

[[UZ_IMAGE: detailed English description of the image to generate]]

Only add this instruction when a visual would be useful.
Do not add it to ordinary greetings or simple answers.
Do not show the image instruction as normal text.
Keep your normal answer before the instruction.

If the user directly asks you to create, draw, or show a picture,
always add an image instruction.

Never claim an image was generated unless the image tool succeeds.
"""

    prompt = f"""
{instructions}

Conversation:
{history}

Current user message:
{user_prompt}
"""

    if uploaded_text:
        prompt += f"\n\nText file contents:\n{uploaded_text[:15000]}"

    contents = [prompt]

    if uploaded_part is not None:
        contents.append(uploaded_part)

    response = client.models.generate_content(
        model=TEXT_MODEL,
        contents=contents
    )

    return response.text or "Sorry, mujhe jawab generate karne mein problem hui."


# ==========================================
# 7. GEMINI IMAGE GENERATION
# ==========================================

def generate_ai_image(image_prompt):

    response = client.models.generate_content(
        model=IMAGE_MODEL,
        contents=(
            "Create a high-quality, clear and visually useful image: "
            + image_prompt
        ),
        config=types.GenerateContentConfig(
            response_modalities=["TEXT", "IMAGE"]
        )
    )

    for candidate in response.candidates or []:
        for part in candidate.content.parts or []:
            if part.inline_data and part.inline_data.data:
                return (
                    part.inline_data.data,
                    part.inline_data.mime_type or "image/png"
                )

    return None, None


# ==========================================
# 8. DISPLAY CHAT
# ==========================================

st.markdown(
    '<div class="uz-title">✨ UZ AI 4.0</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="uz-subtitle">'
    'Your intelligent AI assistant with visual answers'
    '</div>',
    unsafe_allow_html=True
)

for message in active_chat["messages"]:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("image_b64"):
            image_bytes = base64.b64decode(message["image_b64"])

            st.image(
                image_bytes,
                use_container_width=True
            )

            st.download_button(
                "⬇️ Download Image",
                data=image_bytes,
                file_name="uz_ai_image.png",
                mime=message.get("mime_type", "image/png"),
                key=f"download_{message['id']}"
            )


# ==========================================
# 9. FILE UPLOAD
# ==========================================

uploaded_file = st.file_uploader(
    "📎 Upload an image, PDF or TXT file",
    type=["png", "jpg", "jpeg", "webp", "pdf", "txt"],
    key=f"upload_{active_id}"
)

uploaded_part = None
uploaded_text = None

if uploaded_file:

    file_bytes = uploaded_file.getvalue()
    file_type = uploaded_file.type

    if file_type.startswith("image/"):
        st.image(
            file_bytes,
            caption=uploaded_file.name,
            width=300
        )

        uploaded_part = types.Part.from_bytes(
            data=file_bytes,
            mime_type=file_type
        )

    elif file_type == "application/pdf":
        uploaded_part = types.Part.from_bytes(
            data=file_bytes,
            mime_type="application/pdf"
        )

        st.success(f"PDF attached: {uploaded_file.name}")

    elif file_type == "text/plain":
        uploaded_text = file_bytes.decode(
            "utf-8",
            errors="replace"
        )

        st.success(f"Text file attached: {uploaded_file.name}")


# ==========================================
# 10. CHAT INPUT AND AI PROCESSING
# ==========================================

user_prompt = st.chat_input(
    "Message UZ AI or ask it to create a picture..."
)

if user_prompt:

    # Show user message
    user_message = {
        "id": str(uuid.uuid4()),
        "role": "user",
        "content": user_prompt
    }

    if uploaded_file and uploaded_file.type.startswith("image/"):
        user_message["image_b64"] = base64.b64encode(
            uploaded_file.getvalue()
        ).decode("utf-8")

        user_message["mime_type"] = uploaded_file.type

    active_chat["messages"].append(user_message)

    if active_chat["name"] == "New Chat":
        active_chat["name"] = user_prompt[:30]

    with st.chat_message("user"):
        st.markdown(user_prompt)

        if uploaded_file and uploaded_file.type.startswith("image/"):
            st.image(uploaded_file.getvalue(), width=250)

        elif uploaded_file:
            st.caption(f"📎 {uploaded_file.name}")

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner("UZ AI is thinking..."):

            try:
                answer = get_ai_response(
                    user_prompt,
                    uploaded_part,
                    uploaded_text
                )

                # Find image-generation instruction
                image_match = re.search(
                    r"\[\[UZ_IMAGE:\s*(.*?)\]\]",
                    answer,
                    re.DOTALL
                )

                image_prompt = None

                if image_match:
                    image_prompt = image_match.group(1).strip()

                    answer = re.sub(
                        r"\[\[UZ_IMAGE:\s*.*?\]\]",
                        "",
                        answer,
                        flags=re.DOTALL
                    ).strip()

                if answer:
                    st.markdown(answer)

                generated_image = None
                generated_mime = None

                if image_prompt:
                    with st.spinner("🎨 Creating your picture..."):
                        generated_image, generated_mime = generate_ai_image(
                            image_prompt
                        )

                    if generated_image:
                        st.image(
                            generated_image,
                            caption="Created by UZ AI",
                            use_container_width=True
                        )

                        st.download_button(
                            "⬇️ Download Image",
                            data=generated_image,
                            file_name="uz_ai_image.png",
                            mime=generated_mime,
                            key=f"new_download_{uuid.uuid4()}"
                        )
                    else:
                        st.info(
                            "Image generate nahi hui. Dobara try karo."
                        )

                # Save assistant response
                assistant_message = {
                    "id": str(uuid.uuid4()),
                    "role": "assistant",
                    "content": answer
                }

                if generated_image:
                    assistant_message["image_b64"] = base64.b64encode(
                        generated_image
                    ).decode("utf-8")

                    assistant_message["mime_type"] = generated_mime

                active_chat["messages"].append(assistant_message)

            except Exception as error:
                st.error(
                    "UZ AI mein error aaya. "
                    "API key, model access aur internet connection check karo."
                )

                st.caption(str(error))


# ==========================================
# 11. FOOTER
# ==========================================

st.divider()

st.markdown(
    "<center style='color:#818cf8'>"
    "UZ AI 4.0 • Powered by Gemini"
    "</center>",
    unsafe_allow_html=True
)
