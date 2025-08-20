import pandas as pd
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List

from agents.sankalp_cognitiveagent.data_engine import RealisticDataEngine
from agents.sankalp_cognitiveagent.rl_feedback import FeedbackQLearning
from agents.sankalp_cognitiveagent.scenario_generator import ScenarioGenerator, ScenarioConfig
from agents.sankalp_cognitiveagent.data_quality import DataQualityScorer, QualityMetrics

class AgentSynth:
    def __init__(self):
        self.data_engine = RealisticDataEngine()
        self.rl_agent = FeedbackQLearning()
        self.scenario_gen = ScenarioGenerator()
        self.quality_scorer = DataQualityScorer()
        self.current_scenario: Optional[ScenarioConfig] = None
        self.feedback_history: List[Dict[str, Any]] = []

    def generate_data(self, size: int, scenario_name: Optional[str] = None) -> pd.DataFrame:
        """Generate synthetic data with optional scenario"""
        # Get scenario configuration if specified
        if scenario_name:
            self.current_scenario = self.scenario_gen.get_scenario(scenario_name)

        # Get current state and best action from RL agent
        current_state = self.rl_agent.get_state_representation(
            {field: dist.params for field, dist in self.data_engine.distributions.items()}
        )
        action, _ = self.rl_agent.get_action(current_state)

        # Apply action to adjust distributions if needed
        if action != 'no_change':
            self._apply_rl_action(action)

        # Generate data using current distributions
        data = self.data_engine.generate_dataset(
            size,
            self.data_engine.distributions
        )

        # Apply scenario constraints if specified
        if self.current_scenario:
            data = self.scenario_gen.apply_scenario_constraints(
                data,
                self.current_scenario
            )

        return data

    def _apply_rl_action(self, action: str):
        """Apply RL agent's action to adjust data generation parameters"""
        if action == 'adjust_mean':
            # Adjust means based on feedback history
            for field, dist in self.data_engine.distributions.items():
                if dist.field_type == 'numerical':
                    dist.params['mean'] *= 1.1  # Example adjustment

        elif action == 'adjust_std':
            # Adjust standard deviations
            for field, dist in self.data_engine.distributions.items():
                if dist.field_type == 'numerical':
                    dist.params['std'] *= 0.9  # Example adjustment

        elif action == 'adjust_categories':
            # Adjust categorical probabilities
            for field, dist in self.data_engine.distributions.items():
                if dist.field_type == 'categorical':
                    # Example: Slightly increase probability of least likely category
                    min_idx = dist.params['probabilities'].index(
                        min(dist.params['probabilities'])
                    )
                    dist.params['probabilities'][min_idx] *= 1.1

    def process_feedback(self, sample_id: str, feedback_type: str, comment: str = ''):
        """Process user feedback and update RL agent"""
        # Record feedback
        feedback = {
            'sample_id': sample_id,
            'feedback_type': feedback_type,
            'comment': comment,
            'timestamp': datetime.now().isoformat()
        }
        self.feedback_history.append(feedback)

        # Calculate reward based on feedback
        reward = 2.0 if feedback_type == 'positive' else -2.0

        # Get current state representation
        current_state = self.rl_agent.get_state_representation(
            {field: dist.params for field, dist in self.data_engine.distributions.items()}
        )

        # Update RL agent
        self.rl_agent.update(current_state, 'adjust_mean', reward)

    def export_data(self, data: pd.DataFrame, export_path: Path):
        """Export generated data with metadata"""
        # Create export directory if it doesn't exist
        export_path.parent.mkdir(parents=True, exist_ok=True)

        # Calculate quality metrics
        quality_metrics = self.quality_scorer.data_score(
            data,
            self.feedback_history,
            self.rl_agent.get_learning_metrics()
        )

        # Prepare metadata
        metadata = {
            'timestamp': datetime.now().isoformat(),
            'scenario': self.current_scenario.name if self.current_scenario else None,
            'quality_score': quality_metrics.overall_score,
            'distribution_match': quality_metrics.distribution_match,
            'rejection_rate': quality_metrics.rejection_rate,
            'reward_ratio': quality_metrics.reward_ratio,
            'field_scores': quality_metrics.field_scores
        }

        # Export data and metadata
        data.to_csv(export_path, index=False)
        with open(export_path.with_suffix('.meta.json'), 'w') as f:
            json.dump(metadata, f, indent=2)

        # Export schema
        schema = self.data_engine.export_schema()
        with open(export_path.with_suffix('.schema.json'), 'w') as f:
            json.dump(schema, f, indent=2)

    def set_reference_data(self, reference_data: pd.DataFrame):
        """Set reference data for quality scoring"""
        self.quality_scorer.set_reference_data(reference_data)

    def get_quality_report(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Generate quality report for current data"""
        metrics = self.quality_scorer.data_score(
            data,
            self.feedback_history,
            self.rl_agent.get_learning_metrics()
        )
        return self.quality_scorer.generate_quality_report(metrics)

    def save_state(self, filepath: Path):
        """Save current state of the agent"""
        state = {
            'feedback_history': self.feedback_history,
            'current_scenario': self.current_scenario.name if self.current_scenario else None,
            'data_engine_schema': self.data_engine.export_schema()
        }

        # Save RL knowledge
        self.rl_agent.export_knowledge(filepath.with_name('rl_knowledge.json'))

        # Save scenarios
        self.scenario_gen.export_scenarios(filepath.with_name('scenarios.json'))

        # Save main state
        with open(filepath, 'w') as f:
            json.dump(state, f, indent=2)

    def load_state(self, filepath: Path):
        """Load saved state of the agent"""
        # Load main state
        with open(filepath, 'r') as f:
            state = json.load(f)

        self.feedback_history = state['feedback_history']
        if state['current_scenario']:
            self.current_scenario = self.scenario_gen.get_scenario(
                state['current_scenario']
            )
        self.data_engine.import_schema(state['data_engine_schema'])

        # Load RL knowledge
        self.rl_agent.import_knowledge(filepath.with_name('rl_knowledge.json'))

        # Load scenarios
        self.scenario_gen.import_scenarios(filepath.with_name('scenarios.json'))