"""
Q-Learning Based Defender Agent
Implements Q-learning for adaptive DDoS defense decisions
"""
import random
import pickle
from typing import Dict, Tuple, Any, Optional
from dataclasses import dataclass
from enum import IntEnum

from utils.logger import setup_logger

logger = setup_logger(__name__)


class DefenseAction(IntEnum):
    """Available defense actions"""
    ALLOW = 0
    RATE_LIMIT = 1
    BLOCK = 2


@dataclass
class State:
    """Discrete state representation for Q-learning"""
    traffic_level: int  # 0=low, 1=medium, 2=high, 3=critical
    suspicion_level: int  # 0=low, 1=medium, 2=high, 3=critical
    server_load_level: int  # 0=low, 1=medium, 2=high, 3=critical

    def to_tuple(self) -> Tuple[int, int, int]:
        """Convert state to tuple for Q-table indexing"""
        return (self.traffic_level, self.suspicion_level, self.server_load_level)

    def __hash__(self):
        return hash(self.to_tuple())

    def __eq__(self, other):
        if isinstance(other, State):
            return self.to_tuple() == other.to_tuple()
        return False


class QLearningDefenderAgent:
    """
    Q-Learning based defender agent for DDoS mitigation

    Uses Q-learning to learn optimal defense policies based on:
    - Traffic levels
    - Suspicion levels (attack probability)
    - Server load levels
    """

    def __init__(
        self,
        alpha: float = 0.1,
        gamma: float = 0.95,
        epsilon: float = 0.1,
        epsilon_min: float = 0.01,
        epsilon_decay: float = 0.995
    ):
        """
        Initialize Q-learning defender agent

        Args:
            alpha: Learning rate (0-1). How much new info overrides old info
            gamma: Discount factor (0-1). Importance of future rewards
            epsilon: Exploration rate (0-1). Probability of random action
            epsilon_min: Minimum epsilon value
            epsilon_decay: Epsilon decay rate per update
        """
        # Hyperparameters
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay

        # Q-table: Dictionary mapping (state, action) -> Q-value
        self.q_table: Dict[Tuple[Tuple[int, int, int], int], float] = {}

        # Action space
        self.actions = [DefenseAction.ALLOW, DefenseAction.RATE_LIMIT, DefenseAction.BLOCK]
        self.num_actions = len(self.actions)

        # Statistics
        self.total_updates = 0
        self.total_episodes = 0
        self.exploration_count = 0
        self.exploitation_count = 0

        logger.info(f"Q-learning agent initialized: alpha={alpha}, gamma={gamma}, epsilon={epsilon}")

    def choose_action(self, state: State) -> int:
        """
        Choose action using epsilon-greedy policy

        Args:
            state: Current state

        Returns:
            Action (0=allow, 1=rate_limit, 2=block)
        """
        # Epsilon-greedy exploration
        if random.random() < self.epsilon:
            # Explore: Choose random action
            action = random.randint(0, self.num_actions - 1)
            self.exploration_count += 1
            logger.debug(f"Exploration: state={state.to_tuple()}, action={action}")
        else:
            # Exploit: Choose best known action
            action = self._get_best_action(state)
            self.exploitation_count += 1
            logger.debug(f"Exploitation: state={state.to_tuple()}, action={action}")

        return action

    def update_q(
        self,
        state: State,
        action: int,
        reward: float,
        next_state: State,
        done: bool = False
    ):
        """
        Update Q-value using Q-learning update rule

        Q(s,a) = Q(s,a) + alpha * [reward + gamma * max(Q(s',a')) - Q(s,a)]

        Args:
            state: Current state
            action: Action taken
            reward: Reward received
            next_state: Resulting state
            done: Whether episode is finished
        """
        # Get current Q-value
        state_tuple = state.to_tuple()
        current_q = self._get_q_value(state_tuple, action)

        # Calculate max Q-value for next state
        if done:
            max_next_q = 0.0
        else:
            next_state_tuple = next_state.to_tuple()
            max_next_q = max(
                [self._get_q_value(next_state_tuple, a) for a in range(self.num_actions)]
            )

        # Q-learning update
        new_q = current_q + self.alpha * (reward + self.gamma * max_next_q - current_q)

        # Update Q-table
        self._set_q_value(state_tuple, action, new_q)

        # Decay epsilon
        self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)

        self.total_updates += 1

        logger.debug(
            f"Q-update: s={state_tuple}, a={action}, r={reward:.2f}, "
            f"Q: {current_q:.2f} -> {new_q:.2f}, ε={self.epsilon:.4f}"
        )

    def _get_best_action(self, state: State) -> int:
        """
        Get action with highest Q-value for given state

        Args:
            state: Current state

        Returns:
            Best action index
        """
        state_tuple = state.to_tuple()
        q_values = [self._get_q_value(state_tuple, a) for a in range(self.num_actions)]

        # If all Q-values are equal (unvisited state), use heuristic
        if all(q == q_values[0] for q in q_values):
            return self._heuristic_action(state)

        # Return action with max Q-value (random tie-breaking)
        max_q = max(q_values)
        best_actions = [a for a, q in enumerate(q_values) if q == max_q]
        return random.choice(best_actions)

    def _heuristic_action(self, state: State) -> int:
        """
        Heuristic action for unvisited states

        Args:
            state: Current state

        Returns:
            Heuristic action based on state
        """
        # High traffic + high suspicion + high load -> BLOCK
        if state.traffic_level >= 2 and state.suspicion_level >= 2 and state.server_load_level >= 2:
            return DefenseAction.BLOCK

        # Medium threat -> RATE_LIMIT
        elif state.traffic_level >= 1 and state.suspicion_level >= 1:
            return DefenseAction.RATE_LIMIT

        # Low threat -> ALLOW
        else:
            return DefenseAction.ALLOW

    def _get_q_value(self, state_tuple: Tuple[int, int, int], action: int) -> float:
        """Get Q-value from table (returns 0.0 if not found)"""
        return self.q_table.get((state_tuple, action), 0.0)

    def _set_q_value(self, state_tuple: Tuple[int, int, int], action: int, value: float):
        """Set Q-value in table"""
        self.q_table[(state_tuple, action)] = value

    def get_q_values(self, state: State) -> Dict[str, float]:
        """
        Get all Q-values for a state

        Args:
            state: Current state

        Returns:
            Dictionary mapping action names to Q-values
        """
        state_tuple = state.to_tuple()
        return {
            "allow": self._get_q_value(state_tuple, DefenseAction.ALLOW),
            "rate_limit": self._get_q_value(state_tuple, DefenseAction.RATE_LIMIT),
            "block": self._get_q_value(state_tuple, DefenseAction.BLOCK)
        }

    def get_policy(self, state: State) -> Dict[str, Any]:
        """
        Get current policy for a state

        Args:
            state: Current state

        Returns:
            Dictionary with best action and Q-values
        """
        best_action = self._get_best_action(state)
        q_values = self.get_q_values(state)

        action_names = {0: "allow", 1: "rate_limit", 2: "block"}

        return {
            "best_action": action_names[best_action],
            "best_action_id": best_action,
            "q_values": q_values,
            "state": state.to_tuple()
        }

    def get_statistics(self) -> Dict[str, Any]:
        """
        Get agent statistics

        Returns:
            Dictionary with learning statistics
        """
        total_actions = self.exploration_count + self.exploitation_count

        return {
            "total_updates": self.total_updates,
            "total_episodes": self.total_episodes,
            "q_table_size": len(self.q_table),
            "epsilon": self.epsilon,
            "alpha": self.alpha,
            "gamma": self.gamma,
            "exploration_count": self.exploration_count,
            "exploitation_count": self.exploitation_count,
            "exploration_rate": (
                self.exploration_count / total_actions if total_actions > 0 else 0
            )
        }

    def reset_statistics(self):
        """Reset statistics counters"""
        self.exploration_count = 0
        self.exploitation_count = 0
        logger.info("Agent statistics reset")

    def reset_epsilon(self):
        """Reset epsilon to initial value"""
        initial_epsilon = 0.1  # Store initial value if needed
        self.epsilon = initial_epsilon
        logger.info(f"Epsilon reset to {self.epsilon}")

    def save_q_table(self, filepath: str):
        """
        Save Q-table to file

        Args:
            filepath: Path to save file
        """
        try:
            with open(filepath, 'wb') as f:
                pickle.dump({
                    'q_table': self.q_table,
                    'alpha': self.alpha,
                    'gamma': self.gamma,
                    'epsilon': self.epsilon,
                    'total_updates': self.total_updates,
                    'total_episodes': self.total_episodes
                }, f)
            logger.info(f"Q-table saved to {filepath} ({len(self.q_table)} entries)")
        except Exception as e:
            logger.error(f"Failed to save Q-table: {e}")

    def load_q_table(self, filepath: str):
        """
        Load Q-table from file

        Args:
            filepath: Path to load file
        """
        try:
            with open(filepath, 'rb') as f:
                data = pickle.load(f)
                self.q_table = data['q_table']
                self.alpha = data.get('alpha', self.alpha)
                self.gamma = data.get('gamma', self.gamma)
                self.epsilon = data.get('epsilon', self.epsilon)
                self.total_updates = data.get('total_updates', 0)
                self.total_episodes = data.get('total_episodes', 0)
            logger.info(f"Q-table loaded from {filepath} ({len(self.q_table)} entries)")
        except Exception as e:
            logger.error(f"Failed to load Q-table: {e}")

    def print_q_table(self, top_n: int = 10):
        """
        Print top N Q-values from Q-table

        Args:
            top_n: Number of entries to print
        """
        if not self.q_table:
            print("Q-table is empty")
            return

        # Sort by Q-value
        sorted_entries = sorted(
            self.q_table.items(),
            key=lambda x: abs(x[1]),
            reverse=True
        )[:top_n]

        action_names = {0: "ALLOW", 1: "RATE_LIMIT", 2: "BLOCK"}

        print(f"\nTop {top_n} Q-values:")
        print("-" * 70)
        print(f"{'State (T,S,L)':<20} {'Action':<15} {'Q-value':<15}")
        print("-" * 70)

        for (state, action), q_value in sorted_entries:
            action_name = action_names.get(action, f"ACTION_{action}")
            print(f"{str(state):<20} {action_name:<15} {q_value:>10.4f}")

        print("-" * 70)
        print(f"Total entries: {len(self.q_table)}")


