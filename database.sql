CREATE DATABASE IF NOT EXISTS college_attendance;
USE college_attendance;

CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    roll_number VARCHAR(30) NOT NULL UNIQUE,
    full_name VARCHAR(100) NOT NULL,
    course VARCHAR(80) NOT NULL,
    semester INT NOT NULL,
    section VARCHAR(10) DEFAULT 'A',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS subjects (
    id INT AUTO_INCREMENT PRIMARY KEY,
    subject_code VARCHAR(30) NOT NULL UNIQUE,
    subject_name VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS attendance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    subject_id INT NOT NULL,
    attendance_date DATE NOT NULL,
    status ENUM('Present', 'Absent') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_attendance_student FOREIGN KEY (student_id)
        REFERENCES students(id) ON DELETE CASCADE,
    CONSTRAINT fk_attendance_subject FOREIGN KEY (subject_id)
        REFERENCES subjects(id) ON DELETE CASCADE,
    CONSTRAINT uq_student_subject_date UNIQUE (student_id, subject_id, attendance_date)
);

-- Optional sample subjects
INSERT IGNORE INTO subjects (subject_code, subject_name) VALUES
('CS101', 'Computer Fundamentals'),
('CS102', 'Programming in Python'),
('MA101', 'Mathematics');


# for display result
USE college_attendance;

SHOW TABLES;

SELECT * FROM students;
SELECT * FROM subjects;
SELECT * FROM attendance;
