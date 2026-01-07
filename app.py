import streamlit as st
from dotenv import load_dotenv
from rag.retriever import RAGWithGemini

# ================= SETUP =================
load_dotenv()

st.set_page_config(
    page_title="Food Delivery Explainer Bot",
    page_icon="🍕",
    layout="wide"
)

rag_engine = RAGWithGemini()

USER_IMG = "https://cdn-icons-png.flaticon.com/512/847/847969.png"
BOT_IMG = "https://cdn-icons-png.flaticon.com/512/4712/4712109.png"

# ================= UI HEADER =================
st.title("🍕 Food Delivery Order Lifecycle Explainer")
st.caption("Informational only • No order tracking • No delivery promises")

# ================= SESSION STATE =================
if "messages" not in st.session_state:
    st.session_state.messages = []

# ================= MESSAGE DISPLAY =================
def display_message(role, message):
    if role == "user":
        st.markdown(f"""
        <div style="display:flex; justify-content:flex-end; margin:10px;">
            <div style="
                background:#DCF8C6;
                color:#000000;
                padding:10px;
                border-radius:15px;
                max-width:70%;
                font-size:15px;
                line-height:1.5;
            ">
                {message}
            </div>
            <img src="{USER_IMG}" width="38" style="border-radius:50%; margin-left:8px;">
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="display:flex; justify-content:flex-start; margin:10px;">
            <img src="{BOT_IMG}" width="38" style="border-radius:50%; margin-right:8px;">
            <div style="
                background:#F1F0F0;
                color:#000000;
                padding:10px;
                border-radius:15px;
                max-width:70%;
                font-size:15px;
                line-height:1.5;
            ">
                {message}
            </div>
        </div>
        """, unsafe_allow_html=True)

# ================= CHAT HISTORY =================
for msg in st.session_state.messages:
    display_message(msg["role"], msg["content"])

# ================= INPUT =================
user_input = st.text_input(
    "Ask about food delivery process",
    placeholder="e.g. Why does my order show 'Preparing' for long time?"
)

if st.button("Explain") and user_input.strip():
    # User message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })
    display_message("user", user_input)

    # AI response
    with st.spinner("Explaining..."):
        context = rag_engine.retrieve(user_input)
        reply = rag_engine.generate_answer(user_input, context)

    st.session_state.messages.append({
        "role": "assistant",
        "content": reply
    })
    display_message("assistant", reply)