
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "database" / "school.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                class_name TEXT NOT NULL,
                email TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS lessons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                subject TEXT NOT NULL,
                class_name TEXT NOT NULL,
                content TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS grades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                subject TEXT NOT NULL,
                grade REAL NOT NULL,
                grade_date TEXT NOT NULL,
                description TEXT,
                FOREIGN KEY (student_id)
                    REFERENCES students(id)
                    ON DELETE CASCADE
            )
        """)


# STUDENTS

def add_student(first_name, last_name, class_name, email):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO students
            (first_name, last_name, class_name, email)
            VALUES (?, ?, ?, ?)
        """, (first_name, last_name, class_name, email))


def get_students():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM students ORDER BY last_name"
        ).fetchall()
        return [dict(row) for row in rows]


def update_student(student_id, first_name, last_name, class_name, email):
    with get_connection() as conn:
        conn.execute("""
            UPDATE students
            SET first_name = ?, last_name = ?,
                class_name = ?, email = ?
            WHERE id = ?
        """, (first_name, last_name, class_name, email, student_id))


def delete_student(student_id):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM students WHERE id = ?",
            (student_id,)
        )


# LESSONS

def add_lesson(title, subject, class_name, content):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO lessons
            (title, subject, class_name, content)
            VALUES (?, ?, ?, ?)
        """, (title, subject, class_name, content))


def get_lessons():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM lessons ORDER BY created_at DESC"
        ).fetchall()
        return [dict(row) for row in rows]


def update_lesson(lesson_id, title, subject, class_name, content):
    with get_connection() as conn:
        conn.execute("""
            UPDATE lessons
            SET title = ?, subject = ?,
                class_name = ?, content = ?
            WHERE id = ?
        """, (title, subject, class_name, content, lesson_id))


def delete_lesson(lesson_id):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM lessons WHERE id = ?",
            (lesson_id,)
        )


# GRADES

def add_grade(student_id, subject, grade, grade_date, description):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO grades
            (student_id, subject, grade, grade_date, description)
            VALUES (?, ?, ?, ?, ?)
        """, (student_id, subject, grade, grade_date, description))


def get_grades():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT grades.*,
                   students.first_name || ' ' || students.last_name
                   AS student_name
            FROM grades
            JOIN students ON grades.student_id = students.id
            ORDER BY grades.grade_date DESC
        """).fetchall()
        return [dict(row) for row in rows]


def delete_grade(grade_id):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM grades WHERE id = ?",
            (grade_id,)
        )


# DASHBOARD

def get_dashboard_stats():
    with get_connection() as conn:
        students = conn.execute(
            "SELECT COUNT(*) FROM students"
        ).fetchone()[0]

        lessons = conn.execute(
            "SELECT COUNT(*) FROM lessons"
        ).fetchone()[0]

        grades = conn.execute(
            "SELECT COUNT(*) FROM grades"
        ).fetchone()[0]

        average = conn.execute(
            "SELECT AVG(grade) FROM grades"
        ).fetchone()[0]

        return {
            "students": students,
            "lessons": lessons,
            "grades": grades,
            "average": round(average, 2) if average is not None else 0
        }
