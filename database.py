
import sqlite3


def create_database():
    conn = sqlite3.connect("compliance.db")

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            extracted_text TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_document(filename, extracted_text):
    conn = sqlite3.connect("compliance.db")

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO documents (filename, extracted_text)
        VALUES (?, ?)
    """, (filename, extracted_text))

    conn.commit()
    conn.close()


def get_documents():
    conn = sqlite3.connect("compliance.db")

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM documents")

    documents = cursor.fetchall()

    conn.close()

    return documents