# ============================================
# Helper Functions for State Discretization
# ============================================

def discretize_traffic_level(traffic_rate: float, thresholds: Tuple[float, float, float] = (50, 150, 300)) -> int:
    """
    Discretize traffic rate into levels

    Args:
        traffic_rate: Current traffic rate (requests/sec)
        thresholds: Thresholds for (low, medium, high)

    Returns:
        Level: 0=low, 1=medium, 2=high, 3=critical
    """
    if traffic_rate < thresholds[0]:
        return 0  # Low
    elif traffic_rate < thresholds[1]:
        return 1  # Medium
    elif traffic_rate < thresholds[2]:
        return 2  # High
    else:
        return 3  # Critical


def discretize_suspicion_level(
    attacker_ratio: float,
    false_positive_rate: float,
    thresholds: Tuple[float, float, float] = (0.1, 0.3, 0.5)
) -> int:
    """
    Discretize suspicion level based on attacker ratio and false positives

    Args:
        attacker_ratio: Ratio of attackers to total agents
        false_positive_rate: Current false positive rate
        thresholds: Thresholds for suspicion levels

    Returns:
        Level: 0=low, 1=medium, 2=high, 3=critical
    """
    # Adjust suspicion based on both metrics
    suspicion_score = attacker_ratio * (1 - false_positive_rate)

    if suspicion_score < thresholds[0]:
        return 0  # Low
    elif suspicion_score < thresholds[1]:
        return 1  # Medium
    elif suspicion_score < thresholds[2]:
        return 2  # High
    else:
        return 3  # Critical


def discretize_server_load_level(server_load: float, thresholds: Tuple[float, float, float] = (0.3, 0.6, 0.8)) -> int:
    """
    Discretize server load into levels

    Args:
        server_load: Current server load (0.0-1.0)
        thresholds: Thresholds for load levels

    Returns:
        Level: 0=low, 1=medium, 2=high, 3=critical
    """
    if server_load < thresholds[0]:
        return 0  # Low
    elif server_load < thresholds[1]:
        return 1  # Medium
    elif server_load < thresholds[2]:
        return 2  # High
    else:
        return 3  # Critical


def create_state_from_simulation(
    traffic_rate: float,
    attacker_ratio: float,
    server_load: float,
    false_positive_rate: float = 0.0
) -> State:
    """
    Create State object from simulation metrics

    Args:
        traffic_rate: Current traffic rate
        attacker_ratio: Ratio of attackers
        server_load: Server load (0.0-1.0)
        false_positive_rate: False positive rate

    Returns:
        State object with discretized values
    """
    return State(
        traffic_level=discretize_traffic_level(traffic_rate),
        suspicion_level=discretize_suspicion_level(attacker_ratio, false_positive_rate),
        server_load_level=discretize_server_load_level(server_load)
    )

