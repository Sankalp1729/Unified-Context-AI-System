#!/usr/bin/env python
"""
Test script for visual tagging functionality
"""

import os
import sys
import json
import uuid
from datetime import datetime
import sqlite3

# Add the parent directory to the path so we can import the modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.message_router import route_message
from core import db_connector

# Ensure the database is initialized
db_connector.init_db()

def test_visual_tags():
    """Test the visual tagging functionality with image and video content"""
    
    print("\n===== TESTING VISUAL TAGS FUNCTIONALITY =====\n")
    
    # Test with an Instagram video message
    instagram_message = {
        "message_id": f"instagram_{uuid.uuid4()}",
        "user_id": "user123",
        "platform": "instagram",
        "content_type": "video",
        "message_text": "Check out this product review!",
        "media_urls": ["https://example.com/product_review.mp4"]
    }
    
    print(f"Instagram message: {json.dumps(instagram_message, indent=2)}")
    
    
    print("Processing Instagram video message...")
    instagram_result = route_message(instagram_message)
    print(f"Visual tags for Instagram video: {json.dumps(instagram_result.get('visual_tags'), indent=2)}")
    
    # Test with a WhatsApp image message
    whatsapp_message = {
        "message_id": f"whatsapp_{uuid.uuid4()}",
        "user_id": "+1234567890",
        "platform": "whatsapp",
        "content_type": "image",
        "message_text": "Check out this product!",
        "media_urls": "https://example.com/images/product.jpg"
    }
    
    print("\nProcessing WhatsApp image message...")
    whatsapp_result = route_message(whatsapp_message)
    print(f"Visual tags for WhatsApp image: {json.dumps(whatsapp_result.get('visual_tags'), indent=2)}")
    
    # Print database stats for visual tags
    print("\n===== VISUAL TAGS DATABASE STATISTICS =====\n")
    conn = sqlite3.connect(db_connector.DB_PATH)
    c = conn.cursor()
    
    try:
        count = c.execute("SELECT COUNT(*) FROM visual_tags").fetchone()[0]
        print(f"visual_tags: {count} records")
        
        if count > 0:
            tags = c.execute("SELECT * FROM visual_tags").fetchall()
            print("\nRecent visual tags:")
            for tag in tags[-5:]:
                print(f"ID: {tag[0]}, Message ID: {tag[1]}, Media URL: {tag[2]}, Tags: {tag[3]}")
    except sqlite3.OperationalError as e:
        print(f"Error: {e}")
    
    conn.close()
    
    return {
        "instagram": instagram_result,
        "whatsapp": whatsapp_result
    }

if __name__ == "__main__":
    # Run the test
    test_visual_tags()