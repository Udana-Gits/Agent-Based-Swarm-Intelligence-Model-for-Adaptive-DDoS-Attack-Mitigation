"""
Base Agent Class
Abstract base class for all agent types
"""
from abc import ABC, abstractmethod
from typing import Dict, Any

from utils.logger import setup_logger

logger = setup_logger(__name__)


class BaseAgent(ABC):
    """Abstract base class for all agents"""

    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.active = True
        self.state = {}

    @abstractmethod
    async def observe(self, environment_state: Dict[str, Any]):
        """Observe the environment and update internal state"""
        pass

    @abstractmethod
    async def decide_action(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Decide on an action based on current state"""
        pass

    def activate(self):
        """Activate the agent"""
        self.active = True
        logger.info(f"Agent {self.agent_id} activated")

    def deactivate(self):
        """Deactivate the agent"""
        self.active = False
        logger.info(f"Agent {self.agent_id} deactivated")

    def is_active(self) -> bool:
        """Check if agent is active"""
        return self.active

    def get_state(self) -> Dict[str, Any]:
        """Get agent's current state"""
        return {
            "agent_id": self.agent_id,
            "active": self.active,
            "state": self.state
        }

    def __repr__(self):
        return f"{self.__class__.__name__}(id={self.agent_id}, active={self.active})"

