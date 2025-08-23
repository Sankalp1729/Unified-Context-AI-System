"""
Database Connector - Provides helper functions for database operations
"""

import sqlite3
import json
from datetime import datetime

DB_PATH = "unified_context.db"

def init_db():
    """Initialize the database with all required tables"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Messages table
    c.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        message_id TEXT PRIMARY KEY,
        user_id TEXT,
        platform TEXT,
        content_type TEXT,
        message_text TEXT,
        timestamp TEXT,
        media_urls TEXT
    )""")
    
    # Summaries table
    c.execute("""
    CREATE TABLE IF NOT EXISTS summaries (
        summary_id TEXT PRIMARY KEY,
        message_id TEXT,
        summary TEXT,
        category TEXT,
        timestamp TEXT,
        FOREIGN KEY (message_id) REFERENCES messages(message_id)
    )""")
    
    # Intents table
    c.execute("""
    CREATE TABLE IF NOT EXISTS intents (
        intent_id TEXT PRIMARY KEY,
        message_id TEXT,
        intent TEXT,
        memory_ref TEXT,
        timestamp TEXT,
        FOREIGN KEY (message_id) REFERENCES messages(message_id)
    )""")
    
    # Responses table
    c.execute("""
    CREATE TABLE IF NOT EXISTS responses (
        response_id TEXT PRIMARY KEY,
        message_id TEXT,
        response_text TEXT,
        timestamp TEXT,
        FOREIGN KEY (message_id) REFERENCES messages(message_id)
    )""")
    
    # Visual tags table
    c.execute("""
    CREATE TABLE IF NOT EXISTS visual_tags (
        tag_id TEXT PRIMARY KEY,
        message_id TEXT,
        media_url TEXT,
        tags TEXT,
        timestamp TEXT,
        FOREIGN KEY (message_id) REFERENCES messages(message_id)
    )""")
    
    # Generated datasets table
    c.execute("""
    CREATE TABLE IF NOT EXISTS generated_datasets (
        dataset_id TEXT PRIMARY KEY,
        source_message_ids TEXT,
        dataset_type TEXT,
        dataset_content TEXT,
        timestamp TEXT
    )""")
    
    # RL states table
    c.execute("""
    CREATE TABLE IF NOT EXISTS rl_states (
        state_id TEXT PRIMARY KEY,
        message_id TEXT,
        state TEXT,
        action TEXT,
        reward REAL,
        timestamp TEXT,
        FOREIGN KEY (message_id) REFERENCES messages(message_id)
    )""")
    
    # Cognitive metrics table
    c.execute("""
    CREATE TABLE IF NOT EXISTS cognitive_metrics (
        metric_id TEXT PRIMARY KEY,
        message_id TEXT,
        summary_score REAL,
        intent_score REAL,
        response_score REAL,
        overall_score REAL,
        timestamp TEXT,
        FOREIGN KEY (message_id) REFERENCES messages(message_id)
    )""")
    
    # Feedback table
    c.execute("""
    CREATE TABLE IF NOT EXISTS feedback (
        feedback_id TEXT PRIMARY KEY,
        message_id TEXT,
        user_rating INTEGER,
        feedback_text TEXT,
        timestamp TEXT,
        FOREIGN KEY (message_id) REFERENCES messages(message_id)
    )""")
    
    conn.commit()
    conn.close()

# Helper functions for inserting data

def insert_message(message_id, user_id, platform, content_type, message_text, media_urls=None):
    """Insert a new message into the messages table"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    timestamp = datetime.now().isoformat()
    
    # Convert media_urls list to JSON string for SQLite storage
    media_urls_json = None
    if media_urls:
        if isinstance(media_urls, list):
            media_urls_json = json.dumps(media_urls)
        else:
            media_urls_json = json.dumps([str(media_urls)])
    
    c.execute(
        "INSERT INTO messages VALUES (?, ?, ?, ?, ?, ?, ?)",
        (message_id, user_id, platform, content_type, message_text, timestamp, media_urls_json)
    )
    conn.commit()
    conn.close()
    return message_id

def insert_summary(summary_id, message_id, summary, category):
    """Insert a summary into the summaries table"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    timestamp = datetime.now().isoformat()
    
    c.execute(
        "INSERT INTO summaries VALUES (?, ?, ?, ?, ?)",
        (summary_id, message_id, summary, category, timestamp)
    )
    conn.commit()
    conn.close()
    return summary_id

def insert_intent(intent_id, message_id, intent, memory_ref=None):
    """Insert an intent into the intents table"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    timestamp = datetime.now().isoformat()
    
    c.execute(
        "INSERT INTO intents VALUES (?, ?, ?, ?, ?)",
        (intent_id, message_id, intent, memory_ref, timestamp)
    )
    conn.commit()
    conn.close()
    return intent_id

def insert_response(response_id, message_id, response_text):
    """Insert a response into the responses table"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    timestamp = datetime.now().isoformat()
    
    c.execute(
        "INSERT INTO responses VALUES (?, ?, ?, ?)",
        (response_id, message_id, response_text, timestamp)
    )
    conn.commit()
    conn.close()
    return response_id

