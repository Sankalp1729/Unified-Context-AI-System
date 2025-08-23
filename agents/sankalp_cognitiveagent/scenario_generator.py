from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import json

@dataclass
class ScenarioConfig:
    """Configuration for a data generation scenario"""
    name: str
    description: str
    constraints: Dict[str, Any]
    distribution_modifiers: Dict[str, Any]

class ScenarioGenerator:
    def __init__(self):
        self.scenarios: Dict[str, ScenarioConfig] = {}
        self._setup_default_scenarios()

    def _setup_default_scenarios(self):
        """Setup default scenarios for common use cases"""
        # Peak hours scenario
        self.scenarios['peak_hours'] = ScenarioConfig(
            name='peak_hours',
            description='Generate data for peak business hours (9 AM - 5 PM)',
            constraints={
                'timestamp': {
                    'hour_range': (9, 17),
                    'weekday_only': True
                }
            },
            distribution_modifiers={
                'transaction_amount': {'multiply_mean': 1.5},
                'customer_count': {'multiply_mean': 2.0}
            }
        )

        # Low income group scenario
        self.scenarios['low_income'] = ScenarioConfig(
            name='low_income',
            description='Generate data for low-income customer segment',
            constraints={
                'income': {'range': (20000, 40000)}
            },
            distribution_modifiers={
                'transaction_amount': {'multiply_mean': 0.7},
                'purchase_frequency': {'multiply_mean': 0.8}
            }
        )

        # Weekend scenario
        self.scenarios['weekend'] = ScenarioConfig(
            name='weekend',
            description='Generate data for weekend patterns',
            constraints={
                'timestamp': {'weekday_range': (5, 6)}
            },
            distribution_modifiers={
                'leisure_spending': {'multiply_mean': 1.8},
                'restaurant_visits': {'multiply_mean': 2.0}
            }
        )

    def add_scenario(self, config: ScenarioConfig):
        """Add a new scenario configuration"""
        self.scenarios[config.name] = config

    def get_scenario(self, name: str) -> Optional[ScenarioConfig]:
        """Get a scenario configuration by name"""
        return self.scenarios.get(name)

    def apply_scenario_constraints(self, data: Dict[str, Any], scenario: ScenarioConfig) -> Dict[str, Any]:
        """Apply scenario constraints to generated data"""
        modified_data = data.copy()

        for field, constraints in scenario.constraints.items():
            if field not in modified_data:
                continue

            if field == 'timestamp':
                timestamp = modified_data[field]
                if isinstance(timestamp, datetime):
                    # Apply hour range constraint
                    if 'hour_range' in constraints:
                        start_hour, end_hour = constraints['hour_range']
                        if not (start_hour <= timestamp.hour < end_hour):
                            # Adjust to nearest valid hour
                            if timestamp.hour < start_hour:
                                timestamp = timestamp.replace(hour=start_hour)
                            else:
                                timestamp = timestamp.replace(hour=start_hour)
                                timestamp += timedelta(days=1)

                    # Apply weekday constraint
                    if constraints.get('weekday_only', False) and timestamp.weekday() >= 5:
                        # Adjust to next Monday
                        days_to_monday = (7 - timestamp.weekday()) % 7
                        timestamp += timedelta(days=days_to_monday)

                    # Apply weekday range constraint
                    if 'weekday_range' in constraints:
                        start_day, end_day = constraints['weekday_range']
                        current_day = timestamp.weekday()
                        if not (start_day <= current_day <= end_day):
                            # Adjust to next valid day
                            days_to_add = (start_day - current_day) % 7
                            timestamp += timedelta(days=days_to_add)

                    modified_data[field] = timestamp

            elif 'range' in constraints:
                min_val, max_val = constraints['range']
                modified_data[field] = max(min_val, min(max_val, modified_data[field]))

        return modified_data

    def apply_distribution_modifiers(self, distribution_params: Dict[str, Any], scenario: ScenarioConfig) -> Dict[str, Any]:
        """Apply scenario-specific modifications to distribution parameters"""
        modified_params = distribution_params.copy()

        for field, modifiers in scenario.distribution_modifiers.items():
            if field not in modified_params:
                continue

            if 'multiply_mean' in modifiers and 'mean' in modified_params[field]:
                modified_params[field]['mean'] *= modifiers['multiply_mean']

            if 'multiply_std' in modifiers and 'std' in modified_params[field]:
                modified_params[field]['std'] *= modifiers['multiply_std']

            if 'category_weights' in modifiers and 'probabilities' in modified_params[field]:
                weights = modifiers['category_weights']
                for category, weight in weights.items():
                    idx = modified_params[field]['categories'].index(category)
                    modified_params[field]['probabilities'][idx] *= weight
                # Normalize probabilities
                total = sum(modified_params[field]['probabilities'])
                modified_params[field]['probabilities'] = [
                    p/total for p in modified_params[field]['probabilities']
                ]

        return modified_params

    def export_scenarios(self, filepath: str):
        """Export all scenario configurations to a file"""
        scenarios_dict = {
            name: {
                'name': scenario.name,
                'description': scenario.description,
                'constraints': scenario.constraints,
                'distribution_modifiers': scenario.distribution_modifiers
            }
            for name, scenario in self.scenarios.items()
        }

        with open(filepath, 'w') as f:
            json.dump(scenarios_dict, f, indent=2)

    def import_scenarios(self, filepath: str):
        """Import scenario configurations from a file"""
        with open(filepath, 'r') as f:
            scenarios_dict = json.load(f)

        for name, config in scenarios_dict.items():
            self.scenarios[name] = ScenarioConfig(
                name=config['name'],
                description=config['description'],
                constraints=config['constraints'],
                distribution_modifiers=config['distribution_modifiers']
            )

    def list_scenarios(self) -> List[Dict[str, str]]:
        """Get a list of available scenarios with their descriptions"""
        return [
            {'name': scenario.name, 'description': scenario.description}
            for scenario in self.scenarios.values()
        ]