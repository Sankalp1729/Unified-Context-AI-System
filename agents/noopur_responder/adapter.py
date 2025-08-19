"""
Noopur Responder Agent Adapter
Responsible for generating context-aware responses
"""

from core import db_connector
from core import config

def process(data):
    """
    Responder Agent Adapter
    Generates a context-aware response based on the message, summary, and intent.
    
    Args:
        data (dict): Contains message, summary, and intent data
        
    Returns:
        dict: The generated response
    """
    # Extract the necessary data
    message = data.get('message', {})
    summary = data.get('summary', {})
    intent = data.get('intent', {})
    
    message_text = message.get('message_text', '')
    intent_type = intent.get('intent', 'information')
    
    # In a real implementation, this would use a language model to generate a response
    # For now, we'll use a simple template-based approach as a placeholder
    response = "Thank you for your message."
    
    if intent_type == 'question':
        response = f"In response to your question, I'd like to provide some information about {message_text[:30]}..."
    elif intent_type == 'support_request':
        response = f"I understand you need help with {message_text[:30]}... Our support team will assist you shortly."
    elif intent_type == 'purchase_intent':
        response = f"Thank you for your interest in purchasing {message_text[:30]}... Here are some options for you."
    else:
        response = f"Thank you for sharing about {message_text[:30]}... Is there anything specific you'd like to know?"
    
    return {
        "agent": "noopur_responder",
        "response": response,
        "tone": "helpful"
    }
