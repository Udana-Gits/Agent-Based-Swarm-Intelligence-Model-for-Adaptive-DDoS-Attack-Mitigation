"""
State Space Representation
Defines and discretizes the state space for Q-learning
"""
from typing import Dict, Any, Tuple
import numpy as np

from utils.logger import setup_logger

logger = setup_logger(__name__)


class StateSpace:
    """Represents and discretizes the state space"""

    def __init__(self):
        # Define state features and their discretization bins
        self.features = {
            "avg_load": [0, 5, 10, 20, 50, 100, float('inf')],
            "overloaded_nodes": [0, 5, 10, 20, 50, float('inf')],
            "protected_nodes": [0, 10, 25, 50, 100, float('inf')],
            "total_traffic": [0, 100, 500, 1000, 5000, float('inf')]
        }

    def discretize(self, state: Dict[str, Any]) -> Tuple:
        """Convert continuous state to discrete representation"""
        discrete_state = []

        for feature, bins in self.features.items():
            value = state.get(feature, 0)

            # Find which bin the value falls into
            bin_index = self._get_bin_index(value, bins)
            discrete_state.append(bin_index)

        return tuple(discrete_state)

    def _get_bin_index(self, value: float, bins: list) -> int:
        """Get the bin index for a value"""
        for i, threshold in enumerate(bins[1:], start=0):
            if value < threshold:
                return i
        return len(bins) - 2

    def get_feature_names(self) -> list:
        """Get list of state feature names"""
        return list(self.features.keys())

    def get_state_size(self) -> int:
        """Get the size of discrete state space"""
        size = 1
        for bins in self.features.values():
            size *= (len(bins) - 1)
        return size

