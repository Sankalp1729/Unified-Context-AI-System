"""
Test the end-to-end flow of the Unified Context AI System
"""

import sys
import os
import unittest
import json
from datetime import datetime

# Add the parent directory to the path so we can import the modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core import message_router
from core import db_connector

class TestEndToEndFlow(unittest.TestCase):
    """
    Test the end-to-end flow of the Unified Context AI System
    """
    
    def setUp(self):
        """Set up the test environment"""
        # Initialize the database
        db_connector.init_db()
    
    def test_email_text_flow(self):
        """Test the flow with an email text message"""
        # Create a sample email message
        email_message = {
            "platform": "email",
            "content_type": "text",
            "user_id": "user123@example.com",
            "subject": "Question about product",
            "body": "Hello, I'm interested in your product. Can you tell me more about its features?",
            "from": "user123@example.com",
            "to": "support@company.com",
            "timestamp": datetime.now().isoformat()
        }
        
        # Process the message through the router
        result = message_router.route_message(email_message)
        
        # Verify the result contains all expected components
        self.assertIsNotNone(result.get('message_id'))
        self.assertIsNotNone(result.get('summary'))
        self.assertIsNotNone(result.get('intent'))
        self.assertIsNotNone(result.get('response'))
        
        # Verify the message was stored in the database
        message_id = result.get('message_id')
        message = db_connector.fetch_message(message_id)
        self.assertIsNotNone(message)
        self.assertEqual(message.get('platform'), 'email')
    
    def test_whatsapp_image_flow(self):
        """Test the flow with a WhatsApp image message"""
        # Create a sample WhatsApp message with an image
        whatsapp_message = {
            "platform": "whatsapp",
            "content_type": "image",
            "user_id": "+1234567890",
            "text": "Check out this product!",
            "media_url": "https://example.com/images/product.jpg",
            "timestamp": datetime.now().isoformat()
        }
        
        # Process the message through the router
        result = message_router.route_message(whatsapp_message)
        
        # Verify the result contains all expected components
        self.assertIsNotNone(result.get('message_id'))
        self.assertIsNotNone(result.get('summary'))
        self.assertIsNotNone(result.get('intent'))
        self.assertIsNotNone(result.get('response'))
        self.assertIsNotNone(result.get('visual_tags'))
        
        # Verify the message was stored in the database
        message_id = result.get('message_id')
        message = db_connector.fetch_message(message_id)
        self.assertIsNotNone(message)
        self.assertEqual(message.get('platform'), 'whatsapp')
        
        # Verify visual tags were created
        visual_tags = db_connector.fetch_visual_tags(message_id)
        self.assertTrue(len(visual_tags) > 0)
    
    def test_instagram_video_flow(self):
        """Test the flow with an Instagram video message"""
        # Create a sample Instagram message with a video
        instagram_message = {
            "platform": "instagram",
            "content_type": "video",
            "user_id": "user123",
            "caption": "My new product demo video",
            "media_url": "https://example.com/videos/product_demo.mp4",
            "timestamp": datetime.now().isoformat()
        }
        
        # Process the message through the router
        result = message_router.route_message(instagram_message)
        
        # Verify the result contains all expected components
        self.assertIsNotNone(result.get('message_id'))
        self.assertIsNotNone(result.get('summary'))
        self.assertIsNotNone(result.get('intent'))
        self.assertIsNotNone(result.get('response'))
        self.assertIsNotNone(result.get('visual_tags'))
        
        # Verify the message was stored in the database
        message_id = result.get('message_id')
        message = db_connector.fetch_message(message_id)
        self.assertIsNotNone(message)
        self.assertEqual(message.get('platform'), 'instagram')
        
        # Verify visual tags were created
        visual_tags = db_connector.fetch_visual_tags(message_id)
        self.assertTrue(len(visual_tags) > 0)

if __name__ == '__main__':
    unittest.main()
