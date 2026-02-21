"""
Q-Learning Agent
Implements Q-learning for adaptive defense decision making
"""
import random
import numpy as np
from typing import Dict, Any, Tuple
from collections import defaultdict

from rl.state import StateSpace
from rl.action import ActionSpace
from rl.reward import RewardFunction
from utils.logger import setup_logger
from utils.config import get_settings

logger = setup_logger(__name__)
settings = get_settings()


class QLearningAgent:
    """Q-Learning agent for adaptive DDoS defense"""

    def __init__(self):
        self.learning_rate = settings.Q_LEARNING_RATE
        self.discount_factor = settings.Q_DISCOUNT_FACTOR
        self.epsilon = settings.Q_EPSILON
        self.epsilon_decay = settings.Q_EPSILON_DECAY

        # Q-table: dictionary mapping (state, action) -> Q-value
        self.q_table = defaultdict(float)

        # Components
        self.state_space = StateSpace()
        self.action_space = ActionSpace()
        self.reward_function = RewardFunction()

        # Statistics
        self.episodes = 0
        self.total_reward = 0.0
        self.last_state = None
        self.last_action = None

    async def select_action(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Select action using epsilon-greedy policy"""
        # Discretize continuous state
        discrete_state = self.state_space.discretize(state)

        # Epsilon-greedy exploration
        if random.random() < self.epsilon:
            # Explore: random action
            action = self.action_space.sample()
        else:
            # Exploit: best known action
            action = self._get_best_action(discrete_state)

        self.last_state = discrete_state
        self.last_action = action

        return self.action_space.to_dict(action)

    def update(self, reward: float, next_state: Dict[str, Any], done: bool = False):
        """Update Q-values based on received reward"""
        if self.last_state is None or self.last_action is None:
            return

        # Discretize next state
        discrete_next_state = self.state_space.discretize(next_state)

        # Current Q-value
        state_action = (self.last_state, self.last_action)
        current_q = self.q_table[state_action]

        # Maximum Q-value for next state
        if not done:
            max_next_q = max(
                [self.q_table[(discrete_next_state, a)]
                 for a in range(self.action_space.n)],
                default=0.0
            )
        else:
            max_next_q = 0.0

        # Q-learning update
        new_q = current_q + self.learning_rate * (
            reward + self.discount_factor * max_next_q - current_q
        )

        self.q_table[state_action] = new_q
        self.total_reward += reward

        # Decay epsilon
        self.epsilon = max(0.01, self.epsilon * self.epsilon_decay)

    def _get_best_action(self, state: Tuple) -> int:
        """Get action with highest Q-value for given state"""
        q_values = [
            self.q_table[(state, action)]
            for action in range(self.action_space.n)
        ]

        if not q_values or all(q == 0 for q in q_values):
            # If no Q-values exist, return random action
            return self.action_space.sample()

        # Return action with max Q-value
        return int(np.argmax(q_values))

    def reset(self):
        """Reset the Q-learning agent"""
        self.q_table.clear()
        self.episodes = 0
        self.total_reward = 0.0
        self.last_state = None
        self.last_action = None
        self.epsilon = settings.Q_EPSILON
        logger.info("Q-learning agent reset")

    def get_stats(self) -> Dict[str, Any]:
        """Get learning statistics"""
        return {
            "episodes": self.episodes,
            "total_reward": self.total_reward,
            "avg_reward": self.total_reward / max(1, self.episodes),
            "epsilon": self.epsilon,
            "q_table_size": len(self.q_table),
            "learning_rate": self.learning_rate,
            "discount_factor": self.discount_factor
        }

    def save_model(self, filepath: str):
        """Save Q-table to file"""
        import pickle
        with open(filepath, 'wb') as f:
            pickle.dump(dict(self.q_table), f)
        logger.info(f"Q-table saved to {filepath}")

    def load_model(self, filepath: str):
        """Load Q-table from file"""
        import pickle
        with open(filepath, 'rb') as f:
            loaded_table = pickle.load(f)
            self.q_table = defaultdict(float, loaded_table)
        logger.info(f"Q-table loaded from {filepath}")

