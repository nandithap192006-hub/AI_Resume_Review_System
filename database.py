import sqlite3

def create_database():
    connection = sqlite3.connect("resume_review.db")
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS resume_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            filename TEXT NOT NULL,
            resume_score REAL,
            job_match_percentage REAL,
            analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS learning_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            skill TEXT NOT NULL,
            topic TEXT NOT NULL,
            completed INTEGER DEFAULT 0,
            UNIQUE(user_email, skill, topic)
        )
    """)

    cursor.execute("PRAGMA table_info(resume_history)")
    columns = [column[1] for column in cursor.fetchall()]

    if "report_data" not in columns:
        cursor.execute("""
            ALTER TABLE resume_history
            ADD COLUMN report_data TEXT
        """)

    if "job_title" not in columns:
        cursor.execute("""
            ALTER TABLE resume_history
            ADD COLUMN job_title TEXT
        """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS resume_comparisons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            original_filename TEXT NOT NULL,
            updated_filename TEXT NOT NULL,
            original_score REAL,
            updated_score REAL,
            original_job_match REAL,
            updated_job_match REAL,
            comparison_data TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()

if __name__ == "__main__":
    create_database()
    print("Database created successfully!")