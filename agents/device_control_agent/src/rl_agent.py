import numpy as np
import pandas as pd
import random
import pickle
import os
import json
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional

class DeviceControlRLAgent:
    """
    A Reinforcement Learning agent for device control using Q-Learning.
    
    This agent learns to map task intents to appropriate device control actions
    through Q-Learning, improving based on rewards and user feedback.
    """
    
    def __init__(self, 
                 learning_rate: float = 0.1, 
                 discount_factor: float = 0.9, 
                 exploration_rate: float = 0.3,
                 exploration_decay: float = 0.995,
                 min_exploration_rate: float = 0.05,
                 q_table_path: str = None):
        """
        Initialize the RL agent with learning parameters.
        
        Args:
            learning_rate: Alpha - how much to update Q-values from new experiences
            discount_factor: Gamma - importance of future rewards vs immediate rewards
            exploration_rate: Epsilon - probability of taking random action vs exploiting
            exploration_decay: Rate at which exploration decreases over time
            min_exploration_rate: Minimum exploration rate
            q_table_path: Path to load existing Q-table from
        """
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.exploration_rate = exploration_rate
        self.exploration_decay = exploration_decay
        self.min_exploration_rate = min_exploration_rate
        
        # Initialize or load Q-table
        self.q_table = {}
        if q_table_path and os.path.exists(q_table_path):
            self.load_q_table(q_table_path)
        else:
            # Initialize with some common tasks and actions
            self._initialize_q_table()
        
        # Track episodes and total rewards for learning curve
        self.episode_count = 0
        self.episode_rewards = []
        
    def _initialize_q_table(self):
        """
        Initialize Q-table with some common tasks and actions with small random values.
        """
        # Define common states (task intents)
        common_states = [
            'open_calendar', 'check_email', 'open_gmail', 'mute_audio', 'unmute_audio',
            'turn_on_dnd', 'turn_off_dnd', 'take_screenshot', 'open_file', 'close_file',
            'open_browser', 'search_web', 'set_reminder', 'start_meeting', 'end_meeting'
        ]
        
        # Define common actions
        common_actions = [
            'calendar.exe', 'outlook.exe', 'gmail.com', 'mute_system_audio',
            'unmute_system_audio', 'enable_dnd_mode', 'disable_dnd_mode', 
            'capture_screenshot', 'file_explorer.exe', 'close_current_window',
            'chrome.exe', 'search_query', 'set_system_reminder', 'teams.exe', 'zoom.exe'
        ]
        
        # Initialize Q-table with small random values
        for state in common_states:
            self.q_table[state] = {}
            for action in common_actions:
                # Initialize with small random values to break ties
                # Higher values for semantically related actions
                if self._is_semantically_related(state, action):
                    self.q_table[state][action] = random.uniform(0.1, 0.3)
                else:
                    self.q_table[state][action] = random.uniform(0.0, 0.1)
    
    def _is_semantically_related(self, state: str, action: str) -> bool:
        """
        Check if a state and action are semantically related based on keywords.
        
        Args:
            state: The task intent state
            action: The system action
            
        Returns:
            bool: True if semantically related, False otherwise
        """
        # Define semantic relationships between states and actions
        semantic_map = {
            'open_calendar': ['calendar.exe'],
            'check_email': ['outlook.exe', 'gmail.com'],
            'open_gmail': ['gmail.com'],
            'mute_audio': ['mute_system_audio'],
            'unmute_audio': ['unmute_system_audio'],
            'turn_on_dnd': ['enable_dnd_mode'],
            'turn_off_dnd': ['disable_dnd_mode'],
            'take_screenshot': ['capture_screenshot'],
            'open_file': ['file_explorer.exe'],
            'close_file': ['close_current_window'],
            'open_browser': ['chrome.exe'],
            'search_web': ['chrome.exe', 'search_query'],
            'set_reminder': ['set_system_reminder'],
            'start_meeting': ['teams.exe', 'zoom.exe'],
            'end_meeting': ['close_current_window']
        }
        
        if state in semantic_map and action in semantic_map[state]:
            return True
        return False
    
    def parse_task(self, task_input: str) -> str:
        """
        Parse a natural language task input into a standardized state representation.
        
        Args:
            task_input: Natural language task description
            
        Returns:
            str: Standardized state representation
        """
        # Convert to lowercase for case-insensitive matching
        task_lower = task_input.lower()
        
        # Define keyword mappings to states
        keyword_to_state = {
            'calendar': 'open_calendar',
            'schedule': 'open_calendar',
            'email': 'check_email',
            'gmail': 'open_gmail',
            'mute': 'mute_audio',
            'silence': 'mute_audio',
            'unmute': 'unmute_audio',
            'volume': 'unmute_audio',
            'dnd': 'turn_on_dnd',
            'do not disturb': 'turn_on_dnd',
            'focus': 'turn_on_dnd',
            'screenshot': 'take_screenshot',
            'capture': 'take_screenshot',
            'open file': 'open_file',
            'document': 'open_file',
            'close': 'close_file',
            'browser': 'open_browser',
            'chrome': 'open_browser',
            'search': 'search_web',
            'google': 'search_web',
            'reminder': 'set_reminder',
            'meeting': 'start_meeting',
            'call': 'start_meeting',
            'end meeting': 'end_meeting',
            'hang up': 'end_meeting'
        }
        
        # Check for keyword matches
        for keyword, state in keyword_to_state.items():
            if keyword in task_lower:
                return state
        
        # If no match found, return a default state
        return 'unknown_task'
    
    def get_action(self, state: str, explore: bool = True) -> Tuple[str, float]:
        """
        Select an action for the given state using epsilon-greedy policy.
        
        Args:
            state: The current state (task intent)
            explore: Whether to use exploration (epsilon-greedy) or pure exploitation
            
        Returns:
            Tuple[str, float]: Selected action and its confidence score
        """
        # Add state to Q-table if not present
        if state not in self.q_table:
            self.q_table[state] = {}
            # Initialize with common actions
            common_actions = [
                'calendar.exe', 'outlook.exe', 'gmail.com', 'mute_system_audio',
                'unmute_system_audio', 'enable_dnd_mode', 'disable_dnd_mode', 
                'capture_screenshot', 'file_explorer.exe', 'close_current_window',
                'chrome.exe', 'search_query', 'set_system_reminder', 'teams.exe', 'zoom.exe'
            ]
            for action in common_actions:
                self.q_table[state][action] = random.uniform(0.0, 0.1)
        
        # Exploration: random action
        if explore and random.random() < self.exploration_rate:
            action = random.choice(list(self.q_table[state].keys()))
            confidence = self.q_table[state][action]
            return action, confidence
        
        # Exploitation: best action
        else:
            # If no actions available, add some
            if not self.q_table[state]:
                common_actions = [
                    'calendar.exe', 'outlook.exe', 'gmail.com', 'mute_system_audio',
                    'unmute_system_audio', 'enable_dnd_mode', 'disable_dnd_mode', 
                    'capture_screenshot', 'file_explorer.exe', 'close_current_window',
                    'chrome.exe', 'search_query', 'set_system_reminder', 'teams.exe', 'zoom.exe'
                ]
                for action in common_actions:
                    self.q_table[state][action] = random.uniform(0.0, 0.1)
            
            # Get action with highest Q-value
            action = max(self.q_table[state], key=self.q_table[state].get)
            confidence = self.q_table[state][action]
            return action, confidence
    
    def update_q_value(self, state: str, action: str, reward: float, next_state: str = None):
        """
        Update Q-value for a state-action pair using the Q-learning update rule.
        
        Args:
            state: Current state
            action: Action taken
            reward: Reward received
            next_state: Next state (if available)
        """
        # Add state to Q-table if not present
        if state not in self.q_table:
            self.q_table[state] = {}
        
        # Add action to state if not present
        if action not in self.q_table[state]:
            self.q_table[state][action] = 0.0
        
        # Q-learning update rule
        if next_state:
            # Add next_state to Q-table if not present
            if next_state not in self.q_table:
                self.q_table[next_state] = {}
            
            # If next_state has no actions, add some
            if not self.q_table[next_state]:
                common_actions = [
                    'calendar.exe', 'outlook.exe', 'gmail.com', 'mute_system_audio',
                    'unmute_system_audio', 'enable_dnd_mode', 'disable_dnd_mode', 
                    'capture_screenshot', 'file_explorer.exe', 'close_current_window',
                    'chrome.exe', 'search_query', 'set_system_reminder', 'teams.exe', 'zoom.exe'
                ]
                for a in common_actions:
                    self.q_table[next_state][a] = random.uniform(0.0, 0.1)
            
            # Get max Q-value for next state
            max_next_q = max(self.q_table[next_state].values()) if self.q_table[next_state] else 0
            
            # Q-learning update with next state
            self.q_table[state][action] += self.learning_rate * (
                reward + self.discount_factor * max_next_q - self.q_table[state][action]
            )
        else:
            # Q-learning update without next state (terminal state)
            self.q_table[state][action] += self.learning_rate * (
                reward - self.q_table[state][action]
            )
    
    def process_feedback(self, state: str, action: str, feedback: str):
        """
        Process user feedback and update Q-values accordingly.
        
        Args:
            state: The state (task intent)
            action: The action taken
            feedback: User feedback ('thumbs_up', 'thumbs_down', or 'wrong_category')
        """
        if feedback == 'thumbs_up':
            # Positive feedback: +2 reward
            self.update_q_value(state, action, 2.0)
        elif feedback == 'thumbs_down':
            # Negative feedback: -2 reward
            self.update_q_value(state, action, -2.0)
        elif feedback == 'wrong_category':
            # Wrong category: -1 reward
            self.update_q_value(state, action, -1.0)
    
    def suggest_next_action(self, current_state: str) -> Tuple[str, str, float]:
        """
        Suggest a follow-up action after completing a task.
        
        Args:
            current_state: The current state (completed task)
            
        Returns:
            Tuple[str, str, float]: Next suggested state, action, and confidence
        """
        # Define common follow-up tasks
        follow_ups = {
            'open_calendar': ['set_reminder', 'start_meeting'],
            'check_email': ['open_file', 'search_web'],
            'open_gmail': ['check_email', 'search_web'],
            'mute_audio': ['turn_on_dnd', 'take_screenshot'],
            'unmute_audio': ['turn_off_dnd', 'start_meeting'],
            'turn_on_dnd': ['mute_audio', 'take_screenshot'],
            'turn_off_dnd': ['unmute_audio', 'check_email'],
            'take_screenshot': ['open_file', 'search_web'],
            'open_file': ['close_file', 'take_screenshot'],
            'close_file': ['open_file', 'search_web'],
            'open_browser': ['search_web', 'check_email'],
            'search_web': ['open_file', 'take_screenshot'],
            'set_reminder': ['open_calendar', 'start_meeting'],
            'start_meeting': ['mute_audio', 'turn_on_dnd'],
            'end_meeting': ['unmute_audio', 'turn_off_dnd']
        }
        
        # Get potential follow-up states
        potential_next_states = follow_ups.get(current_state, ['open_calendar', 'check_email'])
        
        # Select a follow-up state
        next_state = random.choice(potential_next_states)
        
        # Get action for the follow-up state
        next_action, confidence = self.get_action(next_state, explore=False)
        
        return next_state, next_action, confidence
    
    def complete_episode(self, total_reward: float):
        """
        Complete an episode and update learning parameters.
        
        Args:
            total_reward: Total reward accumulated in the episode
        """
        self.episode_count += 1
        self.episode_rewards.append(total_reward)
        
        # Decay exploration rate
        self.exploration_rate = max(
            self.min_exploration_rate,
            self.exploration_rate * self.exploration_decay
        )
    
    def save_q_table(self, file_path: str):
        """
        Save the Q-table to a file.
        
        Args:
            file_path: Path to save the Q-table
        """
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        # Save as pickle file
        with open(file_path, 'wb') as f:
            pickle.dump(self.q_table, f)
    
    def load_q_table(self, file_path: str):
        """
        Load the Q-table from a file.
        
        Args:
            file_path: Path to load the Q-table from
        """
        if os.path.exists(file_path):
            with open(file_path, 'rb') as f:
                self.q_table = pickle.load(f)
    
    def export_q_table_csv(self, file_path: str):
        """
        Export the Q-table to a CSV file for analysis.
        
        Args:
            file_path: Path to save the CSV file
        """
        # Create a list to hold all rows
        rows = []
        
        # For each state and its actions
        for state in self.q_table:
            for action, q_value in self.q_table[state].items():
                rows.append({
                    'state': state,
                    'action': action,
                    'q_value': q_value
                })
        
        # Convert to DataFrame and save as CSV
        df = pd.DataFrame(rows)
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        # Save to CSV
        df.to_csv(file_path, index=False)
    
    def get_learning_curve_data(self) -> Dict[str, List]:
        """
        Get data for plotting the learning curve.
        
        Returns:
            Dict with episodes and rewards lists
        """
        return {
            'episodes': list(range(1, self.episode_count + 1)),
            'rewards': self.episode_rewards
        }
    
    def simulate_action(self, action: str) -> str:
        """
        Simulate executing an action (for demonstration purposes).
        
        Args:
            action: The action to simulate
            
        Returns:
            str: Result message
        """
        # In a real system, this would interface with actual system commands
        action_results = {
            'calendar.exe': "Opened calendar application",
            'outlook.exe': "Opened Outlook email client",
            'gmail.com': "Opened Gmail in default browser",
            'mute_system_audio': "System audio has been muted",
            'unmute_system_audio': "System audio has been unmuted",
            'enable_dnd_mode': "Do Not Disturb mode enabled",
            'disable_dnd_mode': "Do Not Disturb mode disabled",
            'capture_screenshot': "Screenshot captured and saved to desktop",
            'file_explorer.exe': "Opened File Explorer",
            'close_current_window': "Closed the current active window",
            'chrome.exe': "Opened Chrome browser",
            'search_query': "Performed web search",
            'set_system_reminder': "Set a system reminder",
            'teams.exe': "Opened Microsoft Teams",
            'zoom.exe': "Opened Zoom meeting application"
        }
        
        return action_results.get(action, f"Executed command: {action}")