"""A walkthrough of the live workspace. Following a step never writes data."""
from html import escape
import streamlit as st

STUDENT = [
    ("Overview", "Welcome to StudyWell", "See your weekly goal, study patterns and deadlines here. Select Next to visit each tool, or choose a page in the sidebar to explore on your own."),
    ("Courses", "Start with a course", "Enter a course name and code under Add a New Course. Courses connect your tasks and study sessions. Select Add Course to save."),
    ("Tasks", "Give your work a deadline", "Open Add a New Task, choose a course and set a due date. Pick a prerequisite if another task needs to come first. Use Mark Complete when you finish."),
    ("Planner", "Plan your week", "Select Set Weekly Goal or Edit Goal, enter your target hours and save. The calendar below brings deadlines and logged sessions together."),
    ("Study sessions", "Make your time count", "Choose a course, add a date and duration, then select Log Session. Your weekly progress updates automatically. Open History to review past sessions."),
    ("Wellness", "Check in with yourself", "Log your stress, mood and sleep once a day. Review recent entries here and compare stress with study time on Overview."),
    ("Campus resources", "Find support on campus", "Choose a category to see campus contacts. Check Notifications for alerts and Profile to edit your name. You can replay this tour from the sidebar."),
]
ADMIN = [
    ("Admin panel", "Welcome to StudyWell", "Review the campus directory here. In Add Resource, choose a category and enter the contact students should see."),
    ("Admin panel", "Keep the directory current", "Use Edit Resource to update a listing. Check the selected name carefully before using Delete Resource. Replay this tour from the sidebar anytime."),
]


def steps():
    return ADMIN if st.session_state.user_role == "Admin" else STUDENT


def visit(index):
    pages = steps()
    st.session_state.tour_step = index if index < len(pages) else None
    st.session_state.page = pages[index % len(pages)][0]


def show():
    index = st.session_state.get("tour_step")
    if index is None:
        return
    pages = steps()
    page, title, body = pages[index]
    last = index == len(pages) - 1
    with st.container(key="tour"):
        details, controls = st.columns([2.9, 1], vertical_alignment="center")
        dots = "".join(f'<i class="{"seen" if n <= index else ""}"></i>' for n in range(len(pages)))
        details.html(f"""<div class="guide-label">QUICK TOUR &nbsp; {index+1} / {len(pages)}
            <span>{dots}</span> {escape(page)}</div>
            <div class="guide-title">{title}</div><div class="guide-copy">{body}</div>""")
        with controls:
            st.button("Finish tour" if last else f"Next · {pages[index+1][0]}",
                      type="primary", width="stretch", key="tour_next",
                      on_click=visit, args=(index+1,))
            with st.container(horizontal=True, horizontal_alignment="center", gap="small"):
                if index:
                    st.button("Back", type="tertiary", on_click=visit, args=(index-1,))
                st.button("Skip tour", type="tertiary", on_click=visit, args=(len(pages),))
