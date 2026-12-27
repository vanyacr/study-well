![StudyWell — A study planner and wellness tracker](assets/studywell-banner.svg)

# StudyWell

Plan a week of coursework, see where your study time goes, and check in on sleep and stress alongside your deadlines. StudyWell brings these activities together in a Streamlit dashboard with an interactive tour for students and a separate campus directory editor for administrators.

**[Quick start](#quick-start)** · **[Student tour](#student-tour)** · **[MySQL setup](#mysql-setup)** · **[Database design](#database-design)** · **[Tests](#tests)**

## Quick start

Use Python 3.11 or later. Guest mode runs locally with sample data and needs no MySQL setup or sign-in.

```bash
git clone https://github.com/vanyacr/study-well.git
cd study-well
python -m venv .venv
```

Activate the environment with `.\.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` on macOS and Linux. Then run the following from the repository root.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit, usually [localhost:8501](http://localhost:8501), and select **Explore as guest**.

> [!TIP]
> Try completing **Practice binary trees** in **Tasks**. The dependent task **Review tree traversal** becomes available, and the pending count drops on **Overview**. Reloading the page or leaving the demo resets your sample data.

## Student tour

The seven-step tour opens the relevant page at each step. Use **Back** to revisit a step, **Skip tour** to go to the dashboard, or **Replay tour** in the sidebar to start over.

| Step | Page | What you can do |
| --- | --- | --- |
| 1 | Overview | Check your weekly goal, study streak, upcoming deadlines and recent stress average. |
| 2 | Courses | Add a course name and code to organize your work. |
| 3 | Tasks | Assign due dates, link prerequisites and filter your list by course or status. |
| 4 | Planner | Set a weekly target in hours and view tasks and study sessions on a calendar. |
| 5 | Study sessions | Record time by course, optionally link a task and review past sessions. |
| 6 | Wellness | Log mood, sleep and stress once per day. |
| 7 | Campus resources | Find campus contacts by category. Open Notifications for alerts or Profile to edit your name. |

### Reading the dashboard

- **Daily focus** highlights your busiest study day. Hover over a bar for the exact time.
- **Course split** shows hours, minutes and percentages for each course. Choose **7**, **14** or **30 days** to update both study charts.
- **Weekly goal** counts study time from Monday through today, independent of the chart range.
- **Wellness trends** switches between stress scores and hours of sleep for recorded check-ins over the last 30 days.

## MySQL setup

Use MySQL 8 for persistent student accounts, campus administration and database-triggered notifications. The guest workspace uses a separate in-memory SQLite database.

> [!WARNING]
> [master_setup.sql](master_setup.sql) is a demo initializer. It drops application tables, inserts sample accounts with plaintext passwords and sets the global `log_bin_trust_function_creators` option. Use only a fresh, isolated development instance. Do not run it against an existing installation or a shared server.

1. Open [master_setup.sql](master_setup.sql) in MySQL Workbench and execute the full script on the disposable instance. It creates `study_wellnessdb`, including tables, sample data, procedures, functions and triggers.
2. Copy [the example configuration](.streamlit/secrets.toml.example) to `.streamlit/secrets.toml`. Enter the host, username and password for your local MySQL account. The app needs access to the schema and permission to execute its routines. Keep the secrets file local.
3. Restart Streamlit and choose **Create an account** to register as a student. Existing administrator accounts can add, edit and remove campus resources.

New registrations use bcrypt. The login code also supports the original plaintext demo accounts. Replace the demo accounts and remove plaintext compatibility before using real student data.

## Database design

[View the ER diagram and schema (PDF)](ER_and_Schema.pdf) · [Read the current SQL definitions](master_setup.sql)

The original diagram covers the core data model. The current schema also includes `Goals`, with a unique key on user, goal type and week start.

| MySQL feature | How StudyWell uses it |
| --- | --- |
| `sp_RegisterUserWithSemester` | Creates a student and records the selected semester. |
| `fn_IsTaskUnlocked` | Checks whether a task's prerequisite is complete. |
| `sp_CompleteTask` and `trg_UnlockDependentTask` | Mark work complete and notify the student about a dependent task. |
| `fn_GetAverageStress` | Calculates the stress average shown on the dashboard. |
| `trg_CheckConsecutiveHighStress` | Creates a notification when each of the last three check-ins has a stress score of at least 8. |

### Code map

| Area | Source |
| --- | --- |
| App navigation, authentication and tour | [app.py](app.py) · [auth.py](auth.py) · [tour.py](tour.py) |
| Dashboard and Plotly charts | [student_dashboard.py](student_dashboard.py) · [insights.py](insights.py) |
| Calendar and planning | [planning_page.py](planning_page.py) · [tasks_page.py](tasks_page.py) · [study_sessions_page.py](study_sessions_page.py) |
| Database connections and guest data | [db_connection.py](db_connection.py) · [guest.py](guest.py) |
| Visual design | [ui_styles.py](ui_styles.py) · [workspace.css](workspace.css) · [sunset.svg](sunset.svg) · [desk.svg](desk.svg) |

## Tests

Run the test suite from the repository root with the virtual environment active.

```bash
python -m pip install pytest
python -m pytest -q
```

The tests cover streak calculations, password verification, chart controls, tour navigation, task completion and guest-session resets. They run without a MySQL server.

## Project credits

Built by **Vanya C R** and **Vaishnavi M** for Database Management System (UE23CS351A) at **PES University**, with guidance from **Prof. Nivedita Kasturi**.
