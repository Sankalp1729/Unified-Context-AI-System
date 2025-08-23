"""
Configuration settings for the Unified Context AI System
"""

# Database configuration
DB_NAME = "unified_context.db"
DB_PATH = DB_NAME  # For SQLite, this is just the filename

# API Keys (in production, these should be loaded from environment variables)
API_KEYS = {
    "openai": "YOUR_OPENAI_API_KEY",
    "azure": "YOUR_AZURE_API_KEY",
    "google": "YOUR_GOOGLE_API_KEY"
}

# Platform configurations
PLATFORM_CONFIGS = {
    "email": {
        "smtp_server": "smtp.example.com",
        "smtp_port": 587,
        "username": "your_email@example.com",
        "password": "your_password"  # In production, use environment variables
    },
    "whatsapp": {
        "api_url": "https://api.whatsapp.com/v1/",
        "phone_number": "+1234567890"
    },
    "instagram": {
        "api_url": "https://graph.instagram.com/v1/",
        "account_id": "your_instagram_account_id"
    }
}

# Agent configurations
AGENT_CONFIGS = {
    "seeya_summarizer": {
        "model": "gpt-4",
        "temperature": 0.3,
        "max_tokens": 100
    },
    "shantanu_insightcore": {
        "model": "gpt-4",
        "temperature": 0.2,
        "max_tokens": 50,
        "memory_size": 100  # Number of past interactions to consider
    },
    "noopur_responder": {
        "model": "gpt-4",
        "temperature": 0.7,
        "max_tokens": 300
    },
    "atharva_visualmemory": {
        "model": "clip",
        "confidence_threshold": 0.7
    },
    "sankalp_cognitiveagent": {
        "metrics": ["relevance", "coherence", "sentiment", "engagement"],
        "scoring_model": "gpt-4"
    },
    "yash_agentsynth": {
        "dataset_size": 100,
        "variation_factor": 0.2
    },
    "nilesh_rlagent": {
        "learning_rate": 0.01,
        "discount_factor": 0.9,
        "exploration_rate": 0.1
    },
    "parth_ingestionagent": {
        "supported_platforms": ["email", "whatsapp", "instagram"],
        "supported_content_types": ["text", "image", "video", "audio"]
    }
}

# Dashboard configuration
DASHBOARD_CONFIG = {
    "port": 8080,
    "host": "localhost",
    "debug": True,
    "refresh_interval": 60  # seconds
}

# Logging configuration
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": "unified_context_ai.log"
}