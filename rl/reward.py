"""
Reward Function
Defines reward calculation for Q-learning
"""
from typing import Dict, Any

from utils.logger import setup_logger
from utils.config import get_settings

logger = setup_logger(__name__)
settings = get_settings()


class RewardFunction:
    """Calculates rewards for agent actions"""

    def __init__(self):
        self.attack_threshold = settings.ATTACK_THRESHOLD

        # Reward weights
        self.weights = {
            "load_reduction": 1.0,
            "protection_efficiency": 0.5,
            "false_positive_penalty": -0.3,
            "resource_cost": -0.1
        }

    def calculate(
        self,
        prev_state: Dict[str, Any],
        action: Dict[str, Any],
        next_state: Dict[str, Any]
    ) -> float:
        """Calculate reward for state transition"""
        reward = 0.0

        # Reward for reducing network load
        prev_load = prev_state.get("avg_load", 0)
        next_load = next_state.get("avg_load", 0)
        load_reduction = prev_load - next_load
        reward += load_reduction * self.weights["load_reduction"]

        # Reward for protecting nodes
        prev_protected = prev_state.get("protected_nodes", 0)
        next_protected = next_state.get("protected_nodes", 0)
        protection_increase = next_protected - prev_protected
        reward += protection_increase * self.weights["protection_efficiency"]

        # Penalty for overloaded nodes
        overloaded = next_state.get("overloaded_nodes", 0)
        reward -= overloaded * 0.5

        # Penalty for resource usage
        action_type = action.get("type", "monitor")
        if action_type in ["protect", "block"]:
            level = action.get("level", 1)
            reward += level * self.weights["resource_cost"]

        # Bonus for maintaining low load
        if next_load < 5:
            reward += 2.0

        # Penalty for critical load
        if next_load > 50:
            reward -= 5.0

        return reward

    def calculate_episode_reward(self, metrics: Dict[str, Any]) -> float:
        """Calculate cumulative reward for entire episode"""
        total_attacks = metrics.get("total_attacks", 0)
        blocked_attacks = metrics.get("blocked_attacks", 0)
        false_positives = metrics.get("false_positives", 0)

        # Success rate reward
        if total_attacks > 0:
            success_rate = blocked_attacks / total_attacks
            reward = success_rate * 100.0
        else:
            reward = 0.0

        # Penalty for false positives
        reward -= false_positives * 2.0

        return reward

    def set_weights(self, weights: Dict[str, float]):
        """Update reward weights"""
        self.weights.update(weights)
        logger.info(f"Reward weights updated: {self.weights}")

