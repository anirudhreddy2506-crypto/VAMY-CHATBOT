
import streamlit as st

from database.users import register_user, login_user


def show_authentication():

    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if st.session_state.authenticated:
        return True

    st.title("VAMY Chatbot")
    st.subheader("Welcome! Please login or create an account.")

    login_tab, register_tab = st.tabs(["Login", "Register"])

    # ---------------- LOGIN ----------------

    with login_tab:

        st.subheader("Login")

        email = st.text_input(
            "Email address",
            key="login_email"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login", use_container_width=True):

            if not email or not password:
                st.warning("Please enter email and password.")

            else:
                try:
                    user = login_user(email.strip(), password)

                    if user:
                        st.session_state.authenticated = True
                        st.session_state.user = user

                        st.success("Login successful!")
                        st.rerun()

                    else:
                        st.error("Invalid email or password.")

                except Exception as error:
                    st.error(f"Login failed: {error}")

    # ---------------- REGISTRATION ----------------

    with register_tab:

        st.subheader("Create Account")

        username = st.text_input(
            "Username",
            key="register_username"
        )

        email = st.text_input(
            "Email address",
            key="register_email"
        )

        password = st.text_input(
            "Create password",
            type="password",
            key="register_password"
        )

        confirm_password = st.text_input(
            "Confirm password",
            type="password",
            key="confirm_password"
        )

        if st.button("Register", use_container_width=True):

            username = username.strip()
            email = email.strip().lower()

            if not username or not email or not password:
                st.warning("Please fill in all fields.")

            elif password != confirm_password:
                st.error("Passwords do not match.")

            elif len(password) < 8:
                st.error("Password must contain at least 8 characters.")

            else:
                try:
                    success, message = register_user(
                        username,
                        email,
                        password
                    )

                    if success:
                        st.success(message)
                        st.info("You can now log in.")

                    else:
                        st.warning(message)

                except Exception as error:
                    st.error(f"Registration failed: {error}")

    return False


def logout_user():

    st.session_state.authenticated = False
    st.session_state.user = None

    # Clear chat-specific session data
    for key in ["messages", "conversation_id"]:
        st.session_state.pop(key, None)

    st.rerun()
