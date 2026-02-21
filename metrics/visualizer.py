"""
Metrics Visualizer
Creates visualizations for metrics
"""
from typing import List, Dict, Any
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import numpy as np

from utils.logger import setup_logger

logger = setup_logger(__name__)


class MetricsVisualizer:
    """Visualizes simulation metrics"""

    def __init__(self):
        self.figures = []

    def plot_network_load(
        self,
        metrics_history: List[Dict[str, Any]],
        save_path: str = "network_load.png"
    ):
        """Plot network load over time"""
        if not metrics_history:
            logger.warning("No metrics to plot")
            return

        steps = [m.get("step", i) for i, m in enumerate(metrics_history)]
        loads = [m.get("network_state", {}).get("avg_load", 0)
                for m in metrics_history]

        plt.figure(figsize=(12, 6))
        plt.plot(steps, loads, label="Average Load", linewidth=2)
        plt.axhline(y=10, color='orange', linestyle='--', label="Warning Threshold")
        plt.axhline(y=20, color='red', linestyle='--', label="Critical Threshold")
        plt.xlabel("Simulation Step")
        plt.ylabel("Network Load")
        plt.title("Network Load Over Time")
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(save_path, dpi=150)
        plt.close()

        logger.info(f"Network load plot saved to {save_path}")

    def plot_defense_metrics(
        self,
        metrics_history: List[Dict[str, Any]],
        save_path: str = "defense_metrics.png"
    ):
        """Plot defense-related metrics"""
        if not metrics_history:
            logger.warning("No metrics to plot")
            return

        steps = [m.get("step", i) for i, m in enumerate(metrics_history)]
        overloaded = [m.get("network_state", {}).get("overloaded_nodes", 0)
                     for m in metrics_history]
        protected = [m.get("network_state", {}).get("protected_nodes", 0)
                    for m in metrics_history]

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))

        # Overloaded nodes
        ax1.plot(steps, overloaded, color='red', linewidth=2)
        ax1.set_xlabel("Simulation Step")
        ax1.set_ylabel("Overloaded Nodes")
        ax1.set_title("Overloaded Nodes Over Time")
        ax1.grid(True, alpha=0.3)

        # Protected nodes
        ax2.plot(steps, protected, color='green', linewidth=2)
        ax2.set_xlabel("Simulation Step")
        ax2.set_ylabel("Protected Nodes")
        ax2.set_title("Protected Nodes Over Time")
        ax2.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(save_path, dpi=150)
        plt.close()

        logger.info(f"Defense metrics plot saved to {save_path}")

    def plot_attack_statistics(
        self,
        metrics_history: List[Dict[str, Any]],
        save_path: str = "attack_stats.png"
    ):
        """Plot attack statistics"""
        if not metrics_history:
            logger.warning("No metrics to plot")
            return

        steps = [m.get("step", i) for i, m in enumerate(metrics_history)]
        attacks = [m.get("attacks", 0) for m in metrics_history]

        plt.figure(figsize=(12, 6))
        plt.bar(steps, attacks, color='darkred', alpha=0.7)
        plt.xlabel("Simulation Step")
        plt.ylabel("Number of Attacks")
        plt.title("Attack Frequency Over Time")
        plt.grid(True, alpha=0.3, axis='y')
        plt.tight_layout()
        plt.savefig(save_path, dpi=150)
        plt.close()

        logger.info(f"Attack statistics plot saved to {save_path}")

    def create_dashboard(
        self,
        metrics_history: List[Dict[str, Any]],
        save_path: str = "dashboard.png"
    ):
        """Create comprehensive dashboard"""
        if not metrics_history:
            logger.warning("No metrics to plot")
            return

        fig = plt.figure(figsize=(16, 12))
        gs = fig.add_gridspec(3, 2, hspace=0.3, wspace=0.3)

        steps = [m.get("step", i) for i, m in enumerate(metrics_history)]
        loads = [m.get("network_state", {}).get("avg_load", 0)
                for m in metrics_history]
        overloaded = [m.get("network_state", {}).get("overloaded_nodes", 0)
                     for m in metrics_history]
        protected = [m.get("network_state", {}).get("protected_nodes", 0)
                    for m in metrics_history]
        attacks = [m.get("attacks", 0) for m in metrics_history]

        # Network load
        ax1 = fig.add_subplot(gs[0, :])
        ax1.plot(steps, loads, linewidth=2, color='blue')
        ax1.set_title("Network Load Over Time", fontsize=14, fontweight='bold')
        ax1.set_ylabel("Average Load")
        ax1.grid(True, alpha=0.3)

        # Overloaded nodes
        ax2 = fig.add_subplot(gs[1, 0])
        ax2.plot(steps, overloaded, linewidth=2, color='red')
        ax2.set_title("Overloaded Nodes", fontsize=12, fontweight='bold')
        ax2.set_ylabel("Count")
        ax2.grid(True, alpha=0.3)

        # Protected nodes
        ax3 = fig.add_subplot(gs[1, 1])
        ax3.plot(steps, protected, linewidth=2, color='green')
        ax3.set_title("Protected Nodes", fontsize=12, fontweight='bold')
        ax3.set_ylabel("Count")
        ax3.grid(True, alpha=0.3)

        # Attack frequency
        ax4 = fig.add_subplot(gs[2, 0])
        ax4.bar(steps, attacks, color='darkred', alpha=0.7)
        ax4.set_title("Attack Frequency", fontsize=12, fontweight='bold')
        ax4.set_xlabel("Simulation Step")
        ax4.set_ylabel("Attacks")
        ax4.grid(True, alpha=0.3, axis='y')

        # Load distribution
        ax5 = fig.add_subplot(gs[2, 1])
        ax5.hist(loads, bins=20, color='purple', alpha=0.7, edgecolor='black')
        ax5.set_title("Load Distribution", fontsize=12, fontweight='bold')
        ax5.set_xlabel("Load Value")
        ax5.set_ylabel("Frequency")
        ax5.grid(True, alpha=0.3, axis='y')

        plt.suptitle("DDoS Defense Simulation Dashboard",
                    fontsize=16, fontweight='bold', y=0.995)

        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        plt.close()

        logger.info(f"Dashboard saved to {save_path}")

