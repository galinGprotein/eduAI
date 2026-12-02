import streamlit as st
import pandas as pd
from datetime import date

from database import (
    init_db,
    add_student, get_students, update_student, delete_student,
    add_lesson, get_lessons, update_lesson, delete_lesson,
    add_grade, get_grades, delete_grade,
    get_dashboard_stats
)
from ai import ask_gemini

# ==========================================
# CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="EduAI",
    page_icon="🎓",
    layout="wide"
)

init_db()

# ==========================================
# DARK THEME
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: Inter, sans-serif;
}

.stApp {
    background-color: #080d0a;
    color: #e0ffe8;
}

[data-testid="stSidebar"] {
    background-color: #101a13;
    border-right: 1px solid #244531;
}

[data-testid="stMetric"] {
    background: #101d15;
    border: 1px solid #244531;
    padding: 18px;
    border-radius: 14px;
}

[data-testid="stMetricValue"] {
    color: #00ff66;
}

.hero {
    background: linear-gradient(120deg, #10251a, #142b1d);
    padding: 25px;
    border-radius: 15px;
    border: 1px solid #28543a;
    margin-bottom: 25px;
}

.hero h1 {
    color: #00ff66;
}

.hero p {
    color: #a9c5b1;
}

.stButton button {
    border-radius: 9px;
}

</style>
""", unsafe_allow_html=True)


def header(title, subtitle):
    st.markdown(
        f"""
        <div class="hero">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def student_name(student):
    return (
        f"{student['first_name']} "
        f"{student['last_name']} - "
        f"{student['class_name']}"
    )


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("# 🎓 EduAI")
    st.caption("SCHOOL MANAGEMENT SYSTEM")

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Начало",
            "Ученици",
            "Оценки",
            "Уроци",
            "AI Chatbot"
        ]
    )

    st.divider()

    st.caption("EduAI Version 1.0")
    st.caption("Teacher Dashboard")


# ==========================================
# DASHBOARD
# ==========================================

if page == "Начало":

    header(
        "Добре дошли в EduAI",
        "Вашата интелигентна платформа за управление на образованието."
    )

    stats = get_dashboard_stats()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Ученици", stats["students"])
    c2.metric("Уроци", stats["lessons"])
    c3.metric("Оценки", stats["grades"])

    average = stats["average"]

    c4.metric(
        "Среден успех",
        f"{average:.2f}" if average is not None else "—"
    )

    st.divider()

    st.subheader("Бързи действия")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### 👥 Ученици")
        st.write("Управлявайте ученическите профили.")

    with col2:
        st.markdown("### 📚 Уроци")
        st.write("Добавяйте и редактирайте учебни материали.")

    with col3:
        st.markdown("### 🤖 AI Chatbot")
        st.write("Използвайте Gemini като образователен помощник.")


# ==========================================
# STUDENTS
# ==========================================

