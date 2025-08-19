#!/usr/bin/env python
"""
Demo script to run the Unified Context AI System end-to-end
"""

import os
import sys
import json
import uuid
from datetime import datetime
import sqlite3

# Add the parent directory to the path so we can import the modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.parth_ingestionagent.adapter import process as process_ingestion
from core.message_router import route_message
from core import db_connector

# Ensure the database is initialized
db_connector.init_db()

# Sample payloads for different platforms
SAMPLE_PAYLOADS = {
    "email": {
        "from": "customer@example.com",
        "to": "support@company.com",
        "subject": "Question about my order",
        "body": "Hi, I ordered product XYZ last week and haven't received a shipping confirmation yet. Can you check the status? Thanks, Customer",
        "attachments": [],
        "date": datetime.now().isoformat(),
        "message_id": f"email_{uuid.uuid4()}"
    },
    "whatsapp": {
        "sender": "+1234567890",
        "recipient": "+9876543210",
        "text": "Hey, can we reschedule our meeting tomorrow to 3pm instead of 2pm?",
        "media": {
            "type": "image",
            "url": "https://example.com/calendar.jpg",
            "caption": "My calendar for tomorrow"
        },
        "timestamp": datetime.now().isoformat(),
        "message_id": f"whatsapp_{uuid.uuid4()}"
    },
    "instagram": {
        "user": "user123",
        "post_type": "direct_message",
        "content": "I love your products! Do you ship internationally?",
        "media": [
            {
                "type": "video",
                "url": "https://example.com/product_review.mp4"
            }
        ],
        "timestamp": datetime.now().isoformat(),
        "message_id": f"instagram_{uuid.uuid4()}"
    }
}

def run_demo():
    """Run the demo with sample payloads"""
    results = {}
    
    print("\n===== UNIFIED CONTEXT AI SYSTEM DEMO =====\n")
    
    for platform, payload in SAMPLE_PAYLOADS.items():
        print(f"\n----- Processing {platform.upper()} message -----")
        print(f"Raw payload: {json.dumps(payload, indent=2)}")
        
        # Process through ingestion agent
        unified_message = process_ingestion(payload)
        print(f"\nNormalized message: {json.dumps(unified_message, indent=2)}")
        
        # Route through the system
        result = route_message(unified_message)
        print(f"\nProcessing result: {json.dumps(result, indent=2)}")
        
        results[platform] = result
    
    # Print database stats
    print("\n===== DATABASE STATISTICS =====\n")
    conn = sqlite3.connect(db_connector.DB_PATH)
    c = conn.cursor()
    
    for table in ["messages", "summaries", "intents", "responses", "visual_tags", 
                 "cognitive_metrics", "rl_states", "feedback", "generated_datasets"]:
        try:
            count = c.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"{table}: {count} records")
        except sqlite3.OperationalError:
            print(f"{table}: table not found")
    
    conn.close()
    
    return results

if __name__ == "__main__":
    # Run the demo
    run_demo()