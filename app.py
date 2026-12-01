
import streamlit as st
from dotenv import load_dotenv

from rag.retriever import RAGWithGemini
from auth.authentication import show_authentication, logout_user

from database.chat_history import (
    create_conversation,
    save_message,
    get_conversations,
    get_messages,
    update_conversation_title,
    delete_conversation
)


# ==================================================
# 1. APPLICATION SETUP
# ==================================================

load_dotenv()

st.set_page_config(
    page_title="VAMY Chatbot",
    page_icon="🍕",
    layout="wide"
)


# ==================================================
# 2. AUTHENTICATION
# ==================================================

if not show_authentication():
    st.stop()

user = st.session_state.user
user_id = user["id"]


# ==================================================
# 3. RAG ENGINE
# ==================================================

@st.cache_resource
def load_rag_engine():
    return RAGWithGemini()


try:
    rag_engine = load_rag_engine()

except Exception as error:
    st.error(f"Could not initialize chatbot: {error}")
    st.stop()


# ==================================================
# 4. SESSION STATE INITIALIZATION
# ==================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = None

if "active_user_id" not in st.session_state:
    st.session_state.active_user_id = user_id

# Prevent one user's in-memory chat from appearing
# in another user's session.
if st.session_state.active_user_id != user_id:

    st.session_state.messages = []
    st.session_state.conversation_id = None
    st.session_state.active_user_id = user_id


# ==================================================
# 5. SIDEBAR
# ==================================================

with st.sidebar:

    st.title("🍕 VAMY Chatbot")

    st.subheader("User Profile")

    st.write(f"**Username:** {user['username']}")
    st.write(f"**Email:** {user['email']}")

    st.divider()

    # New conversation
    if st.button("➕ New Chat", use_container_width=True):

        st.session_state.messages = []
        st.session_state.conversation_id = None

        st.rerun()

    st.divider()

    # Previous conversations
    st.subheader("💬 Chat History")

    try:
        conversations = get_conversations(user_id)

    except Exception as error:
        st.error(f"Could not load chat history: {error}")
        conversations = []

    if conversations:

        for conversation in conversations:

            conversation_id = conversation["id"]

            col1, col2 = st.columns([5, 1])

            with col1:

                if st.button(
                    conversation["title"],
                    key=f"chat_{conversation_id}",
                    use_container_width=True
                ):

                    try:
                        loaded_messages = get_messages(
                            user_id,
                            conversation_id
                        )

                        st.session_state.conversation_id = conversation_id

                        st.session_state.messages = [
                            {
                                "role": message["role"],
                                "content": message["content"]
                            }
                            for message in loaded_messages
                        ]

                        st.rerun()

                    except Exception as error:
                        st.error(f"Could not load conversation: {error}")

            with col2:

                if st.button(
                    "🗑️",
                    key=f"delete_{conversation_id}"
                ):

                    try:
                        deleted = delete_conversation(
                            user_id,
                            conversation_id
                        )

                        if deleted:

                            if st.session_state.conversation_id == conversation_id:
                                st.session_state.conversation_id = None
                                st.session_state.messages = []

                            st.success("Conversation deleted.")
                            st.rerun()

                    except Exception as error:
                        st.error(f"Delete failed: {error}")

    else:
        st.info("No previous conversations yet.")

    st.divider()

    if st.button("🚪 Logout", use_container_width=True):
        logout_user()


# ==================================================
# 6. MAIN CHAT INTERFACE
# ==================================================

st.title("🍕 Food Delivery Order Lifecycle Explainer")

st.caption(
    f"Welcome, {user['username']}! "
    "Informational only • No order tracking • No delivery promises"
)


# ==================================================
# 7. DISPLAY CURRENT CONVERSATION
# ==================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.write(message["content"])


# ==================================================
# 8. CHAT INPUT
# ==================================================

user_input = st.chat_input(
    "Ask about the food delivery process..."
)


# ==================================================
# 9. PROCESS USER QUESTION
# ==================================================

if user_input:

    user_input = user_input.strip()

    if user_input:

        # Create a new conversation if required
        if st.session_state.conversation_id is None:

            try:

                conversation_title = user_input[:100]

                conversation_id = create_conversation(
                    user_id,
                    conversation_title
                )

                st.session_state.conversation_id = conversation_id

            except Exception as error:

                st.error(f"Could not create conversation: {error}")
                st.stop()

        conversation_id = st.session_state.conversation_id

        # Save user message to MySQL
        try:

            save_message(
                user_id,
                conversation_id,
                "user",
                user_input
            )

        except Exception as error:

            st.error(f"Could not save your message: {error}")
            st.stop()

        # Add user message to session
        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        with st.chat_message("user"):
            st.write(user_input)

        # Generate AI response
        with st.chat_message("assistant"):

            with st.spinner("VAMY is preparing your explanation..."):

                try:

                    context = rag_engine.retrieve(user_input)

                    reply = rag_engine.generate_answer(
                        user_input,
                        context
                    )

                except Exception as error:

                    print(f"Chatbot error: {error}")

                    reply = (
                        "Sorry, I encountered an error while "
                        "generating your answer. Please try again."
                    )

            st.write(reply)

        # Save assistant response to MySQL
        try:

            save_message(
                user_id,
                conversation_id,
                "assistant",
                reply
            )

        except Exception as error:

            st.error(f"Could not save chatbot response: {error}")

        # Update session state
        st.session_state.messages.append({
            "role": "assistant",
            "content": reply
        })

        # Refresh sidebar to show the new conversation
        st.rerun()
