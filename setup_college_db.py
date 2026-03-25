import sqlite3

conn = sqlite3.connect("college.sqlite")
cur = conn.cursor()

# Drop tables if they exist
cur.executescript("""
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS departments;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS enrollments;
""")

# Create tables
cur.executescript("""
CREATE TABLE departments (
    dept_id INTEGER PRIMARY KEY,
    dept_name TEXT
);

CREATE TABLE students (
    student_id INTEGER PRIMARY KEY,
    name TEXT,
    gpa REAL,
    dept_id INTEGER,
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id)
);

CREATE TABLE courses (
    course_id INTEGER PRIMARY KEY,
    course_name TEXT,
    dept_id INTEGER,
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id)
);

CREATE TABLE enrollments (
    enrollment_id INTEGER PRIMARY KEY,
    student_id INTEGER,
    course_id INTEGER,
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (course_id) REFERENCES courses(course_id)
);
""")

# Insert sample data
cur.executemany("INSERT INTO departments VALUES (?, ?)", [
    (1, "Computer Science"),
    (2, "Mathematics"),
    (3, "Physics")
])

cur.executemany("INSERT INTO students VALUES (?, ?, ?, ?)", [
    (1, "Alice", 3.8, 1),
    (2, "Bob", 3.5, 1),
    (3, "Charlie", 3.9, 2),
    (4, "David", 3.2, 3),
    (5, "Eve", 3.7, 1)
])

cur.executemany("INSERT INTO courses VALUES (?, ?, ?)", [
    (1, "Database Systems", 1),
    (2, "Algorithms", 1),
    (3, "Linear Algebra", 2),
    (4, "Quantum Mechanics", 3)
])

cur.executemany("INSERT INTO enrollments VALUES (?, ?, ?)", [
    (1, 1, 1),
    (2, 1, 2),
    (3, 2, 1),
    (4, 3, 3),
    (5, 4, 4),
    (6, 5, 1),
    (7, 5, 2)
])

conn.commit()
conn.close()

print("Database created successfully!")