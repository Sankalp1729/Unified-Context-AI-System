import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass

@dataclass
class DataDistribution:
    """Defines the distribution parameters for a data field"""
    field_type: str
    params: Dict[str, Any]
    constraints: Optional[Dict[str, Any]] = None

class RealisticDataEngine:
    def __init__(self):
        self.distributions = {}
        self._setup_default_distributions()

    def _setup_default_distributions(self):
        """Setup default realistic distributions for common data types"""
        self.distributions = {
            'age': DataDistribution(
                field_type='numerical',
                params={'mean': 35, 'std': 12},
                constraints={'min': 18, 'max': 90}
            ),
            'income': DataDistribution(
                field_type='numerical',
                params={'mean': 60000, 'std': 20000},
                constraints={'min': 20000, 'max': 200000}
            ),
            'timestamp': DataDistribution(
                field_type='temporal',
                params={
                    'start': datetime.now() - timedelta(days=365),
                    'end': datetime.now()
                }
            ),
            'customer_type': DataDistribution(
                field_type='categorical',
                params={
                    'categories': ['regular', 'premium', 'vip'],
                    'probabilities': [0.6, 0.3, 0.1]
                }
            )
        }

    def generate_realistic_value(self, distribution: DataDistribution) -> Any:
        """Generate a single realistic value based on the distribution"""
        if distribution.field_type == 'numerical':
            value = np.random.normal(
                distribution.params['mean'],
                distribution.params['std']
            )
            if distribution.constraints:
                value = np.clip(
                    value,
                    distribution.constraints['min'],
                    distribution.constraints['max']
                )
            return round(value, 2)

        elif distribution.field_type == 'temporal':
            start_ts = distribution.params['start'].timestamp()
            end_ts = distribution.params['end'].timestamp()
            random_ts = np.random.uniform(start_ts, end_ts)
            return datetime.fromtimestamp(random_ts)

        elif distribution.field_type == 'categorical':
            return np.random.choice(
                distribution.params['categories'],
                p=distribution.params['probabilities']
            )

        return None

    def generate_dataset(self, size: int, schema: Dict[str, DataDistribution]) -> pd.DataFrame:
        """Generate a realistic dataset based on the provided schema"""
        data = {}
        for field, distribution in schema.items():
            data[field] = [
                self.generate_realistic_value(distribution)
                for _ in range(size)
            ]
        
        df = pd.DataFrame(data)
        return self._apply_logical_constraints(df)

    def _apply_logical_constraints(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply logical constraints to ensure data consistency"""
        # Example: Ensure timestamps progress logically
        if 'timestamp' in df.columns:
            df = df.sort_values('timestamp')

        # Example: Ensure premium customers have higher income
        if 'customer_type' in df.columns and 'income' in df.columns:
            mask = df['customer_type'] == 'premium'
            df.loc[mask, 'income'] = df.loc[mask, 'income'].apply(
                lambda x: max(x, 80000)
            )

        return df

    def validate_distribution(self, data: pd.DataFrame, field: str) -> Dict[str, float]:
        """Calculate distribution statistics for a field"""
        if field not in data.columns:
            return {}

        stats = {
            'mean': float(data[field].mean()),
            'std': float(data[field].std()),
            'skewness': float(data[field].skew())
        }

        if data[field].dtype in ['object', 'category']:
            stats['category_balance'] = dict(data[field].value_counts(normalize=True))

        return stats

    def adjust_distribution(self, field: str, feedback_stats: Dict[str, float]):
        """Adjust distribution parameters based on feedback"""
        if field not in self.distributions:
            return

        dist = self.distributions[field]
        if dist.field_type == 'numerical':
            # Adjust mean and standard deviation based on feedback
            dist.params['mean'] = (
                dist.params['mean'] * 0.8 +
                feedback_stats['mean'] * 0.2
            )
            dist.params['std'] = (
                dist.params['std'] * 0.8 +
                feedback_stats['std'] * 0.2
            )

        elif dist.field_type == 'categorical':
            # Adjust category probabilities based on feedback
            if 'category_balance' in feedback_stats:
                dist.params['probabilities'] = [
                    prob * 0.8 + feedback_stats['category_balance'].get(cat, 0) * 0.2
                    for cat, prob in zip(
                        dist.params['categories'],
                        dist.params['probabilities']
                    )
                ]

    def export_schema(self) -> Dict[str, Dict[str, Any]]:
        """Export the current schema configuration"""
        return {
            field: {
                'type': dist.field_type,
                'parameters': dist.params,
                'constraints': dist.constraints
            }
            for field, dist in self.distributions.items()
        }

    def import_schema(self, schema: Dict[str, Dict[str, Any]]):
        """Import a schema configuration"""
        for field, config in schema.items():
            self.distributions[field] = DataDistribution(
                field_type=config['type'],
                params=config['parameters'],
                constraints=config.get('constraints')
            )