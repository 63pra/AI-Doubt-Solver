import sqlite3

DB_FILE = "doubts.db"


def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_connection()
    conn.execute("""CREATE TABLE IF NOT EXISTS doubts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        subject TEXT NOT NULL,
        level TEXT NOT NULL,
        question TEXT NOT NULL,
        answer TEXT NOT NULL,
        bookmarked INTEGER DEFAULT 0,
        created_at TEXT DEFAULT (datetime('now', 'localtime'))
    )""")
    conn.commit()
    conn.close()


def save_doubt(subject, level, question, answer):
    conn = get_connection()
    cur = conn.execute("INSERT INTO doubts (subject, level, question, answer) VALUES (?, ?, ?, ?)",
                       (subject, level, question, answer))
    conn.commit()
    conn.close()
    return cur.lastrowid


def get_doubts(search="", subject="", only_bookmarked=False):
    query = "SELECT * FROM doubts WHERE (question LIKE ? OR answer LIKE ?)"
    params = [f"%{search}%", f"%{search}%"]
    if subject:
        query += " AND subject = ?"
        params.append(subject)
    if only_bookmarked:
        query += " AND bookmarked = 1"
    conn = get_connection()
    rows = conn.execute(query + " ORDER BY id DESC", params).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def toggle_bookmark(doubt_id):
    conn = get_connection()
    conn.execute("UPDATE doubts SET bookmarked = 1 - bookmarked WHERE id = ?", (doubt_id,))
    conn.commit()
    conn.close()


def delete_doubt(doubt_id):
    conn = get_connection()
    conn.execute("DELETE FROM doubts WHERE id = ?", (doubt_id,))
    conn.commit()
    conn.close()
