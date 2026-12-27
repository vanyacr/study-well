import streamlit as st
from db_connection import execute_query, call_procedure
from utils import hash_password, verify_password
from ui_styles import LOGO, ART


def switch_form():
    st.session_state.register = not st.session_state.get("register", False)


def show_auth_page():
    with st.container(key="welcome"):
        left, right = st.columns([1.08, 1], vertical_alignment="center")
        left.html(f"""<div class="intro">{LOGO}
            <div class="headline">Study smarter.<br><span>Feel better.</span></div>
            <p>Plan your week, track your study time and<br>make room for your wellbeing.</p></div>{ART}""")
        with right.container(key="access"):
            if st.session_state.get("register"):
                st.title("Create an account", anchor=False)
                register()
                st.button("Already have an account? Sign in", type="tertiary",
                          on_click=switch_form, use_container_width=True)
            else:
                st.html('<h1>Welcome back</h1><div class="muted">Sign in to your StudyWell workspace.</div>')
                if st.session_state.pop("created", False):
                    st.success("Your account is ready. Sign in to get started.")
                with st.form("login_form", border=False):
                    email = st.text_input("Email address", placeholder="you@example.com", autocomplete="email")
                    password = st.text_input("Password", type="password", placeholder="Enter your password",
                                             autocomplete="current-password")
                    if st.form_submit_button("Sign in", type="primary", use_container_width=True):
                        handle_login(email.strip(), password)
                st.button("New to StudyWell? Create an account", type="tertiary",
                          on_click=switch_form, use_container_width=True)
                st.html('<div class="divider">or</div>')
                if st.button("Explore as guest", icon=":material/explore:", use_container_width=True):
                    from guest import create_workspace
                    st.session_state.update(guest_db=create_workspace(), logged_in=True, tour_step=0, page="Overview",
                                            user_id=1, user_name="Alex Morgan", user_role="Student")
                    st.rerun()


def register():
    semesters = execute_query("SELECT SemesterID, SemesterName FROM Semesters ORDER BY StartDate DESC", fetch="all")
    if semesters is None or semesters.empty:
        st.warning("Registration needs an available semester. You can still explore as a guest from sign-in.")
        return
    options = dict(zip(semesters.SemesterID, semesters.SemesterName))
    with st.form("register_form", border=False):
        name = st.text_input("Full name", autocomplete="name").strip()
        email = st.text_input("Email address", autocomplete="email").strip()
        semester = st.selectbox("Current semester", list(options), format_func=options.get)
        password = st.text_input("Password", type="password", autocomplete="new-password")
        confirm = st.text_input("Confirm password", type="password", autocomplete="new-password")
        if st.form_submit_button("Create student account", type="primary", use_container_width=True):
            if not name or not password or "@" not in email:
                st.error("Enter a name, email address and password.")
            elif password != confirm:
                st.error("Passwords do not match.")
            elif len(password.encode()) > 72:
                st.error("Choose a password of at most 72 bytes.")
            elif execute_query("SELECT UserID FROM Users WHERE Email = %s", (email,), fetch="one"):
                st.error("An account with this email already exists.")
            else:
                args = (name, email, hash_password(password), "Student", semester, 0)
                result = call_procedure("sp_RegisterUserWithSemester", args)
                if result and result[5]:
                    st.session_state.update(created=True, register=False)
                    st.rerun()
                else:
                    st.error("Could not create your account. Please try again.")


def handle_login(email, password):
    if not email or not password:
        st.error("Enter both your email and password.")
        return
    user = execute_query("SELECT UserID, Name, Password, Role FROM Users WHERE Email = %s", (email,), fetch="one")
    if user and verify_password(password, user[2]):
        st.session_state.update(logged_in=True, tour_step=0, page="Admin panel" if user[3] == "Admin" else "Overview", user_id=user[0], user_name=user[1], user_role=user[3])
        st.rerun()
    st.error("Could not sign in. Check your email and password.")
