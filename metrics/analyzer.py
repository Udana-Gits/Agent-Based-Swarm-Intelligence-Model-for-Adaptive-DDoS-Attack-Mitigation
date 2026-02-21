"""
Metrics Analyzer
Analyzes collected metrics for insights
"""
from typing import Dict, Any, List
import numpy as np

from utils.logger import setup_logger

logger = setup_logger(__name__)


class MetricsAnalyzer:
    """Analyzes simulation metrics"""

    def __init__(self):
        pass

    def analyze_performance(self, metrics_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze overall performance"""
        if not metrics_history:
            return {}

        # Extract network loads
        loads = [m.get("network_state", {}).get("avg_load", 0)
                for m in metrics_history]

        # Extract overloaded nodes
        overloaded = [m.get("network_state", {}).get("overloaded_nodes", 0)
                     for m in metrics_history]

        analysis = {
            "network_load": {
                "mean": float(np.mean(loads)),
                "std": float(np.std(loads)),
                "min": float(np.min(loads)),
                "max": float(np.max(loads)),
                "median": float(np.median(loads))
            },
            "overloaded_nodes": {
                "mean": float(np.mean(overloaded)),
                "std": float(np.std(overloaded)),
                "max": int(np.max(overloaded))
            },
            "total_samples": len(metrics_history)
        }

        return analysis

    def detect_anomalies(
        self,
        metrics_history: List[Dict[str, Any]],
        threshold: float = 2.0
    ) -> List[Dict[str, Any]]:
        """Detect anomalies in metrics"""
        if len(metrics_history) < 10:
            return []

        loads = [m.get("network_state", {}).get("avg_load", 0)
                for m in metrics_history]

        mean_load = np.mean(loads)
        std_load = np.std(loads)

        anomalies = []
        for i, (metric, load) in enumerate(zip(metrics_history, loads)):
            z_score = abs((load - mean_load) / (std_load + 1e-10))

            if z_score > threshold:
                anomalies.append({
                    "step": metric.get("step", i),
                    "timestamp": metric.get("timestamp"),
                    "load": load,
                    "z_score": float(z_score),
                    "type": "high_load" if load > mean_load else "low_load"
                })

        return anomalies

    def calculate_defense_effectiveness(
        self,
        metrics_history: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Calculate defense effectiveness metrics"""
        if not metrics_history:
            return {}

        # Count successful defenses
        protected_changes = []
        for i in range(1, len(metrics_history)):
            prev_protected = metrics_history[i-1].get("network_state", {}).get("protected_nodes", 0)
            curr_protected = metrics_history[i].get("network_state", {}).get("protected_nodes", 0)
            protected_changes.append(curr_protected - prev_protected)

        effectiveness = {
            "avg_protection_increase": float(np.mean(protected_changes)) if protected_changes else 0,
            "total_protected_increase": sum(max(0, c) for c in protected_changes),
            "protection_stability": 1.0 - (float(np.std(protected_changes)) / (float(np.mean(protected_changes)) + 1e-10))
                if protected_changes else 0
        }

        return effectiveness

    def generate_summary(self, metrics_history: List[Dict[str, Any]]) -> str:
        """Generate human-readable summary"""
        if not metrics_history:
            return "No metrics available"

        performance = self.analyze_performance(metrics_history)
        anomalies = self.detect_anomalies(metrics_history)
        effectiveness = self.calculate_defense_effectiveness(metrics_history)

        summary = f"""
Simulation Metrics Summary
=========================
Total Samples: {performance.get('total_samples', 0)}

Network Load:
  Mean: {performance.get('network_load', {}).get('mean', 0):.2f}
  Std Dev: {performance.get('network_load', {}).get('std', 0):.2f}
  Range: [{performance.get('network_load', {}).get('min', 0):.2f}, {performance.get('network_load', {}).get('max', 0):.2f}]

Overloaded Nodes:
  Mean: {performance.get('overloaded_nodes', {}).get('mean', 0):.2f}
  Max: {performance.get('overloaded_nodes', {}).get('max', 0)}

Defense Effectiveness:
  Avg Protection Increase: {effectiveness.get('avg_protection_increase', 0):.2f}
  Protection Stability: {effectiveness.get('protection_stability', 0):.2f}

Anomalies Detected: {len(anomalies)}
"""
        return summary

