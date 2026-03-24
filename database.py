import sqlite3
import os
DB_DIR = os.path.join(os.path.expanduser('~'), '.safebot')
DB_PATH = os.path.join(DB_DIR, 'safebot.db')


def get_connection():
    os.makedirs(DB_DIR, exist_ok=True)  # create folder if not exists
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()


    cursor.executescript("""
    CREATE TABLE IF NOT EXISTS Department (
        department_id INTEGER PRIMARY KEY AUTOINCREMENT,
        department_name TEXT NOT NULL,
        description TEXT
    );

    CREATE TABLE IF NOT EXISTS Employee (
        employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
        department_id INTEGER,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        email TEXT NOT NULL,
        phone TEXT NOT NULL,
        position TEXT,
        photo_path TEXT,
        hire_date TEXT,
        contract_end_date TEXT,
        status TEXT,
        salary REAL,
        FOREIGN KEY (department_id) REFERENCES Department(department_id)
    );   

    CREATE TABLE IF NOT EXISTS RFID_Cards (
        card_id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id INTEGER NOT NULL,
        rfid_uid TEXT UNIQUE,
        issue_date TEXT,
        status TEXT,
        FOREIGN KEY (employee_id) REFERENCES Employee(employee_id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS Face_Data (
        face_id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id INTEGER UNIQUE,
        face_encoding TEXT,
        image_path TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (employee_id) REFERENCES Employee(employee_id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS Devices (
        device_id INTEGER PRIMARY KEY AUTOINCREMENT,
        device_name TEXT,
        location TEXT,
        ip_address TEXT,
        status TEXT
    );

    CREATE TABLE IF NOT EXISTS Access_Logs (
        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id INTEGER,
        device_id INTEGER,
        scan_method TEXT,
        scan_type TEXT,
        status TEXT,
        timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (employee_id) REFERENCES Employee(employee_id),
        FOREIGN KEY (device_id) REFERENCES Devices(device_id)
    );

    CREATE TABLE IF NOT EXISTS Attendance (
        attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id INTEGER,
        date TEXT,
        check_in_time TEXT,
        check_out_time TEXT,
        total_hours REAL,
        FOREIGN KEY (employee_id) REFERENCES Employee(employee_id)
    );

    CREATE TABLE IF NOT EXISTS Work_Schedule (
        schedule_id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id INTEGER,
        work_start_time TEXT,
        work_end_time TEXT,
        working_days TEXT,
        FOREIGN KEY (employee_id) REFERENCES Employee(employee_id)
    );

    CREATE TABLE IF NOT EXISTS Stagiaires (
        stagiaire_id INTEGER PRIMARY KEY AUTOINCREMENT,
        supervisor_employee_id INTEGER,
        first_name TEXT,
        last_name TEXT,
        email TEXT,
        phone TEXT,
        school TEXT,
        internship_start TEXT,
        internship_end TEXT,
        FOREIGN KEY (supervisor_employee_id) REFERENCES Employee(employee_id)
    );

    CREATE TABLE IF NOT EXISTS Admins (
        admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        email TEXT,
        role TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );

    """)

    conn.commit()
    conn.close()
    print("Database initialized")

init_db()