def insert_visual_tags(tag_id, message_id, media_url, tags):
    """Insert visual tags into the visual_tags table"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    timestamp = datetime.now().isoformat()
    
    if isinstance(tags, list):
        tags = json.dumps(tags)
    
    c.execute(
        "INSERT INTO visual_tags VALUES (?, ?, ?, ?, ?)",
        (tag_id, message_id, media_url, tags, timestamp)
    )
    conn.commit()
    conn.close()
    return tag_id

def insert_dataset(dataset_id, source_message_ids, dataset_type, dataset_content):
    """Insert a generated dataset into the generated_datasets table"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    timestamp = datetime.now().isoformat()
    
    if isinstance(source_message_ids, list):
        source_message_ids = json.dumps(source_message_ids)
    
    if isinstance(dataset_content, dict) or isinstance(dataset_content, list):
        dataset_content = json.dumps(dataset_content)
    
    c.execute(
        "INSERT INTO generated_datasets VALUES (?, ?, ?, ?, ?)",
        (dataset_id, source_message_ids, dataset_type, dataset_content, timestamp)
    )
    conn.commit()
    conn.close()
    return dataset_id

def insert_rl_state(state_id, message_id, state, action, reward):
    """Insert an RL state into the rl_states table"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    timestamp = datetime.now().isoformat()
    
    if isinstance(state, dict):
        state = json.dumps(state)
    
    if isinstance(action, dict):
        action = json.dumps(action)
    
    c.execute(
        "INSERT INTO rl_states VALUES (?, ?, ?, ?, ?, ?)",
        (state_id, message_id, state, action, reward, timestamp)
    )
    conn.commit()
    conn.close()
    return state_id

def insert_cognitive_metrics(metric_id, message_id, summary_score, intent_score, response_score, overall_score):
    """Insert cognitive metrics into the cognitive_metrics table"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    timestamp = datetime.now().isoformat()
    
    c.execute(
        "INSERT INTO cognitive_metrics VALUES (?, ?, ?, ?, ?, ?, ?)",
        (metric_id, message_id, summary_score, intent_score, response_score, overall_score, timestamp)
    )
    conn.commit()
    conn.close()
    return metric_id

def insert_feedback(feedback_id, message_id, user_rating, feedback_text=None):
    """Insert user feedback into the feedback table"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    timestamp = datetime.now().isoformat()
    
    c.execute(
        "INSERT INTO feedback VALUES (?, ?, ?, ?, ?)",
        (feedback_id, message_id, user_rating, feedback_text, timestamp)
    )
    conn.commit()
    conn.close()
    return feedback_id

# Helper functions for fetching data

def fetch_message(message_id):
    """Fetch a message by its ID"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM messages WHERE message_id = ?", (message_id,))
    result = c.fetchone()
    conn.close()
    
    if result:
        return {
            "message_id": result[0],
            "user_id": result[1],
            "platform": result[2],
            "content_type": result[3],
            "message_text": result[4],
            "timestamp": result[5],
            "media_urls": json.loads(result[6]) if result[6] else None
        }
    return None

def fetch_summary(message_id):
    """Fetch a summary by message ID"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM summaries WHERE message_id = ?", (message_id,))
    result = c.fetchone()
    conn.close()
    
    if result:
        return {
            "summary_id": result[0],
            "message_id": result[1],
            "summary": result[2],
            "category": result[3],
            "timestamp": result[4]
        }
    return None

def fetch_intent(message_id):
    """Fetch an intent by message ID"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM intents WHERE message_id = ?", (message_id,))
    result = c.fetchone()
    conn.close()
    
    if result:
        return {
            "intent_id": result[0],
            "message_id": result[1],
            "intent": result[2],
            "memory_ref": result[3],
            "timestamp": result[4]
        }
    return None

def fetch_response(message_id):
    """Fetch a response by message ID"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM responses WHERE message_id = ?", (message_id,))
    result = c.fetchone()
    conn.close()
    
    if result:
        return {
            "response_id": result[0],
            "message_id": result[1],
            "response_text": result[2],
            "timestamp": result[3]
        }
    return None

def fetch_visual_tags(message_id):
    """Fetch visual tags by message ID"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM visual_tags WHERE message_id = ?", (message_id,))
    results = c.fetchall()
    conn.close()
    
    tags_list = []
    for result in results:
        tags_list.append({
            "tag_id": result[0],
            "message_id": result[1],
            "media_url": result[2],
            "tags": json.loads(result[3]) if result[3] else [],
            "timestamp": result[4]
        })
    return tags_list

def fetch_cognitive_metrics(message_id):
    """Fetch cognitive metrics by message ID"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM cognitive_metrics WHERE message_id = ?", (message_id,))
    result = c.fetchone()
    conn.close()
    
    if result:
        return {
            "metric_id": result[0],
            "message_id": result[1],
            "summary_score": result[2],
            "intent_score": result[3],
            "response_score": result[4],
            "overall_score": result[5],
            "timestamp": result[6]
        }
    return None

def fetch_daily_brief(date=None):
    """Fetch a daily brief of all messages and their associated data"""
    if not date:
        date = datetime.now().strftime("%Y-%m-%d")
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Get all messages from the specified date
    c.execute("SELECT message_id FROM messages WHERE timestamp LIKE ?", (f"{date}%",))
    message_ids = [row[0] for row in c.fetchall()]
    conn.close()
    
    daily_brief = []
    for message_id in message_ids:
        message = fetch_message(message_id)
        summary = fetch_summary(message_id)
        intent = fetch_intent(message_id)
        response = fetch_response(message_id)
        visual_tags = fetch_visual_tags(message_id)
        metrics = fetch_cognitive_metrics(message_id)
        
        daily_brief.append({
            "message": message,
            "summary": summary,
            "intent": intent,
            "response": response,
            "visual_tags": visual_tags,
            "metrics": metrics
        })
    
    return daily_brief

# Initialize the database when the module is imported
init_db()