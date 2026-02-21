"""
Swarm Coordinator
Coordinates swarm intelligence algorithms for defense optimization
"""
from typing import List, Dict, Any
import numpy as np

from swarm.particle_swarm import ParticleSwarmOptimizer
from swarm.ant_colony import AntColonyOptimizer
from utils.logger import setup_logger

logger = setup_logger(__name__)


class SwarmCoordinator:
    """Coordinates swarm-based defense strategies"""

    def __init__(self):
        self.pso = ParticleSwarmOptimizer()
        self.aco = None  # Initialize when needed
        self.coordination_history = []

    async def coordinate(
        self,
        agents: List,
        network_state: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Coordinate agents using swarm intelligence"""
        if not agents:
            return {"target_nodes": [], "action": "none"}

        # Use PSO to optimize defense allocation
        defense_strategy = self._optimize_defense_strategy(network_state)

        # Determine target nodes based on strategy
        target_nodes = self._select_target_nodes(network_state, defense_strategy)

        # Determine collective action
        action = self._determine_action(network_state, defense_strategy)

        coordination_decision = {
            "target_nodes": target_nodes,
            "action": action,
            "strategy": defense_strategy,
            "num_agents": len(agents)
        }

        self.coordination_history.append(coordination_decision)

        return coordination_decision

    def _optimize_defense_strategy(
        self,
        network_state: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Optimize defense strategy using PSO"""
        avg_load = network_state.get("avg_load", 0)
        overloaded = network_state.get("overloaded_nodes", 0)
        protected = network_state.get("protected_nodes", 0)
        total_nodes = network_state.get("total_nodes", 1)

        # Define fitness function
        def fitness_function(position: np.ndarray) -> float:
            # position represents: [protection_level, resource_allocation,
            #                       response_speed, coverage]
            protection_level = position[0]
            resource_allocation = position[1]
            response_speed = position[2]
            coverage = position[3]

            # Calculate fitness based on network state
            fitness = 0.0

            # Reward high protection when load is high
            if avg_load > 10:
                fitness += protection_level * 10

            # Reward efficient resource allocation
            fitness += resource_allocation * 5

            # Reward fast response under attack
            if overloaded > 5:
                fitness += response_speed * 8

            # Reward good coverage
            coverage_ratio = protected / max(1, total_nodes)
            fitness += (coverage - coverage_ratio) * 3

            return fitness

        # Run PSO (quick optimization with few iterations)
        best_position = self.pso.optimize(fitness_function, max_iterations=10)

        return {
            "protection_level": float(best_position[0]),
            "resource_allocation": float(best_position[1]),
            "response_speed": float(best_position[2]),
            "coverage": float(best_position[3])
        }

    def _select_target_nodes(
        self,
        network_state: Dict[str, Any],
        strategy: Dict[str, Any]
    ) -> List[str]:
        """Select nodes to apply coordinated defense"""
        nodes = network_state.get("nodes", [])

        if not nodes:
            return []

        # Prioritize based on strategy
        coverage = strategy.get("coverage", 0.5)
        num_targets = max(1, int(len(nodes) * coverage))

        # Sort nodes by load and protection status
        sorted_nodes = sorted(
            nodes,
            key=lambda n: (not n.get("is_protected", False), n.get("load", 0)),
            reverse=True
        )

        # Select top targets
        target_nodes = [n["node_id"] for n in sorted_nodes[:num_targets]]

        return target_nodes

    def _determine_action(
        self,
        network_state: Dict[str, Any],
        strategy: Dict[str, Any]
    ) -> str:
        """Determine coordinated action based on strategy"""
        avg_load = network_state.get("avg_load", 0)
        overloaded = network_state.get("overloaded_nodes", 0)
        protection_level = strategy.get("protection_level", 0.5)

        # Decision logic
        if overloaded > 10 and avg_load > 20:
            return "protect" if protection_level > 0.6 else "block"
        elif overloaded > 5:
            return "protect"
        elif avg_load > 10:
            return "rate_limit"
        else:
            return "monitor"

    def get_coordination_stats(self) -> Dict[str, Any]:
        """Get coordination statistics"""
        if not self.coordination_history:
            return {"total_coordinations": 0}

        actions = [h["action"] for h in self.coordination_history]
        action_counts = {}
        for action in actions:
            action_counts[action] = action_counts.get(action, 0) + 1

        return {
            "total_coordinations": len(self.coordination_history),
            "action_distribution": action_counts,
            "avg_targets": np.mean([
                len(h["target_nodes"]) for h in self.coordination_history
            ]) if self.coordination_history else 0
        }

    def reset(self):
        """Reset coordinator"""
        self.pso.reset()
        self.coordination_history.clear()
        logger.info("Swarm coordinator reset")

