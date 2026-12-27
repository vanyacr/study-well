from datetime import date, timedelta
from streamlit.testing.v1 import AppTest
from student_dashboard import streak
from utils import hash_password, verify_password


def test_streak():
    today = date.today()
    yesterday = today - timedelta(days=1)
    assert streak([today, yesterday], today) == 2
    assert streak([yesterday], today) == 1
    assert streak([yesterday - timedelta(days=1)], today) == 0


def test_passwords():
    password = hash_password("example")
    assert verify_password("example", password)
    assert not verify_password("mistake", password)
    assert verify_password("legacy", "legacy")


def test_guest():
    app = AppTest.from_file("app.py", default_timeout=20).run()

    def click(label):
        next(b for b in app.button if b.label == label).click().run()
        assert not app.exception and not app.error, label

    click("Explore as guest")
    assert app.metric[1].value == "4"
    app.radio[0].set_value(30).run()
    app.radio[1].set_value("Sleep").run()
    assert len(app.get("plotly_chart")) == 3
    click("Next · Courses")
    click("Back")
    click("Skip tour")
    assert app.session_state.tour_step is None
    click("Replay tour")
    for page in ("Courses","Tasks","Planner","Study sessions","Wellness","Campus resources"):
        click("Next · " + page)
        assert app.session_state.page == page
    click("Finish tour")
    assert app.session_state.page == "Overview"
    click("Manage tasks")
    click("Mark Complete")
    click("Overview")
    assert app.metric[1].value == "3"
    for page in ("Planner", "Courses", "Study sessions", "Wellness", "Campus resources",
                 "Notifications", "Profile"):
        click(page)
    click("Leave demo")
    click("Explore as guest")
    assert app.metric[1].value == "4"
