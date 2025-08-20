"""
Atharva Visual Memory Agent Adapter
Responsible for processing and tagging images and videos
"""

from core import db_connector
from core import config

def process(data):
    """
    Visual Memory Agent Adapter
    Processes images and videos to extract semantic tags.
    
    Args:
        data (dict): Contains message_id and media_url
        
    Returns:
        dict: The extracted visual tags
    """
    # Extract the necessary data
    message_id = data.get('message_id', '')
    media_url = data.get('media_url', '')
    
    # Skip processing if no media URL is provided
    if not media_url:
        print(f"Warning: No media URL provided for message {message_id}")
        return None
    
    print(f"Processing visual content for message {message_id}: {media_url}")
    
    # In a real implementation, this would use a vision model to analyze the image/video
    # For now, we'll use placeholder tags based on the URL
    tags = ["image", "content"]
    
    if "person" in media_url.lower():
        tags.append("person")
    if "nature" in media_url.lower():
        tags.append("nature")
    if "product" in media_url.lower():
        tags.append("product")
    if "review" in media_url.lower():
        tags.append("review")
    
    print(f"Generated tags: {tags}")
    
    return {
        "agent": "atharva_visualmemory",
        "media_url": media_url,
        "tags": tags,
        "confidence": 0.8
    }
