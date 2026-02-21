"""
Action Space Definition
Defines available actions for Q-learning agents
"""
import random
from typing import Dict, Any
from enum import IntEnum

from utils.logger import setup_logger

logger = setup_logger(__name__)


class ActionType(IntEnum):
    """Available action types"""
    PROTECT_LOW = 0
    PROTECT_MEDIUM = 1
    PROTECT_HIGH = 2
    BLOCK_TRAFFIC = 3
    MONITOR_ONLY = 4
    RATE_LIMIT = 5


class ActionSpace:
    """Defines the action space for agents"""

    def __init__(self):
        self.actions = list(ActionType)
        self.n = len(self.actions)  # Number of actions

        # Map action indices to parameters
        self.action_params = {
            ActionType.PROTECT_LOW: {"type": "protect", "level": 1},
            ActionType.PROTECT_MEDIUM: {"type": "protect", "level": 3},
            ActionType.PROTECT_HIGH: {"type": "protect", "level": 5},
            ActionType.BLOCK_TRAFFIC: {"type": "block", "level": 5},
            ActionType.MONITOR_ONLY: {"type": "monitor", "level": 0},
            ActionType.RATE_LIMIT: {"type": "rate_limit", "level": 3}
        }

    def sample(self) -> int:
        """Sample a random action"""
        return random.randint(0, self.n - 1)

    def to_dict(self, action_index: int) -> Dict[str, Any]:
        """Convert action index to dictionary representation"""
        if 0 <= action_index < self.n:
            action_type = self.actions[action_index]
            return self.action_params[action_type].copy()
        else:
            logger.warning(f"Invalid action index: {action_index}")
            return {"type": "monitor", "level": 0}

    def from_dict(self, action_dict: Dict[str, Any]) -> int:
        """Convert action dictionary to index"""
        action_type = action_dict.get("type")
        level = action_dict.get("level", 0)

        # Find matching action
        for action_idx, params in self.action_params.items():
            if params["type"] == action_type and params["level"] == level:
                return int(action_idx)

        # Default to monitor
        return int(ActionType.MONITOR_ONLY)

    def get_action_name(self, action_index: int) -> str:
        """Get human-readable name for action"""
        if 0 <= action_index < self.n:
            return self.actions[action_index].name
        return "UNKNOWN"

    def get_all_actions(self) -> list:
        """Get list of all available actions"""
        return [self.to_dict(i) for i in range(self.n)]

