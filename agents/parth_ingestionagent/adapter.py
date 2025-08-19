"""
Parth Ingestion Agent Adapter
Responsible for normalizing messages from different platforms
"""

from core import db_connector
from core import config

def process(raw_message):
    """
    Ingestion Agent Adapter
    Normalizes messages from different platforms (email, WhatsApp, Instagram).
    
    Args:
        raw_message (dict): The raw message from the platform API
        
    Returns:
        dict: The normalized message
    """
    # Extract the platform
    platform = None
    content_type = 'text'
    
    # Determine platform from message structure
    if 'from' in raw_message and 'to' in raw_message and 'subject' in raw_message:
        platform = 'email'
    elif 'sender' in raw_message and 'recipient' in raw_message:
        platform = 'whatsapp'
    elif 'user' in raw_message and 'post_type' in raw_message:
        platform = 'instagram'
    else:
        platform = raw_message.get('platform', 'unknown')
    
    # Normalize the message based on the platform
    normalized = {
        "user_id": raw_message.get('user_id', 'unknown'),
        "platform": platform,
        "content_type": content_type,
        "message_text": "",
        "media_urls": []
    }
    
    # Handle different platforms
    if platform == 'email':
        normalized["message_text"] = raw_message.get('body', '')
        # Extract attachments as media URLs
        if 'attachments' in raw_message and raw_message['attachments']:
            normalized["media_urls"] = [att.get('url') for att in raw_message.get('attachments', [])]
            if any(normalized["media_urls"]):
                content_type = 'attachment'
    
    elif platform == 'whatsapp':
        normalized["message_text"] = raw_message.get('text', '')
        # Extract media URLs from WhatsApp format
        if 'media' in raw_message and raw_message['media']:
            media = raw_message['media']
            content_type = media.get('type', 'text')
            if 'url' in media:
                normalized["media_urls"] = [media['url']]
    
    elif platform == 'instagram':
        normalized["message_text"] = raw_message.get('content', '')
        # Extract media URLs from Instagram format
        if 'media' in raw_message and raw_message['media']:
            media_list = raw_message['media']
            if media_list and isinstance(media_list, list):
                content_type = media_list[0].get('type', 'text')
                normalized["media_urls"] = [item['url'] for item in media_list if 'url' in item]
    
    else:
        # Default handling for unknown platforms
        normalized["message_text"] = str(raw_message)
        
    # Update content_type in the normalized message
    normalized["content_type"] = content_type
    
    # Add message_id from the original message or generate a new one
    normalized["message_id"] = raw_message.get('message_id', f"{platform}_{id(raw_message)}")
    
    return normalized