elif page == "Ученици":

    header(
        "Управление на ученици",
        "Добавяне, редактиране и изтриване на ученици."
    )

    with st.expander("➕ Добави ученик", expanded=True):

        with st.form("student_form"):

            col1, col2, col3 = st.columns(3)

            first = col1.text_input("Име")
            last = col2.text_input("Фамилия")
            class_name = col3.text_input("Клас")

            email = st.text_input("Имейл")

            submitted = st.form_submit_button(
                "Добави ученик",
                type="primary"
            )

            if submitted:

                if first.strip() and last.strip() and class_name.strip():

                    add_student(
                        first.strip(),
                        last.strip(),
                        class_name.strip(),
                        email.strip()
                    )

                    st.success("Ученикът е добавен!")
                    st.rerun()

                else:
                    st.error("Попълнете всички задължителни полета.")

    students = get_students()

    if students:

        st.subheader("Списък с ученици")

        df = pd.DataFrame(students)

        st.dataframe(
            df[
                [
                    "id",
                    "first_name",
                    "last_name",
                    "class_name",
                    "email"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("Редактиране на ученик")

        selected_id = st.selectbox(
            "Изберете ученик",
            [s["id"] for s in students],
            format_func=lambda sid: student_name(
                next(s for s in students if s["id"] == sid)
            )
        )

        selected = next(
            s for s in students if s["id"] == selected_id
        )

        with st.form("edit_student"):

            first = st.text_input(
                "Име",
                value=selected["first_name"]
            )

            last = st.text_input(
                "Фамилия",
                value=selected["last_name"]
            )

            class_name = st.text_input(
                "Клас",
                value=selected["class_name"]
            )

            email = st.text_input(
                "Имейл",
                value=selected["email"] or ""
            )

            if st.form_submit_button("Запази промените"):

                if first.strip() and last.strip() and class_name.strip():

                    update_student(
                        selected_id,
                        first.strip(),
                        last.strip(),
                        class_name.strip(),
                        email.strip()
                    )

                    st.success("Промените са запазени!")
                    st.rerun()

                else:
                    st.error("Попълнете задължителните полета.")

        if st.button("🗑️ Изтрий ученик"):

            delete_student(selected_id)

            st.success("Ученикът е изтрит!")
            st.rerun()

    else:
        st.info("Все още няма добавени ученици.")


# ==========================================
# GRADES
# ==========================================

elif page == "Оценки":

    header(
        "Електронен дневник",
        "Управление на ученическите оценки."
    )

    students = get_students()

    if not students:

        st.warning("Първо добавете ученици!")

    else:

        with st.expander("➕ Добави оценка", expanded=True):

            with st.form("grade_form"):

                student_id = st.selectbox(
                    "Ученик",
                    [s["id"] for s in students],
                    format_func=lambda sid: student_name(
                        next(s for s in students if s["id"] == sid)
                    )
                )

                col1, col2 = st.columns(2)

                subject = col1.text_input("Предмет")

                grade = col2.selectbox(
                    "Оценка",
                    [2, 3, 4, 5, 6],
                    index=3
                )

                grade_date = st.date_input(
                    "Дата",
                    value=date.today()
                )

                description = st.text_input(
                    "Описание"
                )

                if st.form_submit_button(
                    "Запиши оценка",
                    type="primary"
                ):

                    if subject.strip():

                        add_grade(
                            student_id,
                            subject.strip(),
                            grade,
                            grade_date.isoformat(),
                            description.strip()
                        )

                        st.success("Оценката е записана!")
                        st.rerun()

                    else:
                        st.error("Въведете предмет.")

        grades = get_grades()

        if grades:

            st.subheader("Всички оценки")

            df = pd.DataFrame(grades)

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.subheader("Среден успех по ученик")

            averages = df.groupby("student")["grade"].mean()

            st.dataframe(
                averages.round(2).reset_index(),
                use_container_width=True,
                hide_index=True
            )

            grade_id = st.selectbox(
                "Изберете оценка за изтриване",
                [g["id"] for g in grades],
                format_func=lambda gid: next(
                    f"{g['student']} | {g['subject']} | {g['grade']}"
                    for g in grades if g["id"] == gid
                )
            )

            if st.button("Изтрий оценка"):

                delete_grade(grade_id)
                st.success("Оценката е изтрита!")
                st.rerun()

        else:
            st.info("Няма въведени оценки.")


# ==========================================
# LESSONS
# ==========================================

elif page == "Уроци":

    header(
        "Управление на уроци",
        "Създавайте и съхранявайте учебни материали."
    )

    with st.expander("➕ Добави нов урок", expanded=True):

        with st.form("lesson_form"):

            title = st.text_input("Заглавие на урока")

            subject = st.text_input("Предмет")

            class_name = st.text_input("Клас")

            content = st.text_area(
                "Съдържание на урока",
                height=200
            )

            if st.form_submit_button(
                "Запази урок",
                type="primary"
            ):

                if title.strip() and subject.strip() and content.strip():

                    add_lesson(
                        title.strip(),
                        subject.strip(),
                        class_name.strip(),
                        content.strip()
                    )

                    st.success("Урокът е добавен!")
                    st.rerun()

                else:
                    st.error("Попълнете задължителните полета.")

    lessons = get_lessons()

    if lessons:

        st.subheader("Всички уроци")

        for lesson in lessons:

            with st.expander(
                f"📘 {lesson['title']} - {lesson['subject']}"
            ):

                st.write(lesson["content"])

                st.caption(
                    f"Клас: {lesson['class_name'] or 'Всички'}"
                )

                with st.form(f"edit_lesson_{lesson['id']}"):

                    new_title = st.text_input(
                        "Заглавие",
                        value=lesson["title"]
                    )

                    new_subject = st.text_input(
                        "Предмет",
                        value=lesson["subject"]
                    )

                    new_class = st.text_input(
                        "Клас",
                        value=lesson["class_name"] or ""
                    )

                    new_content = st.text_area(
                        "Съдържание",
                        value=lesson["content"],
                        height=150
                    )

                    if st.form_submit_button("Запази редакцията"):

                        if new_title.strip() and new_subject.strip() and new_content.strip():

                            update_lesson(
                                lesson["id"],
                                new_title.strip(),
                                new_subject.strip(),
                                new_class.strip(),
                                new_content.strip()
                            )

                            st.success("Урокът е редактиран!")
                            st.rerun()

                        else:
                            st.error("Попълнете задължителните полета.")

                if st.button(
                    "Изтрий урок",
                    key=f"delete_{lesson['id']}"
                ):

                    delete_lesson(lesson["id"])
                    st.success("Урокът е изтрит!")
                    st.rerun()

    else:
        st.info("Все още няма добавени уроци.")


# ==========================================
# AI CHATBOT - GOOGLE GEMINI
# ==========================================

elif page == "AI Chatbot":

    header(
        "EduAI Assistant",
        "Вашият AI помощник, задвижван от Google Gemini."
    )

    st.caption(
        "Можете да задавате въпроси, да създавате тестове "
        "и да подготвяте учебни материали."
    )

    with st.expander("⚙️ Gemini настройки"):

        api_key = st.text_input(
            "Gemini API Key",
            type="password",
            value=st.session_state.get("gemini_api_key", "")
        )

        if api_key:
            st.session_state["gemini_api_key"] = api_key

        st.markdown(
            "[Вземи API ключ от Google AI Studio](https://aistudio.google.com/apikey)"
        )

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input(
        "Попитай EduAI нещо..."
    )

    if prompt:

        st.session_state.messages.append(
            {
                "role": "user",
                "content": prompt
            }
        )

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):

            with st.spinner("Gemini мисли..."):

                try:

                    response = ask_gemini(
                        prompt,
                        st.session_state.get("gemini_api_key")
                    )

                    st.markdown(response)

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": response
                        }
                    )

                except Exception as error:

                    st.error(f"Грешка: {error}")

    if st.session_state.messages:

        if st.button("Изчисти разговора"):

            st.session_state.messages = []
            st.rerun()
