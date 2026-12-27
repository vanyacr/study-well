import bcrypt
import streamlit as st


def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(plain_password, stored_password):
    if stored_password.startswith(("$2a$", "$2b$", "$2y$")):
        try:
            return len(plain_password.encode()) <= 72 and bcrypt.checkpw(
                plain_password.encode(), stored_password.encode())
        except ValueError:
            return False
    # Existing accounts in master_setup.sql use plaintext demo passwords.
    return plain_password == stored_password


def initialize_session_state():
    st.session_state.setdefault("logged_in", False)
    for key in ("user_id", "user_name", "user_role"):
        st.session_state.setdefault(key, None)


def logout():
    if "guest_db" in st.session_state:
        st.session_state.guest_db.close()
    if "mysql_db" in st.session_state:
        st.session_state.mysql_db.close()
    st.session_state.clear()
    st.rerun()


def is_admin():
    return st.session_state.get("user_role") == "Admin"


def is_student():
    return st.session_state.get("user_role") == "Student"
