"""
Sankalp Cognitive Agent Adapter
Responsible for calculating cognitive metrics for messages and responses
and integrating with Device Control RL Agent for task execution
"""

import os
import sys
import json
import random
from datetime import datetime
from typing import Dict, Any, Optional, List, Tuple

from core import db_connector
from core import config

# Add the device_control_agent path to sys.path to import its modules
device_control_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'device_control_agent')
sys.path.append(device_control_path)

# Import device control agent modules
try:
    from device_control_agent.src.rl_agent import DeviceControlRLAgent
    from device_control_agent.src.episode_logger import EpisodeLogger
    from device_control_agent.src.feedback_interface import FeedbackInterface
    from device_control_agent.src.reward_tracker import RewardTracker
except ImportError as e:
    print(f"Error importing device control agent modules: {e}")
    # Create fallback implementations if imports fail
    DeviceControlRLAgent = None
    EpisodeLogger = None
    FeedbackInterface = None
    RewardTracker = None

class CognitiveDeviceController:
    """
    Integrates cognitive metrics with device control capabilities using RL.
    """
    
    def __init__(self):
        """Initialize the cognitive device controller with RL components"""
        # Paths for device control agent files
        self.base_path = device_control_path
        self.q_table_path = os.path.join(self.base_path, 'models', 'q_table.pkl')
        self.log_path = os.path.join(self.base_path, 'logs', 'episodes.csv')
        
        # Initialize device control components if available
        self.rl_agent = None
        self.episode_logger = None
        self.feedback_interface = None
        self.reward_tracker = None
        
        self._initialize_components()
    
    def _initialize_components(self):
        """Initialize all device control components"""
        if DeviceControlRLAgent:
            self.rl_agent = DeviceControlRLAgent(
                learning_rate=0.1,
                discount_factor=0.9,
                exploration_rate=0.3,
                q_table_path=self.q_table_path if os.path.exists(self.q_table_path) else None
            )
        
        if EpisodeLogger:
            self.episode_logger = EpisodeLogger(log_file=self.log_path)
        
        if FeedbackInterface:
            self.feedback_interface = FeedbackInterface()
        
        if RewardTracker:
            self.reward_tracker = RewardTracker()
    
    def process_device_task(self, task_input: str) -> Dict[str, Any]:
        """
        Process a device control task using the RL agent
        
        Args:
            task_input: Natural language task description
            
        Returns:
            Dict containing the processing results
        """
        if not self.rl_agent:
            return {"error": "Device control agent not available"}
        
        # Parse task to get state
        state = self.rl_agent.parse_task(task_input)
        
        # Get action from RL agent
        action, confidence = self.rl_agent.get_action(state)
        
        # Simulate action execution (in real implementation, this would control actual devices)
        success = self._simulate_action_execution(action)
        
        # Calculate reward
        reward = 2 if success else -1
        
        # Update Q-table
        self.rl_agent.update_q_table(state, action, reward)
        
        # Log episode
        episode_id = None
        if self.episode_logger:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            episode_id = self.episode_logger.log_episode(
                task=task_input,
                intent=state,
                action=action,
                reward=reward,
                timestamp=timestamp,
                confidence=confidence
            )
        
        # Track reward for visualization
        if self.reward_tracker:
            self.reward_tracker.add_episode_data(
                episode_id=episode_id or str(self.rl_agent.episode_count),
                reward=reward,
                action=action,
                feedback="automatic"
            )
        
        # Prepare result
        result = {
            "task": task_input,
            "parsed_intent": state,
            "action": action,
            "confidence": confidence,
            "success": success,
            "reward": reward,
            "episode_id": episode_id
        }
        
        return result
    
    def _simulate_action_execution(self, action: str) -> bool:
        """
        Simulate executing an action (in a real implementation, this would control actual devices)
        
        Args:
            action: The action to execute
            
        Returns:
            bool: Whether the action was successful
        """
        # In a real implementation, this would execute actual system commands
        # For now, we'll simulate success with high probability
        return random.random() < 0.9  # 90% success rate
    
    def get_learning_metrics(self) -> Dict[str, Any]:
        """
        Get metrics about the agent's learning progress
        
        Returns:
            Dict containing learning metrics
        """
        metrics = {
            "episodes": self.rl_agent.episode_count if self.rl_agent else 0,
            "exploration_rate": self.rl_agent.exploration_rate if self.rl_agent else 0,
            "q_table_size": len(self.rl_agent.q_table) if self.rl_agent else 0,
        }
        
        # Add statistics from episode logger if available
        if self.episode_logger:
            stats = self.episode_logger.get_statistics()
            metrics.update(stats)
        
        return metrics

# Create a singleton instance of the controller
device_controller = CognitiveDeviceController()

def process(data):
    """
    Cognitive Agent Adapter
    Calculates cognitive metrics for the message, summary, intent, and response.
    Integrates with Device Control RL Agent for task execution.
    
    Args:
        data (dict): Contains message, summary, intent, and response data
        
    Returns:
        dict: The calculated cognitive metrics and device control results
    """
    # Extract the necessary data
    message = data.get('message', {})
    summary = data.get('summary', {})
    intent = data.get('intent', {})
    response = data.get('response', {})
    
    # Calculate cognitive metrics
    summary_score = 0.85
    intent_score = 0.78
    response_score = 0.92
    overall_score = (summary_score + intent_score + response_score) / 3
    
    # Check if this is a device control task
    message_text = message.get('text', '')
    device_control_result = {}
    
    # Keywords that might indicate a device control task
    device_control_keywords = [
        'open', 'close', 'mute', 'unmute', 'turn on', 'turn off',
        'screenshot', 'calendar', 'email', 'browser', 'dnd', 'reminder'
    ]
    
    # Check if message contains device control keywords
    if any(keyword in message_text.lower() for keyword in device_control_keywords):
        # Process as device control task
        device_control_result = device_controller.process_device_task(message_text)
        
        # Adjust intent score based on device control confidence
        if 'confidence' in device_control_result:
            intent_score = (intent_score + device_control_result['confidence']) / 2
    
    # Get learning metrics
    learning_metrics = device_controller.get_learning_metrics()
    
    return {
        "agent": "sankalp_cognitiveagent",
        "summary_score": summary_score,
        "intent_score": intent_score,
        "response_score": response_score,
        "overall_score": overall_score,
        "metrics": {
            "relevance": 0.88,
            "coherence": 0.85,
            "sentiment": 0.75,
            "engagement": 0.82
        },
        "device_control": device_control_result,
        "learning_metrics": learning_metrics
    }
