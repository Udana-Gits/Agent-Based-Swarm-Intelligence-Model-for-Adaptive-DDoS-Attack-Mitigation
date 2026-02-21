"""
Defense Agent
Agents responsible for defending against DDoS attacks
"""
import random
from typing import Dict, Any

from agents.base_agent import BaseAgent
from rl.q_learning import QLearningAgent
from utils.logger import setup_logger

logger = setup_logger(__name__)


class DefenseAgent(BaseAgent):
    """Agent that defends against DDoS attacks using Q-learning"""

    def __init__(self, agent_id: str, q_learning_agent: QLearningAgent = None):
        super().__init__(agent_id)
        self.q_learning_agent = q_learning_agent
        self.protected_nodes = []
        self.actions_taken = 0
        self.successful_defenses = 0

    async def observe(self, environment_state: Dict[str, Any]):
        """Observe network state and update internal state"""
        if not self.active:
            return

        self.state = {
            "observed_load": environment_state.get("avg_load", 0),
            "overloaded_nodes": environment_state.get("overloaded_nodes", 0),
            "protected_nodes": environment_state.get("protected_nodes", 0),
            "total_nodes": environment_state.get("total_nodes", 0)
        }

    async def decide_action(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Decide defense action using Q-learning"""
        if not self.active:
            return {"type": "none"}

        # Use Q-learning agent to decide action
        if self.q_learning_agent:
            action = await self.q_learning_agent.select_action(state)
        else:
            # Fallback to random action
            action = self._random_action(state)

        self.actions_taken += 1

        # Determine target node
        nodes = state.get("nodes", [])
        if not nodes:
            return {"type": "none"}

        # Prioritize overloaded nodes
        overloaded = [n for n in nodes if n.get("load", 0) > 10]
        target_node = random.choice(overloaded) if overloaded else random.choice(nodes)

        defense_action = {
            "agent_id": self.agent_id,
            "node_id": target_node.get("node_id"),
            "type": action["type"],
            "level": action.get("level", 1)
        }

        # Track protected nodes
        if action["type"] == "protect":
            if target_node.get("node_id") not in self.protected_nodes:
                self.protected_nodes.append(target_node.get("node_id"))

        return defense_action

    def _random_action(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Select a random defense action (fallback)"""
        actions = ["protect", "block", "monitor"]
        action_type = random.choice(actions)

        return {
            "type": action_type,
            "level": random.randint(1, 5)
        }

    def record_success(self):
        """Record a successful defense"""
        self.successful_defenses += 1

    def get_statistics(self) -> Dict[str, Any]:
        """Get agent statistics"""
        return {
            "agent_id": self.agent_id,
            "actions_taken": self.actions_taken,
            "successful_defenses": self.successful_defenses,
            "protected_nodes": len(self.protected_nodes),
            "success_rate": self.successful_defenses / self.actions_taken
                if self.actions_taken > 0 else 0
        }

