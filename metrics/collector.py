"""
Metrics Collector
Collects and stores simulation metrics
"""
from typing import Dict, Any, List
from datetime import datetime
from collections import deque

from utils.logger import setup_logger

logger = setup_logger(__name__)


class MetricsCollector:
    """Collects and manages simulation metrics"""

    def __init__(self, max_history: int = 1000):
        self.max_history = max_history
        self.metrics_history: deque = deque(maxlen=max_history)

        # Current metrics
        self.current_metrics = {
            "timestamp": None,
            "step": 0,
            "network": {},
            "agents": {},
            "attacks": {},
            "defenses": {}
        }

        # Aggregated statistics
        self.total_attacks = 0
        self.blocked_attacks = 0
        self.false_positives = 0
        self.total_traffic = 0

    async def collect(self, metrics: Dict[str, Any]):
        """Collect metrics for current step"""
        metrics["timestamp"] = datetime.utcnow().isoformat()

        # Update current metrics
        self.current_metrics = metrics

        # Add to history
        self.metrics_history.append(metrics.copy())

        # Update aggregated statistics
        self._update_statistics(metrics)

    def _update_statistics(self, metrics: Dict[str, Any]):
        """Update aggregated statistics"""
        # Count attacks
        attacks = metrics.get("attacks", 0)
        self.total_attacks += attacks

        # Update traffic
        traffic = metrics.get("traffic", 0)
        self.total_traffic += traffic

    def get_current_metrics(self) -> Dict[str, Any]:
        """Get current metrics"""
        return self.current_metrics.copy()

    def get_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get historical metrics"""
        history = list(self.metrics_history)
        return history[-limit:] if limit else history

    def get_aggregated_stats(self) -> Dict[str, Any]:
        """Get aggregated statistics"""
        return {
            "total_attacks": self.total_attacks,
            "blocked_attacks": self.blocked_attacks,
            "false_positives": self.false_positives,
            "total_traffic": self.total_traffic,
            "block_rate": self.blocked_attacks / max(1, self.total_attacks),
            "false_positive_rate": self.false_positives / max(1, self.total_traffic)
        }

    def calculate_performance_metrics(self) -> Dict[str, Any]:
        """Calculate performance metrics"""
        if not self.metrics_history:
            return {}

        # Get recent metrics
        recent = list(self.metrics_history)[-100:]

        # Calculate averages
        avg_load = sum(m.get("network_state", {}).get("avg_load", 0)
                      for m in recent) / len(recent)

        avg_overloaded = sum(m.get("network_state", {}).get("overloaded_nodes", 0)
                            for m in recent) / len(recent)

        return {
            "avg_network_load": avg_load,
            "avg_overloaded_nodes": avg_overloaded,
            "metrics_collected": len(self.metrics_history),
            "aggregated": self.get_aggregated_stats()
        }

    async def save_metrics(self, filepath: str = "metrics.json"):
        """Save metrics to file"""
        import json
        import os

        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else ".",
                   exist_ok=True)

        data = {
            "history": list(self.metrics_history),
            "statistics": self.get_aggregated_stats(),
            "performance": self.calculate_performance_metrics()
        }

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)

        logger.info(f"Metrics saved to {filepath}")

    def reset(self):
        """Reset metrics collector"""
        self.metrics_history.clear()
        self.current_metrics = {
            "timestamp": None,
            "step": 0,
            "network": {},
            "agents": {},
            "attacks": {},
            "defenses": {}
        }
        self.total_attacks = 0
        self.blocked_attacks = 0
        self.false_positives = 0
        self.total_traffic = 0
        logger.info("Metrics collector reset")

