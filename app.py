import tour
import streamlit as st
import admin_dashboard, auth, courses_page, notifications_page, planning_page
import profile_page, resources_page, student_dashboard, study_sessions_page
import tasks_page, ui_styles, wellness_page
from utils import initialize_session_state, logout, is_admin, is_student

st.set_page_config(page_title="StudyWell", page_icon="📖", layout="wide")

PAGES = {
    "Overview": ("grid_view", student_dashboard),
    "Planner": ("calendar_month", planning_page),
    "Courses": ("school", courses_page),
    "Tasks": ("task_alt", tasks_page),
    "Study sessions": ("timer", study_sessions_page),
    "Wellness": ("favorite_border", wellness_page),
    "Campus resources": ("local_library", resources_page),
    "Notifications": ("notifications", notifications_page),
    "Profile": ("person", profile_page),
}


def main():
    initialize_session_state()
    ui_styles.apply()
    if not st.session_state.logged_in:
        auth.show_auth_page()
        return

    pages = {"Admin panel": ("settings", admin_dashboard)} if is_admin() else PAGES
    if not (is_admin() or is_student()):
        logout()
        return
    current = st.session_state.get("page", next(iter(pages)))
    with st.sidebar:
        st.html(ui_styles.LOGO)
        st.divider()
        for label, (icon, _) in pages.items():
            if label == "Campus resources":
                st.divider()
            st.button(label, icon=f":material/{icon}:", key="nav_" + icon,
                      type="primary" if current == label else "secondary",
                      use_container_width=True, on_click=ui_styles.navigate, args=(label,))
        st.divider()
        st.button("Replay tour", icon=":material/explore:", on_click=tour.visit,
                  args=(0,), width="stretch", key="replay")
        st.text(st.session_state.user_name)
        if "guest_db" in st.session_state:
            st.caption("Guest workspace · Changes disappear when you reload or leave.")
        if st.button("Leave demo" if "guest_db" in st.session_state else "Sign out",
                     icon=":material/logout:", use_container_width=True):
            logout()
    tour.show()
    pages[current][1].show()


if __name__ == "__main__":
    main()
