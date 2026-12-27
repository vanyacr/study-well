import streamlit as st
from streamlit_calendar import calendar
from db_connection import execute_query
import pandas as pd
from datetime import datetime, date

def show():
    st.title("Planning Center")
    st.markdown("Set your weekly goals and visualize your schedule.")
    user_id = st.session_state['user_id']

    # --- Section 1: Goal Setting ---
    with st.container(border=True):
        st.subheader("My Weekly Study Goal")

        today = date.today()
        start_of_week = today - pd.to_timedelta(today.weekday(), unit='D')
        end_of_week = start_of_week + pd.to_timedelta(6, unit='D')

        goal_query = "SELECT GoalID, TargetValue FROM Goals WHERE UserID = %s AND GoalType = 'WeeklyStudyHours' AND StartDate = %s"
        current_goal = execute_query(goal_query, (user_id, start_of_week), fetch="one")

        if current_goal:
            goal_id, target_hours_decimal = current_goal
            target_hours = float(target_hours_decimal)

            study_hours_query = "SELECT SUM(DurationMinutes) / 60.0 FROM StudySessions WHERE UserID = %s AND SessionDate BETWEEN %s AND %s"
            result = execute_query(study_hours_query, (user_id, start_of_week, end_of_week), fetch="one")

            current_hours_decimal = result[0] if result and result[0] else 0.0
            current_hours = float(current_hours_decimal)

            st.markdown(f"Your goal is to study **{target_hours:.1f} hours** this week.")

            progress_value = min(current_hours / target_hours, 1.0) if target_hours > 0 else 0

            # --- THE DEFINITIVE FIX ---
            # We explicitly cast the final calculated value to a float right before passing it to st.progress().
            # This guarantees that Streamlit receives the correct data type.
            st.progress(float(progress_value), text=f"{current_hours:.1f} / {target_hours:.1f} hours completed")

            if st.button("Edit Goal"):
                st.session_state['editing_goal'] = True
                st.rerun()
        else:
            st.info("You haven't set a study goal for this week yet.")
            if st.button("Set Weekly Goal"):
                st.session_state['editing_goal'] = True
                st.rerun()

        if st.session_state.get('editing_goal'):
            with st.form("goal_form"):
                initial_value = float(current_goal[1]) if current_goal else 10.0
                new_target = st.number_input("Set new weekly study hours goal", min_value=1.0, max_value=50.0, value=initial_value, step=0.5)

                if st.form_submit_button("Save Goal", type="primary"):
                    upsert_query = """
                        INSERT INTO Goals (UserID, GoalType, TargetValue, StartDate, EndDate)
                        VALUES (%s, 'WeeklyStudyHours', %s, %s, %s)
                        ON DUPLICATE KEY UPDATE TargetValue = %s
                    """
                    execute_query(upsert_query, (user_id, new_target, start_of_week, end_of_week, new_target))
                    st.success("Your goal has been set!")
                    st.session_state['editing_goal'] = False
                    st.rerun()

    # --- Section 2: Calendar View (No changes needed here) ---
    st.markdown("---")
    st.header("Your Calendar")

    tasks_df = execute_query("SELECT TaskName, DueDate FROM Tasks t JOIN Courses c ON t.CourseID=c.CourseID WHERE c.UserID = %s", (user_id,), fetch="all")
    sessions_df = execute_query("SELECT c.CourseName, s.SessionDate, s.DurationMinutes FROM StudySessions s JOIN Courses c ON s.CourseID=c.CourseID WHERE s.UserID = %s", (user_id,), fetch="all")

    calendar_events = []
    if tasks_df is not None:
        for _, row in tasks_df.iterrows():
            calendar_events.append({"title": f"🎯 DUE: {row['TaskName']}", "start": row['DueDate'].strftime("%Y-%m-%d"), "color": "#c65348"})
    if sessions_df is not None:
        for _, row in sessions_df.iterrows():
            calendar_events.append({"title": f"⏱️ Studied {row['CourseName']} ({row['DurationMinutes']} min)", "start": row['SessionDate'].strftime("%Y-%m-%d"), "color": "#6047ce"})

    calendar_options = {"headerToolbar": {"left": "prev,next today", "center": "title", "right": "dayGridMonth,timeGridWeek,listWeek"}, "initialView": "dayGridMonth"}
    calendar(events=calendar_events, options=calendar_options, key="planning_calendar")
