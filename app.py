import json
import random
from datetime import date, datetime, time, timedelta
from pathlib import Path

import streamlit as st

APP_DIR = Path(__file__).parent
DATA_FILE = APP_DIR / "student_data.json"

st.set_page_config(
    page_title="SmartStudy AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .main { background-color: #f7f9fc; }
    .block-container { padding-top: 2rem; padding-bottom: 2rem; }
    .hero {
        padding: 1.4rem 1.6rem;
        border-radius: 18px;
        background: linear-gradient(115deg, #173b70, #3478c9);
        color: white;
        margin-bottom: 1rem;
    }
    .hero h1 { color: white; margin-bottom: .25rem; }
    .hero p { color: #e8f1ff; margin-bottom: 0; }
    .small-note { color: #65758b; font-size: .9rem; }
</style>
""", unsafe_allow_html=True)


def load_data():
    default = {"tasks": [], "study_sessions": []}
    if DATA_FILE.exists():
        try:
            with DATA_FILE.open("r", encoding="utf-8") as file:
                saved = json.load(file)
            if isinstance(saved, dict):
                default["tasks"] = saved.get("tasks", [])
                default["study_sessions"] = saved.get("study_sessions", [])
        except (json.JSONDecodeError, OSError):
            pass
    return default


def save_data():
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(st.session_state.data, file, indent=2, ensure_ascii=False)


if "data" not in st.session_state:
    st.session_state.data = load_data()

data = st.session_state.data

st.sidebar.title("🎓 SmartStudy AI")
st.sidebar.caption("Your simple student companion")
page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Study Planner", "Task Manager", "Quiz Generator", "AI Study Advisor"],
)
st.sidebar.divider()
st.sidebar.caption("Your tasks and study sessions are saved locally on this computer.")

st.markdown("""
<div class="hero">
    <h1>🎓 SmartStudy AI</h1>
    <p>Plan smarter, learn consistently, and keep track of your progress.</p>
</div>
""", unsafe_allow_html=True)


def completed_count():
    return sum(1 for task in data["tasks"] if task.get("completed", False))


def render_dashboard():
    st.subheader("Your learning dashboard")
    total = len(data["tasks"])
    done = completed_count()
    pending = total - done
    percentage = int(done / total * 100) if total else 0
    study_minutes = sum(
        int(item.get("minutes", 0)) for item in data["study_sessions"]
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total tasks", total)
    c2.metric("Completed", done)
    c3.metric("Pending", pending)
    c4.metric("Study time", f"{study_minutes // 60}h {study_minutes % 60}m")

    st.write("### Overall task progress")
    st.progress(percentage / 100)
    st.caption(f"{percentage}% of your tasks completed.")

    st.write("### Upcoming tasks")
    pending_tasks = [t for t in data["tasks"] if not t.get("completed", False)]
    pending_tasks.sort(key=lambda t: t.get("due_date", "9999-12-31"))
    if pending_tasks:
        for task in pending_tasks[:5]:
            st.write(
                f"• **{task['title']}** — {task['subject']} "
                f"(Due: {task.get('due_date', 'Not set')})"
            )
    else:
        st.info("No pending tasks. Add an assignment in Task Manager.")

    st.write("### Quick study tip")
    tips = [
        "Try studying for 25 minutes, then take a 5-minute break.",
        "Revise today's topics briefly before going to sleep.",
        "Start with the most difficult task while your concentration is fresh.",
        "After reading a topic, explain it in your own words.",
        "Keep your phone away during focused study sessions.",
    ]
    st.success(random.choice(tips))


def render_planner():
    st.subheader("📅 Create your study timetable")
    st.write("Enter your available time and subjects. The planner divides your time equally.")
    with st.form("planner_form"):
        selected_day = st.date_input("Study date", value=date.today())
        subjects_text = st.text_area(
            "Subjects (write one subject per line)",
            placeholder="DBMS\nPython\nMathematics",
        )
        start_time = st.time_input("Start time", value=time(17, 0))
        total_hours = st.number_input("Available study hours", min_value=1, max_value=12, value=3)
        break_minutes = st.number_input("Break between subjects (minutes)", min_value=0, max_value=30, value=10)
        submitted = st.form_submit_button("Generate timetable", type="primary")

    if submitted:
        subjects = [s.strip() for s in subjects_text.splitlines() if s.strip()]
        if not subjects:
            st.warning("Please enter at least one subject.")
            return
        total_minutes = int(total_hours * 60)
        session_minutes = total_minutes // len(subjects)
        if session_minutes < 5:
            st.warning("Add more study hours or enter fewer subjects.")
            return

        current = datetime.combine(selected_day, start_time)
        st.write("### Your study timetable")
        for index, subject in enumerate(subjects):
            end = current + timedelta(minutes=session_minutes)
            st.write(
                f"**{index + 1}. {subject}**  "
                f"— {current.strftime('%I:%M %p')} to {end.strftime('%I:%M %p')} "
                f"({session_minutes} minutes)"
            )
            current = end
            if index < len(subjects) - 1 and break_minutes:
                st.caption(f"☕ Break: {break_minutes} minutes")
                current += timedelta(minutes=int(break_minutes))
        st.success("Your timetable is ready. Follow one session at a time!")


def render_tasks():
    st.subheader("📝 Assignment and task manager")
    with st.form("task_form", clear_on_submit=True):
        title = st.text_input("Task or assignment name")
        subject = st.text_input("Subject")
        due_date = st.date_input("Due date", value=date.today())
        priority = st.selectbox("Priority", ["High", "Medium", "Low"])
        add = st.form_submit_button("Add task", type="primary")

    if add:
        if not title.strip() or not subject.strip():
            st.warning("Please enter both a task name and subject.")
        else:
            data["tasks"].append({
                "id": datetime.now().strftime("%Y%m%d%H%M%S%f"),
                "title": title.strip(),
                "subject": subject.strip(),
                "due_date": due_date.isoformat(),
                "priority": priority,
                "completed": False,
            })
            save_data()
            st.success("Task added successfully.")
            st.rerun()

    st.divider()
    st.write("### Your tasks")
    if not data["tasks"]:
        st.info("You have not added any tasks yet.")
        return

    for task in list(data["tasks"]):
        with st.container(border=True):
            left, middle, right = st.columns([5, 2, 1])
            label = f"~~{task['title']}~~" if task.get("completed") else f"**{task['title']}**"
            left.markdown(label)
            left.caption(
                f"{task['subject']} · Due {task.get('due_date', 'Not set')} · "
                f"{task.get('priority', 'Medium')} priority"
            )
            new_status = middle.checkbox(
                "Completed",
                value=task.get("completed", False),
                key=f"done_{task['id']}",
            )
            if new_status != task.get("completed", False):
                task["completed"] = new_status
                save_data()
                st.rerun()
            if right.button("🗑️", key=f"delete_{task['id']}", help="Delete this task"):
                data["tasks"] = [t for t in data["tasks"] if t["id"] != task["id"]]
                save_data()
                st.rerun()


QUIZ_BANK = {
    "DBMS": [
        ("What does DBMS stand for?", ["Database Management System", "Data Backup Main Server", "Digital Base Memory System", "Database Machine Setup"], 0),
        ("Which SQL command is used to retrieve data?", ["INSERT", "SELECT", "UPDATE", "DELETE"], 1),
        ("Which key uniquely identifies a row in a table?", ["Foreign key", "Candidate value", "Primary key", "Duplicate key"], 2),
    ],
    "Python": [
        ("Which keyword defines a function in Python?", ["func", "define", "def", "function"], 2),
        ("Which data type stores True or False?", ["str", "bool", "list", "int"], 1),
        ("Which symbol is used for comments on a single line?", ["//", "<!--", "#", "**"], 2),
    ],
    "Artificial Intelligence": [
        ("What is the main goal of Artificial Intelligence?", ["Only store files", "Enable machines to perform tasks requiring intelligence", "Replace databases", "Increase screen brightness"], 1),
        ("Which is an example of machine learning?", ["A fixed calculator operation", "A system learning patterns from data", "A text file", "A keyboard shortcut"], 1),
        ("What is training data used for?", ["Teaching a model patterns", "Charging a computer", "Formatting a disk", "Creating folders"], 0),
    ],
    "Computer Networks": [
        ("What does LAN stand for?", ["Large Access Node", "Local Area Network", "Linked Application Number", "Long Area Name"], 1),
        ("Which device forwards packets between networks?", ["Router", "Keyboard", "Monitor", "Scanner"], 0),
        ("What does IP stand for?", ["Internet Protocol", "Internal Program", "Input Process", "Integrated Port"], 0),
    ],
}


def render_quiz():
    st.subheader("🧠 Practice quiz")
    subject = st.selectbox("Choose a subject", list(QUIZ_BANK.keys()))
    questions = QUIZ_BANK[subject]
    if st.button("Start / reset quiz", type="primary"):
        st.session_state.quiz_subject = subject
        st.session_state.quiz_order = random.sample(range(len(questions)), len(questions))
        st.session_state.quiz_submitted = False
        st.session_state.quiz_answers = {}
    if st.session_state.get("quiz_subject") != subject:
        st.info("Choose a subject and click **Start / reset quiz**.")
        return
    order = st.session_state.get("quiz_order", list(range(len(questions))))
    st.write(f"Answer these {len(order)} questions.")
    for display_index, question_index in enumerate(order):
        question, options, correct = questions[question_index]
        answer = st.radio(
            f"{display_index + 1}. {question}",
            options,
            index=None,
            key=f"quiz_{subject}_{question_index}",
            disabled=st.session_state.get("quiz_submitted", False),
        )
        st.session_state.quiz_answers[question_index] = answer

    if not st.session_state.get("quiz_submitted", False):
        if st.button("Submit answers", type="primary"):
            st.session_state.quiz_submitted = True
            st.rerun()
    else:
        score = 0
        for question_index in order:
            question, options, correct = questions[question_index]
            selected = st.session_state.quiz_answers.get(question_index)
            if selected == options[correct]:
                score += 1
        st.success(f"Your score: {score} / {len(order)}")
        for question_index in order:
            question, options, correct = questions[question_index]
            selected = st.session_state.quiz_answers.get(question_index)
            if selected == options[correct]:
                st.write(f"✅ {question}")
            else:
                st.write(f"❌ {question} — Correct answer: **{options[correct]}**")


def render_advisor():
    st.subheader("🤖 AI Study Advisor")
    st.write("Answer these questions to receive a simple study recommendation.")
    subject = st.text_input("Which subject do you need to study?")
    confidence = st.select_slider(
        "How confident are you in this subject?",
        options=["Very low", "Low", "Average", "Good", "Very good"],
        value="Average",
    )
    hours = st.number_input("How many hours can you study today?", min_value=0.5, max_value=12.0, value=2.0, step=0.5)
    deadline = st.selectbox("When is your exam or deadline?", ["Tomorrow", "Within 3 days", "Within a week", "More than a week"])
    if st.button("Get my study recommendation", type="primary"):
        if not subject.strip():
            st.warning("Please enter a subject.")
            return

        st.write("### Your recommendation")
        if confidence in ["Very low", "Low"]:
            st.warning(f"Start with the basics of **{subject}**. Read one small topic, then solve 3–5 easy questions.")
        elif confidence == "Average":
            st.info(f"Revise the important concepts in **{subject}**, then practise questions without looking at your notes.")
        else:
            st.success(f"You have a good foundation in **{subject}**. Focus on problem-solving, mock questions and revision.")

        if deadline in ["Tomorrow", "Within 3 days"]:
            st.write("📌 Since your deadline is close, prioritize important topics and practise questions. Avoid starting too many new topics.")
        else:
            st.write("📌 Divide the syllabus into small daily goals and revise each topic after studying it.")

        focus = max(15, min(50, int(hours * 60 / 3)))
        st.write(f"Suggested plan for today: **{focus} minutes** focused study, a 5-minute break, then repeat.")
        st.caption("This recommendation is generated using simple rule-based logic from your answers.")


if page == "Dashboard":
    render_dashboard()
elif page == "Study Planner":
    render_planner()
elif page == "Task Manager":
    render_tasks()
elif page == "Quiz Generator":
    render_quiz()
elif page == "AI Study Advisor":
    render_advisor()

st.divider()
st.caption("SmartStudy AI · Beginner Python project · Data is stored locally in student_data.json")
