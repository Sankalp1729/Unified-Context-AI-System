import numpy as np
import json
import sqlite3
from datetime import datetime
from typing import Dict, List, Tuple, Any
from pathlib import Path

class FeedbackQLearning:
    def __init__(self, learning_rate: float = 0.1, discount_factor: float = 0.9):
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.q_table: Dict[str, Dict[str, float]] = {}
        self.state_history: List[Tuple[str, str, float]] = []
        self.db_path = 'feedback_rl.db'
        self._setup_database()

    def _setup_database(self):
        """Initialize SQLite database for storing Q-learning data"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Create tables for Q-values and state history
        c.execute('''
            CREATE TABLE IF NOT EXISTS q_values (
                state TEXT,
                action TEXT,
                q_value REAL,
                updated_at DATETIME,
                PRIMARY KEY (state, action)
            )
        ''')
        
        c.execute('''
            CREATE TABLE IF NOT EXISTS state_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                state TEXT,
                action TEXT,
                reward REAL,
                timestamp DATETIME
            )
        ''')
        
        conn.commit()
        conn.close()

    def _load_q_table(self):
        """Load Q-table from database"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('SELECT state, action, q_value FROM q_values')
        rows = c.fetchall()
        
        self.q_table = {}
        for state, action, q_value in rows:
            if state not in self.q_table:
                self.q_table[state] = {}
            self.q_table[state][action] = q_value
        
        conn.close()

    def _save_q_value(self, state: str, action: str, q_value: float):
        """Save Q-value to database"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('''
            INSERT OR REPLACE INTO q_values (state, action, q_value, updated_at)
            VALUES (?, ?, ?, ?)
        ''', (state, action, q_value, datetime.now()))
        conn.commit()
        conn.close()

    def get_state_representation(self, data_stats: Dict[str, Any]) -> str:
        """Convert data statistics into a state representation"""
        # Discretize continuous values for state representation
        state_parts = []
        
        for field, stats in data_stats.items():
            if 'mean' in stats:
                # Discretize mean into ranges
                mean_range = f"{field}_mean_{int(stats['mean'] / 1000) * 1000}"
                state_parts.append(mean_range)
            
            if 'std' in stats:
                # Discretize standard deviation into ranges
                std_range = f"{field}_std_{int(stats['std'] / 100) * 100}"
                state_parts.append(std_range)
            
            if 'category_balance' in stats:
                # Include categorical distribution
                cat_dist = '_'.join(
                    f"{k}_{int(v * 10)}"
                    for k, v in sorted(stats['category_balance'].items())
                )
                state_parts.append(f"{field}_cat_{cat_dist}")
        
        return "|".join(sorted(state_parts))

    def get_action(self, state: str) -> Tuple[str, float]:
        """Get the best action for the current state"""
        self._load_q_table()
        
        if state not in self.q_table:
            self.q_table[state] = {
                'adjust_mean': 0.0,
                'adjust_std': 0.0,
                'adjust_categories': 0.0,
                'no_change': 0.0
            }
        
        # Get action with highest Q-value
        actions = self.q_table[state]
        best_action = max(actions.items(), key=lambda x: x[1])
        
        return best_action[0], best_action[1]

    def update(self, state: str, action: str, reward: float):
        """Update Q-values based on feedback"""
        self._load_q_table()
        
        if state not in self.q_table:
            self.q_table[state] = {
                'adjust_mean': 0.0,
                'adjust_std': 0.0,
                'adjust_categories': 0.0,
                'no_change': 0.0
            }
        
        # Q-learning update
        current_q = self.q_table[state][action]
        max_next_q = max(self.q_table[state].values())
        
        new_q = current_q + self.learning_rate * (
            reward + self.discount_factor * max_next_q - current_q
        )
        
        # Update Q-value in memory and database
        self.q_table[state][action] = new_q
        self._save_q_value(state, action, new_q)
        
        # Record state history
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('''
            INSERT INTO state_history (state, action, reward, timestamp)
            VALUES (?, ?, ?, ?)
        ''', (state, action, reward, datetime.now()))
        conn.commit()
        conn.close()

    def get_learning_metrics(self) -> Dict[str, Any]:
        """Get metrics about the agent's learning progress"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Get total number of state-action pairs
        c.execute('SELECT COUNT(*) FROM q_values')
        total_pairs = c.fetchone()[0]
        
        # Get average Q-value
        c.execute('SELECT AVG(q_value) FROM q_values')
        avg_q_value = c.fetchone()[0]
        
        # Get recent rewards
        c.execute('''
            SELECT reward FROM state_history
            ORDER BY timestamp DESC LIMIT 100
        ''')
        recent_rewards = [row[0] for row in c.fetchall()]
        
        conn.close()
        
        return {
            'total_state_actions': total_pairs,
            'average_q_value': avg_q_value if avg_q_value else 0.0,
            'recent_reward_mean': np.mean(recent_rewards) if recent_rewards else 0.0,
            'recent_reward_std': np.std(recent_rewards) if recent_rewards else 0.0
        }

    def export_knowledge(self, filepath: str):
        """Export Q-table and learning history to a file"""
        self._load_q_table()
        
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('SELECT * FROM state_history ORDER BY timestamp DESC LIMIT 1000')
        history = [
            {
                'state': row[1],
                'action': row[2],
                'reward': row[3],
                'timestamp': row[4]
            }
            for row in c.fetchall()
        ]
        conn.close()
        
        knowledge = {
            'q_table': self.q_table,
            'learning_rate': self.learning_rate,
            'discount_factor': self.discount_factor,
            'history': history,
            'metrics': self.get_learning_metrics()
        }
        
        with open(filepath, 'w') as f:
            json.dump(knowledge, f, indent=2)

    def import_knowledge(self, filepath: str):
        """Import Q-table and learning history from a file"""
        with open(filepath, 'r') as f:
            knowledge = json.load(f)
        
        self.q_table = knowledge['q_table']
        self.learning_rate = knowledge['learning_rate']
        self.discount_factor = knowledge['discount_factor']
        
        # Save imported Q-values to database
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        for state, actions in self.q_table.items():
            for action, q_value in actions.items():
                c.execute('''
                    INSERT OR REPLACE INTO q_values (state, action, q_value, updated_at)
                    VALUES (?, ?, ?, ?)
                ''', (state, action, q_value, datetime.now()))
        
        conn.commit()
        conn.close()