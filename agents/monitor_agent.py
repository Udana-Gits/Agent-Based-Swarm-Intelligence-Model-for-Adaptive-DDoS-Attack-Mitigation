"""
Monitor Agent
Agents responsible for monitoring network state and detecting anomalies
"""
from typing import Dict, Any, List

from agents.base_agent import BaseAgent
from utils.logger import setup_logger

logger = setup_logger(__name__)


class MonitorAgent(BaseAgent):
    """Agent that monitors network for anomalies and threats"""

    def __init__(self, agent_id: str):
        super().__init__(agent_id)
        self.observations = []
        self.anomalies_detected = 0
        self.false_positives = 0
        self.threshold = 10.0  # Load threshold for anomaly detection

    async def observe(self, environment_state: Dict[str, Any]):
        """Observe and analyze network state"""
        if not self.active:
            return

        observation = {
            "avg_load": environment_state.get("avg_load", 0),
            "overloaded_nodes": environment_state.get("overloaded_nodes", 0),
            "total_traffic": environment_state.get("total_traffic", 0),
            "blocked_traffic": environment_state.get("blocked_traffic", 0)
        }

        self.observations.append(observation)

        # Keep only recent observations
        if len(self.observations) > 100:
            self.observations.pop(0)

        # Detect anomalies
        if self._detect_anomaly(observation):
            self.anomalies_detected += 1
            logger.warning(
                f"Monitor {self.agent_id} detected anomaly: "
                f"avg_load={observation['avg_load']:.2f}"
            )

    async def decide_action(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Decide monitoring action"""
        if not self.active:
            return {"type": "none"}

        # Monitors typically don't take direct actions
        # They provide information for other agents
        return {
            "agent_id": self.agent_id,
            "type": "monitor",
            "anomaly_detected": self._detect_anomaly(state),
            "risk_level": self._calculate_risk_level(state)
        }

    def _detect_anomaly(self, observation: Dict[str, Any]) -> bool:
        """Detect if current state is anomalous"""
        avg_load = observation.get("avg_load", 0)
        overloaded = observation.get("overloaded_nodes", 0)

        # Simple threshold-based detection
        if avg_load > self.threshold:
            return True

        if overloaded > 10:
            return True

        # Check for rapid load increase
        if len(self.observations) >= 2:
            prev_load = self.observations[-2].get("avg_load", 0)
            if avg_load > prev_load * 2:
                return True

        return False

    def _calculate_risk_level(self, state: Dict[str, Any]) -> str:
        """Calculate current risk level"""
        avg_load = state.get("avg_load", 0)
        overloaded = state.get("overloaded_nodes", 0)

        if avg_load > self.threshold * 2 or overloaded > 20:
            return "critical"
        elif avg_load > self.threshold or overloaded > 10:
            return "high"
        elif avg_load > self.threshold * 0.5 or overloaded > 5:
            return "medium"
        else:
            return "low"

    def get_statistics(self) -> Dict[str, Any]:
        """Get monitoring statistics"""
        return {
            "agent_id": self.agent_id,
            "observations": len(self.observations),
            "anomalies_detected": self.anomalies_detected,
            "false_positives": self.false_positives,
            "detection_rate": self.anomalies_detected / len(self.observations)
                if self.observations else 0
        }

    def get_recent_observations(self, count: int = 10) -> List[Dict[str, Any]]:
        """Get recent observations"""
        return self.observations[-count:] if self.observations else []

