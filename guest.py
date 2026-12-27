"""An isolated, disposable student database per guest session."""
from datetime import date, timedelta
import sqlite3

sqlite3.register_adapter(date, date.isoformat)
sqlite3.register_converter('DATE', lambda value: date.fromisoformat(value.decode()))


def create_workspace():
    db = sqlite3.connect(":memory:", check_same_thread=False, detect_types=sqlite3.PARSE_DECLTYPES)
    db.create_function("CURDATE", 0, lambda: date.today().isoformat())
    db.executescript("""
        PRAGMA foreign_keys=ON;
        CREATE TABLE Users(UserID INTEGER PRIMARY KEY, Name, Email, Role);
        INSERT INTO Users VALUES(1,'Alex Morgan','alex@example.com','Student');
        CREATE TABLE Courses(CourseID INTEGER PRIMARY KEY, UserID, CourseName, CourseCode);
        INSERT INTO Courses VALUES(1,1,'Data structures','CS 201'),(2,1,'Linear algebra','MA 102'),
                                  (3,1,'Interaction design','DS 210');
        CREATE TABLE Tasks(TaskID INTEGER PRIMARY KEY, CourseID REFERENCES Courses ON DELETE CASCADE,
            TaskName, DueDate DATE, Status, PrerequisiteTaskID REFERENCES Tasks ON DELETE SET NULL);
        CREATE TABLE StudySessions(SessionID INTEGER PRIMARY KEY, UserID,
            CourseID REFERENCES Courses ON DELETE CASCADE, TaskID REFERENCES Tasks ON DELETE SET NULL,
            SessionDate DATE, DurationMinutes);
        CREATE TABLE Goals(GoalID INTEGER PRIMARY KEY, UserID, GoalType, TargetValue, StartDate DATE,
            EndDate DATE, UNIQUE(UserID,GoalType,StartDate));
        CREATE TABLE WellnessLogs(UserID,LogDate DATE,StressLevel,Mood,SleepHours,UNIQUE(UserID,LogDate));
        CREATE TABLE Notifications(NotificationID INTEGER PRIMARY KEY,UserID,Message,CreatedAt DEFAULT CURRENT_TIMESTAMP);
        INSERT INTO Notifications(UserID, Message) VALUES(1,'Welcome to the demo. Try completing a task or setting a weekly goal.');
        CREATE TABLE CampusResources(ResourceName, ResourceType, ContactInfo);
        INSERT INTO CampusResources VALUES('Peer tutoring','Academic','Sample campus · Library, room 201'),
            ('Student support','Wellness','Sample campus · Student centre, room 12');
    """)
    today = date.today()
    monday = today - timedelta(days=today.weekday())
    db.execute("INSERT INTO Goals VALUES(1,1,'WeeklyStudyHours',12,?,?)", (monday, monday+timedelta(days=6)))
    for i, (course, title) in enumerate([(1,'Practice binary trees'), (2,'Finish problem set 4'),
                                         (3,'Sketch onboarding screens'), (1,'Review tree traversal')]):
        db.execute("INSERT INTO Tasks VALUES(NULL,?,?,?,'Pending',?)",
                   (course, title, today+timedelta(days=i), 1 if i == 3 else None))
    for i in range(27):
        day = today-timedelta(days=i)
        db.execute("INSERT INTO StudySessions VALUES(NULL,1,?,NULL,?,?)", (i%3+1, day, [95,45,110,65,85,35,60,80][i%8]))
        if i:
            db.execute("INSERT INTO WellnessLogs VALUES(1,?,?,?,?)", (day, [5,3,4,6,4,5,7,6,4,3,4][i%11], "Neutral", 7.5))
    db.commit()
    return db


def query(db, sql, params):
    sql = sql.replace("%s", "?").replace("ON DUPLICATE KEY UPDATE", "ON CONFLICT DO UPDATE SET")
    return db.execute(sql, params or ())


def unlocked(db, task_id):
    return db.execute("""SELECT 1 FROM Tasks t LEFT JOIN Tasks p ON p.TaskID=t.PrerequisiteTaskID
                        WHERE t.TaskID=? AND (p.TaskID IS NULL OR p.Status='Completed')""",
                      (task_id,)).fetchone() is not None
