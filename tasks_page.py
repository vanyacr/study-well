import streamlit as st
from db_connection import execute_query, call_procedure, call_function
import pandas as pd


def show():
    st.title("My Tasks")
    st.markdown("Manage your academic to-do list, complete with dependencies and filters.")
    user_id = st.session_state['user_id']

    # --- Add New Task Form (in an expander for cleanliness) ---
    with st.expander("Add a New Task"):
        # This form logic remains the same
        with st.form("add_task_form", border=False):
            add_courses_df = execute_query("SELECT CourseID, CourseName FROM Courses WHERE UserID = %s", (user_id,), fetch="all")
            if add_courses_df.empty:
                st.warning("Please add a course first before adding tasks.")
            else:
                task_name = st.text_input("Task Name")
                due_date = st.date_input("Due Date")
                course_id = st.selectbox("Select Course", options=add_courses_df['CourseID'], format_func=lambda x: add_courses_df.loc[add_courses_df['CourseID'] == x, 'CourseName'].iloc[0], key="add_task_course")
                all_tasks_df_for_prereq = execute_query("SELECT TaskID, TaskName FROM Tasks t JOIN Courses c ON t.CourseID = c.CourseID WHERE c.UserID = %s", (user_id,), fetch="all")
                # Use None instead of pd.NA because Streamlit's widget comparators don't handle pd.NA boolean conversion
                prerequisite_id = st.selectbox(
                    "Prerequisite Task (optional)",
                    options=[None] + all_tasks_df_for_prereq['TaskID'].tolist(),
                    format_func=lambda x: "None" if x is None else all_tasks_df_for_prereq.loc[all_tasks_df_for_prereq['TaskID'] == x, 'TaskName'].iloc[0]
                )
                if st.form_submit_button("Add Task", type="primary"):
                    task_name = task_name.strip()
                    if not task_name:
                        st.error("Enter a task name.")
                        return
                    execute_query("INSERT INTO Tasks (CourseID, TaskName, DueDate, Status, PrerequisiteTaskID) VALUES (%s, %s, %s, 'Pending', %s)", (course_id, task_name, due_date, prerequisite_id)); st.success("Task added!"); st.rerun()

    st.markdown("---")

    # --- NEW: Task Filtering Section ---
    st.header("Your Task List")
    filter_courses_df = execute_query("SELECT CourseID, CourseName FROM Courses WHERE UserID = %s", (user_id,), fetch="all")

    col1, col2 = st.columns(2)
    with col1:
        # Create a list of course names for the filter, starting with 'All'
        course_options = {row['CourseID']: row['CourseName'] for _, row in filter_courses_df.iterrows()}
        course_filter = st.selectbox("Filter by Course", options=[0] + list(course_options.keys()), format_func=lambda x: "All Courses" if x == 0 else course_options[x])
    with col2:
        status_filter = st.selectbox("Filter by Status", options=["All", "Pending", "Completed"])

    # --- Dynamic Query Construction ---
    base_query = "SELECT t.TaskID, c.CourseName, t.TaskName, t.DueDate, t.Status FROM Tasks t JOIN Courses c ON t.CourseID = c.CourseID"
    where_clauses = ["c.UserID = %s"]
    params = [user_id]

    if course_filter != 0:
        where_clauses.append("t.CourseID = %s")
        params.append(course_filter)

    if status_filter != "All":
        where_clauses.append("t.Status = %s")
        params.append(status_filter)

    final_query = f"{base_query} WHERE {' AND '.join(where_clauses)} ORDER BY t.DueDate"
    tasks_df = execute_query(final_query, tuple(params), fetch="all")

    # --- Display Filtered Tasks (this logic remains mostly the same) ---
    if tasks_df is not None and not tasks_df.empty:
        for _, row in tasks_df.iterrows():
            is_unlocked = call_function('fn_IsTaskUnlocked', (row['TaskID'],))
            status_icon = "✅" if row['Status'] == 'Completed' else ("⏳" if is_unlocked else "🔒")
            with st.container(border=True):
                col1, col2 = st.columns([4, 1])
                with col1:
                    st.markdown(f"**{status_icon} {row['TaskName']}**")
                    st.caption(f"Course: {row['CourseName']} | Due: {row['DueDate'].strftime('%b %d, %Y')}")
                with col2:
                    if row['Status'] != 'Completed' and is_unlocked:
                        if st.button("Mark Complete", key=f"complete_{row['TaskID']}", use_container_width=True):
                            call_procedure('sp_CompleteTask', (user_id, row['TaskID'])); st.toast(f"Great job completing '{row['TaskName']}'! 🎉"); st.rerun()
    else:
        st.info("No tasks match your current filters. Try selecting 'All' to see all your tasks.")
