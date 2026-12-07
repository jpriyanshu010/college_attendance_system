import os
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
app = Flask(
    __name__,
    template_folder=os.path.join(ROOT, "frontend", "templates"),
    static_folder=os.path.join(ROOT, "frontend", "static"),
)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "change-this-development-key")


def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "college_attendance"),
    )


@app.route("/")
def dashboard():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT COUNT(*) AS total FROM students")
    total_students = cursor.fetchone()["total"]
    cursor.execute("SELECT COUNT(*) AS total FROM subjects")
    total_subjects = cursor.fetchone()["total"]
    cursor.execute(
        "SELECT COUNT(*) AS total FROM attendance WHERE attendance_date = %s AND status = 'Present'",
        (date.today(),),
    )
    present_today = cursor.fetchone()["total"]
    cursor.close()
    conn.close()
    return render_template(
        "index.html",
        total_students=total_students,
        total_subjects=total_subjects,
        present_today=present_today,
        today=date.today().isoformat(),
    )


@app.route("/students", methods=["GET", "POST"])
def students():
    if request.method == "POST":
        roll = request.form.get("roll_number", "").strip()
        name = request.form.get("full_name", "").strip()
        course = request.form.get("course", "").strip()
        semester = request.form.get("semester", "").strip()
        section = request.form.get("section", "A").strip() or "A"
        if not all([roll, name, course, semester]):
            flash("Please complete all required student fields.", "error")
            return redirect(url_for("students"))
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO students (roll_number, full_name, course, semester, section) VALUES (%s,%s,%s,%s,%s)",
                (roll, name, course, int(semester), section),
            )
            conn.commit()
            flash("Student added successfully.", "success")
        except (Error, ValueError) as exc:
            flash(f"Could not add student: {exc}", "error")
        finally:
            try:
                cursor.close()
                conn.close()
            except Exception:
                pass
        return redirect(url_for("students"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM students ORDER BY full_name")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("students.html", students=rows)


@app.route("/subjects", methods=["GET", "POST"])
def subjects():
    if request.method == "POST":
        code = request.form.get("subject_code", "").strip()
        name = request.form.get("subject_name", "").strip()
        if not code or not name:
            flash("Enter both subject code and name.", "error")
            return redirect(url_for("subjects"))
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO subjects (subject_code, subject_name) VALUES (%s,%s)",
                (code, name),
            )
            conn.commit()
            flash("Subject added successfully.", "success")
        except Error as exc:
            flash(f"Could not add subject: {exc}", "error")
        finally:
            cursor.close()
            conn.close()
        return redirect(url_for("subjects"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM subjects ORDER BY subject_name")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("subjects.html", subjects=rows)


@app.route("/attendance", methods=["GET", "POST"])
def attendance():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    if request.method == "POST":
        subject_id = request.form.get("subject_id")
        attendance_date = request.form.get("attendance_date")
        try:
            for student in request.form.getlist("student_id"):
                status = request.form.get(f"status_{student}")
                if status not in ("Present", "Absent"):
                    continue
                cursor.execute(
                    """INSERT INTO attendance (student_id, subject_id, attendance_date, status)
                       VALUES (%s,%s,%s,%s)
                       ON DUPLICATE KEY UPDATE status = VALUES(status)""",
                    (student, subject_id, attendance_date, status),
                )
            conn.commit()
            flash("Attendance saved successfully.", "success")
            cursor.close()
            conn.close()
            return redirect(url_for("attendance"))
        except Error as exc:
            conn.rollback()
            flash(f"Could not save attendance: {exc}", "error")

    cursor.execute("SELECT id, full_name, roll_number FROM students ORDER BY full_name")
    student_rows = cursor.fetchall()
    cursor.execute("SELECT id, subject_code, subject_name FROM subjects ORDER BY subject_name")
    subject_rows = cursor.fetchall()
    cursor.execute("""
        SELECT a.attendance_date, s.full_name, s.roll_number,
               sub.subject_name, a.status
        FROM attendance a
        JOIN students s ON s.id = a.student_id
        JOIN subjects sub ON sub.id = a.subject_id
        ORDER BY a.attendance_date DESC, s.full_name
        LIMIT 100
    """)
    records = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template(
        "attendance.html", students=student_rows, subjects=subject_rows,
        records=records, today=date.today().isoformat()
    )


if __name__ == "__main__":
    app.run(debug=True)
