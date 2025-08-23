import sqlite3

DB_PATH = "unified_context_ai.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        id TEXT PRIMARY KEY,
        user_id TEXT,
        platform TEXT,
        content_type TEXT,
        message_text TEXT,
        timestamp TEXT
    )""")
    c.execute("""
    CREATE TABLE IF NOT EXISTS summaries (
        message_id TEXT,
        summary TEXT,
        category TEXT
    )""")
    c.execute("""
    CREATE TABLE IF NOT EXISTS intents (
        message_id TEXT,
        intent TEXT,
        memory_ref TEXT
    )""")
    c.execute("""
    CREATE TABLE IF NOT EXISTS replies (
        message_id TEXT,
        reply TEXT
    )""")
    c.execute("""
    CREATE TABLE IF NOT EXISTS media_tags (
        media_id TEXT,
        tags TEXT
    )""")
    c.execute("""
    CREATE TABLE IF NOT EXISTS cognitive_scores (
        message_id TEXT,
        summary_score REAL,
        reply_score REAL,
        intent_score REAL,
        overall REAL
    )""")
    conn.commit()
    conn.close()

def insert(table, data: dict):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    keys = ", ".join(data.keys())
    qmarks = ", ".join(["?" for _ in data])
    values = tuple(data.values())
    c.execute(f"INSERT INTO {table} ({keys}) VALUES ({qmarks})", values)
    conn.commit()
    conn.close()
