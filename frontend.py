import streamlit as st
import requests
import base64

# ------------------ Helper to encode image ------------------
def get_base64(file_path):
    with open(file_path, "rb") as f:
        data = f.read()
    return base64.b64encode(data).decode()

# Load local images
img_base64 = get_base64("chatboximage.png")
logo_base64 = get_base64("ideassas.png")

# ------------------ Page Config ------------------
st.set_page_config(
    page_title="Property Health Chatbot",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ------------------ Gradient + Decorative Background ------------------
custom_bg = f"""
<style>
/* Hide default chat input box */
div[data-testid="stChatInput"] {{
    display: none !important;
}}

/* Background gradient */
.stApp {{
    background: linear-gradient(to bottom, #ffffff 0%, #e6f2ff 50%, transparent 100%);
    color: #002b80;
    font-family: 'Trebuchet MS', sans-serif;
}}

/* Company Logo */
.logo-container {{
    text-align: center;
    margin-bottom: 20px;
}}
.logo-container img {{
    max-width: 220px;
}}

/* Decorative bottom image */
.stApp::before {{
    content: "";
    position: fixed;
    bottom: 0;
    left: 0;
    width: 100%;
    height: 45vh;
    background-image: url("data:image/png;base64,{img_base64}");
    background-size: cover;
    background-repeat: no-repeat;
    background-position: center;
    opacity: 0.3;
    z-index: -1;
}}

/* Chat container */
.chat-container {{
    display: flex;
    flex-direction: column;
    align-items: center;
}}

/* Chat bubbles */
.chat-bot {{
    text-align: left;
    background-color: rgba(255, 255, 255, 0.95);
    color: #002b80;
    padding: 14px 18px;
    border-radius: 14px;
    margin: 10px 0;
    max-width: 70%;
    font-size: 17px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.1);
}}
.chat-user {{
    text-align: right;
    color: white;
    background-color: #0056D2; /* Stable Blue */
    padding: 14px 18px;
    border-radius: 14px;
    margin: 10px 0;
    margin-left: auto;
    font-weight: bold;
    max-width: 70%;
    font-size: 17px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.15);
}}

/* First bot message - larger & bold */
.chat-bot.first-message {{
    font-size: 20px;
    font-weight: bold;
    color: #003399;
}}

/* Buttons */
button[kind="primary"], .stButton>button {{
    background-color: #0056D2 !important;
    color: white !important;
    border-radius: 12px;
    padding: 10px 20px;
    border: none;
    font-size: 16px;
    font-weight: bold;
    box-shadow: 0 2px 6px rgba(0,0,0,0.15);
}}
button[kind="primary"]:hover, .stButton>button:hover {{
    background-color: #0041A8 !important;
}}
</style>
"""
st.markdown(custom_bg, unsafe_allow_html=True)

# ------------------ Show Company Logo ------------------
st.markdown(
    f"""
    <div class="logo-container">
        <img src="data:image/png;base64,{logo_base64}" alt="Company Logo">
    </div>
    """,
    unsafe_allow_html=True
)

# ------------------ Session State ------------------
if "step" not in st.session_state:
    st.session_state.step = "greet"
if "messages" not in st.session_state:
    st.session_state.messages = []
if "analysis_type" not in st.session_state:
    st.session_state.analysis_type = None
if "uploaded_file" not in st.session_state:
    st.session_state.uploaded_file = None
# ------------------ Helper Functions ------------------
def add_bot_message(msg):
    st.session_state.messages.append({"role": "Bot", "content": msg})

def add_user_message(msg):
    st.session_state.messages.append({"role": "User", "content": msg})

def show_chat():
    st.markdown("<div class='chat-container'>", unsafe_allow_html=True)
    for msg in st.session_state.messages:
        if msg["role"] == "User":
            st.markdown(f"<div class='chat-user'>{msg['content']}</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='chat-bot'>{msg['content']}</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

def call_backend(file, analysis_type):
    endpoint_map = {
        "Pricing": "http://127.0.0.1:8000/analyze/pricing",
        "Forecast": "http://127.0.0.1:8000/analyze/forecast",
        "Demand": "http://127.0.0.1:8000/analyze/demand"
    }
    url = endpoint_map.get(analysis_type)
    if url:
        files = {
            "file": (file.name, file, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        }
        response = requests.post(url, files=files)
        if response.status_code == 200:
            return response.json().get("result", "No result returned.")
        else:
            return f"Backend returned error: {response.status_code}"
    else:
        return "Invalid analysis type."

# ------------------ Chatbot Flow ------------------

# Insert bot prompt before rendering chat
if st.session_state.step == "greet":
    if not st.session_state.messages:
        add_bot_message("👋 Would you like to check the property's health?")

elif st.session_state.step == "choose_analysis":
    if not any("Which analysis" in m["content"] for m in st.session_state.messages if m["role"]=="Bot"):
        add_bot_message("Great! Which analysis would you like to run?")

elif st.session_state.step == "upload_file":
    if not any("Please upload an Excel file" in m["content"] for m in st.session_state.messages if m["role"]=="Bot"):
        add_bot_message(f"Please upload an Excel file for {st.session_state.analysis_type} analysis.")

# Show chat *after* inserting new prompt
show_chat()

# Buttons and Inputs
if st.session_state.step == "greet":
    col1, col2 = st.columns(2)
    if col1.button("Yes"):
        add_user_message("Yes")
        st.session_state.step = "choose_analysis"
        st.rerun()
    if col2.button("No"):
        add_user_message("No")
        add_bot_message("Alright! Feel free to come back anytime 😊")
        st.rerun()

elif st.session_state.step == "choose_analysis":
    col1, col2, col3 = st.columns(3)
    if col1.button("Pricing"):
        add_user_message("Pricing")
        st.session_state.analysis_type = "Pricing"
        st.session_state.step = "upload_file"
        st.rerun()
    if col2.button("Forecast"):
        add_user_message("Forecast")
        st.session_state.analysis_type = "Forecast"
        st.session_state.step = "upload_file"
        st.rerun()
    if col3.button("Demand"):
        add_user_message("Demand")
        st.session_state.analysis_type = "Demand"
        st.session_state.step = "upload_file"
        st.rerun()

elif st.session_state.step == "upload_file":
    uploaded_file = st.file_uploader("Upload Excel", type=["xlsx"])
    if uploaded_file:
        st.session_state.uploaded_file = uploaded_file
        add_user_message(f"Uploaded file: {uploaded_file.name}")
        add_bot_message("🔎 Analyzing... Please wait.")
        result = call_backend(uploaded_file, st.session_state.analysis_type)
        add_bot_message(result)
        st.session_state.step = "choose_analysis"
        st.rerun()
