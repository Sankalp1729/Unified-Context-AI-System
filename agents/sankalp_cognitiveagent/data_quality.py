import numpy as np
import pandas as pd
from scipy import stats
from typing import Dict, Any, List, Optional
from dataclasses import dataclass

@dataclass
class QualityMetrics:
    """Container for data quality metrics"""
    distribution_match: float
    rejection_rate: float
    reward_ratio: float
    overall_score: float
    field_scores: Dict[str, float]

class DataQualityScorer:
    def __init__(self):
        self.reference_data: Optional[pd.DataFrame] = None
        self.field_weights: Dict[str, float] = {}

    def set_reference_data(self, data: pd.DataFrame):
        """Set reference data for distribution comparison"""
        self.reference_data = data
        # Initialize equal weights for all fields
        self.field_weights = {col: 1.0 / len(data.columns) for col in data.columns}

    def set_field_weights(self, weights: Dict[str, float]):
        """Set custom weights for different fields in scoring"""
        total = sum(weights.values())
        self.field_weights = {k: v/total for k, v in weights.items()}

    def calculate_distribution_match(self, synthetic_data: pd.DataFrame, field: str) -> float:
        """Calculate how well synthetic data matches reference distribution for a field"""
        if self.reference_data is None or field not in self.reference_data.columns:
            return 0.0

        ref_data = self.reference_data[field]
        syn_data = synthetic_data[field]

        if pd.api.types.is_numeric_dtype(ref_data):
            # For numerical data, compare distributions using KS test
            try:
                statistic, _ = stats.ks_2samp(ref_data, syn_data)
                # Convert KS statistic to similarity score (1 - statistic)
                return max(0, 1 - statistic)
            except:
                return 0.0

        elif pd.api.types.is_categorical_dtype(ref_data) or pd.api.types.is_object_dtype(ref_data):
            # For categorical data, compare value distributions
            ref_dist = ref_data.value_counts(normalize=True)
            syn_dist = syn_data.value_counts(normalize=True)

            # Calculate Jensen-Shannon divergence
            categories = list(set(ref_dist.index) | set(syn_dist.index))
            ref_probs = [ref_dist.get(cat, 0) for cat in categories]
            syn_probs = [syn_dist.get(cat, 0) for cat in categories]

            try:
                js_div = stats.entropy(
                    (np.array(ref_probs) + np.array(syn_probs)) / 2,
                    ref_probs
                ) / 2 + stats.entropy(
                    (np.array(ref_probs) + np.array(syn_probs)) / 2,
                    syn_probs
                ) / 2
                # Convert divergence to similarity score
                return max(0, 1 - js_div)
            except:
                return 0.0

        return 0.0

    def calculate_rejection_rate(self, feedback_history: List[Dict[str, Any]]) -> float:
        """Calculate rejection rate from user feedback"""
        if not feedback_history:
            return 0.0

        total_feedback = len(feedback_history)
        negative_feedback = sum(
            1 for f in feedback_history
            if f.get('feedback_type') == 'negative'
        )

        return negative_feedback / total_feedback if total_feedback > 0 else 0.0

    def calculate_reward_ratio(self, rl_metrics: Dict[str, Any]) -> float:
        """Calculate reward-to-batch ratio from RL metrics"""
        recent_reward_mean = rl_metrics.get('recent_reward_mean', 0.0)
        max_possible_reward = 2.0  # Based on reward scale (+2 for positive feedback)

        return max(0, recent_reward_mean / max_possible_reward)

    def data_score(self,
                   synthetic_data: pd.DataFrame,
                   feedback_history: List[Dict[str, Any]],
                   rl_metrics: Dict[str, Any]) -> QualityMetrics:
        """Calculate overall data quality score"""
        # Calculate distribution match for each field
        field_scores = {}
        total_dist_match = 0.0

        for field in synthetic_data.columns:
            if field in self.field_weights:
                field_match = self.calculate_distribution_match(
                    synthetic_data, field
                )
                weighted_score = field_match * self.field_weights[field]
                field_scores[field] = field_match
                total_dist_match += weighted_score

        # Calculate rejection rate
        rejection_rate = self.calculate_rejection_rate(feedback_history)

        # Calculate reward ratio
        reward_ratio = self.calculate_reward_ratio(rl_metrics)

        # Calculate overall score
        # Weights for different components
        dist_weight = 0.4
        reject_weight = 0.3
        reward_weight = 0.3

        overall_score = (
            dist_weight * total_dist_match +
            reject_weight * (1 - rejection_rate) +  # Invert rejection rate
            reward_weight * reward_ratio
        )

        return QualityMetrics(
            distribution_match=total_dist_match,
            rejection_rate=rejection_rate,
            reward_ratio=reward_ratio,
            overall_score=overall_score,
            field_scores=field_scores
        )

    def generate_quality_report(self, metrics: QualityMetrics) -> Dict[str, Any]:
        """Generate a detailed quality report"""
        report = {
            'overall_score': round(metrics.overall_score, 3),
            'components': {
                'distribution_match': round(metrics.distribution_match, 3),
                'acceptance_rate': round(1 - metrics.rejection_rate, 3),
                'reward_ratio': round(metrics.reward_ratio, 3)
            },
            'field_scores': {
                field: round(score, 3)
                for field, score in metrics.field_scores.items()
            },
            'recommendations': []
        }

        # Add recommendations based on scores
        if metrics.distribution_match < 0.7:
            report['recommendations'].append(
                'Distribution match is low. Consider adjusting data generation parameters'
                ' or reviewing reference data quality.'
            )

        if metrics.rejection_rate > 0.3:
            report['recommendations'].append(
                'High rejection rate detected. Review user feedback patterns'
                ' and adjust generation rules accordingly.'
            )

        if metrics.reward_ratio < 0.5:
            report['recommendations'].append(
                'Low reward ratio indicates suboptimal learning performance.'
                ' Consider adjusting learning rate or reviewing feedback mechanisms.'
            )

        # Add field-specific recommendations
        for field, score in metrics.field_scores.items():
            if score < 0.6:
                report['recommendations'].append(
                    f'Low quality score for field "{field}".'
                    f' Review distribution parameters and constraints.'
                )

        return report