#!/usr/bin/env python
"""
Training script for the RL agent
"""

import os
import sys
import json
import sqlite3
import numpy as np
from datetime import datetime

# Add the parent directory to the path so we can import the modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core import db_connector
from agents.nilesh_rlagent.adapter import process as rl_decision

def train_rl_agent(epochs=10):
    """Train the RL agent using historical data"""
    print(f"\n===== TRAINING RL AGENT FOR {epochs} EPOCHS =====\n")
    
    # Connect to the database
    conn = sqlite3.connect(db_connector.DB_PATH)
    c = conn.cursor()
    
    # Get all message IDs with feedback
    c.execute("""
    SELECT m.message_id, f.user_rating, f.feedback_text
    FROM messages m
    JOIN feedback f ON m.message_id = f.message_id
    ORDER BY m.timestamp
    """)
    
    training_data = c.fetchall()
    conn.close()
    
    if not training_data:
        print("No training data available. Please run the demo first to generate data.")
        return
    
    print(f"Found {len(training_data)} messages with feedback for training.")
    
    # Training loop
    for epoch in range(epochs):
        print(f"\nEpoch {epoch+1}/{epochs}")
        total_reward = 0
        
        for message_id, user_rating, feedback_text in training_data:
            # Get the current RL state for this message
            result = rl_decision(message_id)
            
            # Update the reward based on user feedback
            reward = float(user_rating) / 5.0  # Normalize to [0, 1]
            
            # Update the RL state with the new reward
            db_connector.update_rl_state({
                "state_id": result.get("state_id"),
                "reward": reward
            })
            
            total_reward += reward
        
        avg_reward = total_reward / len(training_data) if training_data else 0
        print(f"Average reward: {avg_reward:.4f}")
    
    print("\nTraining complete!")

def evaluate_rl_agent():
    """Evaluate the RL agent on test data"""
    print("\n===== EVALUATING RL AGENT =====\n")
    
    # Connect to the database
    conn = sqlite3.connect(db_connector.DB_PATH)
    c = conn.cursor()
    
    # Get the latest 10 messages
    c.execute("""
    SELECT message_id
    FROM messages
    ORDER BY timestamp DESC
    LIMIT 10
    """)
    
    test_messages = c.fetchall()
    conn.close()
    
    if not test_messages:
        print("No test messages available. Please run the demo first to generate data.")
        return
    
    print(f"Evaluating on {len(test_messages)} test messages.")
    
    for message_id, in test_messages:
        # Get message data from database
        conn = sqlite3.connect(db_connector.DB_PATH)
        c = conn.cursor()
        
        # Get message data
        c.execute("SELECT * FROM messages WHERE message_id = ?", (message_id,))
        message_data = c.fetchone()
        
        # Get metrics data
        c.execute("SELECT * FROM cognitive_metrics WHERE message_id = ?", (message_id,))
        metrics_data = c.fetchone()
        
        # Get response data
        c.execute("SELECT * FROM responses WHERE message_id = ?", (message_id,))
        response_data = c.fetchone()
        
        conn.close()
        
        if not message_data or not metrics_data or not response_data:
            print(f"\nSkipping message ID: {message_id} - incomplete data")
            continue
        
        # Prepare data for RL decision
        data = {
            'message': {
                'message_id': message_id,
                'message_text': message_data[4],  # Assuming message_text is at index 4
                'content_type': message_data[3],  # Assuming content_type is at index 3
                'platform': message_data[2]       # Assuming platform is at index 2
            },
            'response': {
                'response_text': response_data[2]  # Assuming response_text is at index 2
            },
            'metrics': {
                'overall_score': metrics_data[5],  # Assuming overall_score is at index 5
                'relevance': 0.5,                 # Placeholder values
                'coherence': 0.5,
                'sentiment': 0.5,
                'engagement': 0.5
            }
        }
        
        # Get the RL decision for this message
        result = rl_decision(data)
        
        print(f"\nMessage ID: {message_id}")
        print(f"State: {result.get('state')}")
        print(f"Action: {result.get('action')}")
        print(f"Predicted reward: {result.get('reward'):.4f}")

if __name__ == "__main__":
    # Train the RL agent
    train_rl_agent(epochs=5)
    
    # Evaluate the RL agent
    evaluate_rl_agent()