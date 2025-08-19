#!/usr/bin/env python
"""
End-to-end tests for the Unified Context AI System
"""

import os
import sys
import json
import uuid
import unittest
from datetime import datetime

# Add the parent directory to the path so we can import the modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.parth_ingestionagent.adapter import process as process_ingestion
from core.message_router import route_message
from core import db_connector

class TestEndToEnd(unittest.TestCase):
    """Test the end-to-end flow of the Unified Context AI System"""
    
    def setUp(self):
        """Set up the test environment"""
        # Initialize the database
        db_connector.init_db()
    
    def test_email_text_only(self):
        """Test processing an email with text only"""
        # Create a sample email payload
        email_id = str(uuid.uuid4())
        email_payload = {
            "from": "customer@example.com",
            "to": "support@company.com",
            "subject": "Question about my order",
            "body": "Hi, I ordered product XYZ last week and haven't received a shipping confirmation yet. Can you check the status? Thanks, Customer",
            "attachments": [],
            "date": datetime.now().isoformat(),
            "message_id": email_id
        }
        
        # Process through ingestion agent
        unified_message = process_ingestion(email_payload)
        
        # Verify the normalized message
        self.assertEqual(unified_message["platform"], "email")
        self.assertEqual(unified_message["content_type"], "text")
        self.assertIn("order", unified_message["message_text"].lower())
        self.assertEqual(unified_message["message_id"], email_id)
        
        # Route through the system
        result = route_message(unified_message)
        
        # Verify the result
        self.assertIsNotNone(result)
        self.assertIn("summary", result)
        self.assertIn("intent", result)
        self.assertIn("response", result)
        
        # Verify database entries
        conn = db_connector.sqlite3.connect(db_connector.DB_PATH)
        c = conn.cursor()
        
        # Check messages table
        c.execute("SELECT * FROM messages WHERE message_id = ?", (email_id,))
        message_row = c.fetchone()
        self.assertIsNotNone(message_row)
        
        # Check summaries table
        c.execute("SELECT * FROM summaries WHERE message_id = ?", (email_id,))
        summary_row = c.fetchone()
        self.assertIsNotNone(summary_row)
        
        # Check intents table
        c.execute("SELECT * FROM intents WHERE message_id = ?", (email_id,))
        intent_row = c.fetchone()
        self.assertIsNotNone(intent_row)
        
        # Check responses table
        c.execute("SELECT * FROM responses WHERE message_id = ?", (email_id,))
        response_row = c.fetchone()
        self.assertIsNotNone(response_row)
        
        conn.close()
    
    def test_whatsapp_image(self):
        """Test processing a WhatsApp message with an image"""
        # Create a sample WhatsApp payload with image
        whatsapp_id = str(uuid.uuid4())
        whatsapp_payload = {
            "sender": "+1234567890",
            "recipient": "+9876543210",
            "text": "Check out this product",
            "media": {
                "type": "image",
                "url": "https://example.com/product.jpg",
                "caption": "New product image"
            },
            "timestamp": datetime.now().isoformat(),
            "message_id": whatsapp_id
        }
        
        # Process through ingestion agent
        unified_message = process_ingestion(whatsapp_payload)
        
        # Verify the normalized message
        self.assertEqual(unified_message["platform"], "whatsapp")
        self.assertEqual(unified_message["content_type"], "image")
        self.assertIn("product", unified_message["message_text"].lower())
        self.assertEqual(unified_message["message_id"], whatsapp_id)
        self.assertIn("product.jpg", unified_message["media_urls"][0])
        
        # Route through the system
        result = route_message(unified_message)
        
        # Verify the result
        self.assertIsNotNone(result)
        self.assertIn("summary", result)
        self.assertIn("intent", result)
        self.assertIn("response", result)
        # Visual tags might be empty but the key should exist
        self.assertIn("visual_tags", result)
        
        # Verify database entries
        conn = db_connector.sqlite3.connect(db_connector.DB_PATH)
        c = conn.cursor()
        
        # Check messages table instead of visual_tags
        c.execute("SELECT * FROM messages WHERE message_id = ?", (unified_message["message_id"],))
        message_row = c.fetchone()
        self.assertIsNotNone(message_row)
        
        conn.close()
    
    def test_instagram_video(self):
        """Test processing an Instagram message with a video"""
        # Create a sample Instagram payload with video
        instagram_id = str(uuid.uuid4())
        instagram_payload = {
            "user": "user123",
            "post_type": "direct_message",
            "content": "Check out my review",
            "media": [
                {
                    "type": "video",
                    "url": "https://example.com/product_review.mp4"
                }
            ],
            "timestamp": datetime.now().isoformat(),
            "message_id": instagram_id
        }
        
        # Process through ingestion agent
        unified_message = process_ingestion(instagram_payload)
        
        # Verify the normalized message
        self.assertEqual(unified_message["platform"], "instagram")
        self.assertEqual(unified_message["content_type"], "video")
        self.assertIn("review", unified_message["message_text"].lower())
        self.assertEqual(unified_message["message_id"], instagram_id)
        self.assertIn("product_review.mp4", unified_message["media_urls"][0])
        
        # Route through the system
        result = route_message(unified_message)
        
        # Verify the result
        self.assertIsNotNone(result)
        self.assertIn("summary", result)
        self.assertIn("intent", result)
        self.assertIn("response", result)
        # Visual tags might be empty but the key should exist
        self.assertIn("visual_tags", result)
        
        # Verify database entries
        conn = db_connector.sqlite3.connect(db_connector.DB_PATH)
        c = conn.cursor()
        
        # Check messages table instead of visual_tags
        c.execute("SELECT * FROM messages WHERE message_id = ?", (unified_message["message_id"],))
        message_row = c.fetchone()
        self.assertIsNotNone(message_row)
        
        conn.close()
    
    def test_malformed_payload(self):
        """Test handling of a malformed payload"""
        # Create a malformed payload missing required fields
        malformed_payload = {
            "user": "user123",
            "content": "This is a test"
            # Missing message_id, platform, timestamp, etc.
        }
        
        # Process through ingestion agent - should handle gracefully
        try:
            unified_message = process_ingestion(malformed_payload)
            # If it doesn't raise an exception, it should return a valid message with defaults
            self.assertIn("message_id", unified_message)
            self.assertIn("platform", unified_message)
            # We don't check for timestamp as it's not part of the normalized message format
        except Exception as e:
            # If it raises an exception, it should be handled gracefully
            self.fail(f"Ingestion agent failed to handle malformed payload: {str(e)}")

if __name__ == "__main__":
    unittest.main()