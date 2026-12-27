from datetime import date, timedelta
from html import escape
import pandas as pd
from insights import study_charts, wellness_chart, duration
import streamlit as st
from db_connection import execute_query, call_function
from ui_styles import SCENE, navigate


def streak(dates, today):
    studied = set(dates)
    day = today if today in studied else today - timedelta(days=1)
    count = 0
    while day in studied:
        count += 1
        day -= timedelta(days=1)
    return count


def shortcut(label, icon, page, primary=False):
    st.button(label, icon=f":material/{icon}:", on_click=navigate, args=(page,),
              use_container_width=True, type="primary" if primary else "secondary")


def show():
    uid = st.session_state.user_id
    today = date.today()
    monday = today - timedelta(days=today.weekday())
    name = escape(st.session_state.user_name.strip().partition(" ")[0])
    dates = execute_query("SELECT DISTINCT SessionDate FROM StudySessions WHERE UserID=%s", (uid,), "all")
    days = streak(pd.to_datetime(dates.SessionDate).dt.date, today)
    study = execute_query("""SELECT c.CourseName, s.SessionDate, SUM(s.DurationMinutes) AS Minutes
        FROM StudySessions s JOIN Courses c ON c.CourseID=s.CourseID
        WHERE s.UserID=%s AND s.SessionDate BETWEEN %s AND %s GROUP BY c.CourseName, s.SessionDate""",
        (uid, today-timedelta(days=29), today), "all")
    study["Minutes"] = study.Minutes.astype(int)
    minutes = int(study.loc[study.SessionDate >= monday, "Minutes"].sum())
    hours = minutes / 60
    goal = execute_query("""SELECT TargetValue FROM Goals WHERE UserID=%s
        AND GoalType='WeeklyStudyHours' AND StartDate=%s""", (uid, monday), "one")
    logs = execute_query("""SELECT LogDate, StressLevel, SleepHours FROM WellnessLogs
        WHERE UserID=%s AND LogDate BETWEEN %s AND %s ORDER BY LogDate""",
                         (uid, today-timedelta(days=29), today), "all")
    recent = logs[logs.LogDate >= today-timedelta(days=6)]
    avg = recent.StressLevel.mean() if "guest_db" in st.session_state else call_function("fn_GetAverageStress", (uid, 6))
    tasks = execute_query("""SELECT t.TaskName, c.CourseName, t.DueDate FROM Tasks t
        JOIN Courses c ON c.CourseID=t.CourseID WHERE c.UserID=%s AND t.Status='Pending'
        ORDER BY t.DueDate IS NULL, t.DueDate, t.TaskID""", (uid,), "all")

    target = float(goal[0]) if goal else 0
    progress = min(hours / target * 100, 100) if target else 0
    goal_line = (f"Weekly goal &nbsp; <b>{duration(minutes)} of {target:g}h</b> &nbsp; · &nbsp; {progress:.0f}%"
                 if target else "Set a weekly goal in Planner to track your progress.")
    st.html(f"""<div class="hero">{SCENE}<div class="hero-copy">
        <div class="hero-date">{today:%A, %B %d}</div>
        <div class="greeting">Hello, {name}!</div>
        <div class="goal-text">{goal_line}</div>
        <div class="track" style="display:{'block' if target else 'none'}"><div style="width:{progress}%"></div></div>
        </div></div>""")
    if not target:
        st.button("Set your weekly goal", on_click=navigate, args=("Planner",))

    with st.container(key="stats"):
        for col, (title, value) in zip(st.columns(4), [
            (":material/schedule:  This week", duration(minutes)),
            (":material/task_alt:  Pending tasks", len(tasks)),
            (":material/local_fire_department:  Study streak", f"{days} day" + ("" if days == 1 else "s")),
            (":material/favorite:  Stress · 7 days", f"{avg:.1f} / 10" if not recent.empty else "—")
        ]):
            col.metric(title, value)

    study_charts(study, today)
    st.html('<div class="section-title">Your next steps</div>')
    left, right = st.columns([1.35, 1])
    with left.container(key="panel_tasks"):
        st.html('<div class="chart-name">Upcoming deadlines</div>')
        if tasks.empty:
            st.caption("You’re all caught up. Add a task to plan ahead.")
        for task in tasks.head(3).itertuples():
            label, style = "No date", "later"
            if pd.notna(task.DueDate):
                delta = (task.DueDate - today).days
                label = {0:"Today", 1:"Tomorrow"}.get(delta, task.DueDate.strftime("%b %d"))
                if delta < 0:
                    label = "Late · " + label
                style = "soon" if delta <= 0 else "later"
            st.html(f"""<div class="deadline"><div><b>{escape(task.TaskName)}</b>
                <div class="chart-meta">{escape(task.CourseName)}</div></div>
                <span class="{style}">{label}</span></div>""")
        shortcut("Manage tasks", "task_alt", "Tasks")
    with right.container(key="panel_actions"):
        st.html('<div class="chart-name">Quick actions</div>')
        shortcut("Log study time", "timer", "Study sessions", True)
        shortcut("Wellness check-in", "favorite_border", "Wellness")
        shortcut("Weekly planner", "calendar_month", "Planner")
        shortcut("Manage courses", "school", "Courses")
    wellness_chart(logs)
