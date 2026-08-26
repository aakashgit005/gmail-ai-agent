import sqlite3


DATABASE_NAME = "emails.db"


def create_database():
    conn = sqlite3.connect(DATABASE_NAME)

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS emails (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            gmail_id TEXT UNIQUE,
            sender TEXT,
            subject TEXT,
            body TEXT,
            category TEXT,
            priority TEXT,
            summary TEXT,
            action_required TEXT,
            received_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


def save_email(
    gmail_id,
    sender,
    subject,
    body,
    category,
    priority,
    summary,
    action_required
):
    conn = sqlite3.connect(DATABASE_NAME)

    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO emails
        (
            gmail_id,
            sender,
            subject,
            body,
            category,
            priority,
            summary,
            action_required
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        gmail_id,
        sender,
        subject,
        body,
        category,
        priority,
        summary,
        action_required
    ))

    conn.commit()
    conn.close()


def get_all_emails():
    conn = sqlite3.connect(DATABASE_NAME)

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM emails
        ORDER BY received_at DESC
    """)

    emails = cursor.fetchall()

    conn.close()

    return emails