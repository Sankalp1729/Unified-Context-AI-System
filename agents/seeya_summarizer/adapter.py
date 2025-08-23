"""
Seeya Summarizer Agent Adapter
Responsible for generating summaries from raw messages
"""

import uuid
from core import db_connector
from core import config

def process(message):
    """
    Summarizer Agent Adapter
    Produces a short summary from the input text.
    
    Args:
        message (dict): The normalized message from the ingestion agent
        
    Returns:
        dict: The summary output with category
    """
    # Extract the message text
    message_text = message.get('message_text', '')
    
    # In a real implementation, this would use a language model to generate a summary
    # For now, we'll use a simple truncation as a placeholder
    summary = f"Summary: {message_text[:100]}..."
    
    # Determine a basic category based on content
    # In a real implementation, this would use more sophisticated classification
    category = 'general'
    if 'question' in message_text.lower() or '?' in message_text:
        category = 'question'
    elif 'help' in message_text.lower() or 'support' in message_text.lower():
        category = 'support'
    elif 'buy' in message_text.lower() or 'purchase' in message_text.lower():
        category = 'purchase'
    
    return {
        "agent": "seeya_summarizer",
        "output": summary,
        "category": category
    }
