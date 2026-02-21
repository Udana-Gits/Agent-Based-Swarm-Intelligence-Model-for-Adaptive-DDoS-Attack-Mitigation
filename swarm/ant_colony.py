"""
Ant Colony Optimization (ACO)
Implements ACO for path finding and resource allocation
"""
import numpy as np
from typing import List, Dict, Any

from utils.logger import setup_logger

logger = setup_logger(__name__)


class Ant:
    """Represents a single ant in ACO"""

    def __init__(self, num_nodes: int):
        self.num_nodes = num_nodes
        self.path: List[int] = []
        self.visited = set()
        self.path_cost = 0.0

    def reset(self):
        """Reset ant for new iteration"""
        self.path.clear()
        self.visited.clear()
        self.path_cost = 0.0


class AntColonyOptimizer:
    """Ant Colony Optimization algorithm"""

    def __init__(
        self,
        num_ants: int = 20,
        num_nodes: int = 10,
        alpha: float = 1.0,
        beta: float = 2.0,
        evaporation_rate: float = 0.1,
        q: float = 100.0
    ):
        self.num_ants = num_ants
        self.num_nodes = num_nodes
        self.alpha = alpha  # Pheromone importance
        self.beta = beta    # Heuristic importance
        self.evaporation_rate = evaporation_rate
        self.q = q          # Pheromone deposit factor

        # Initialize pheromone matrix
        self.pheromones = np.ones((num_nodes, num_nodes))

        # Initialize ants
        self.ants: List[Ant] = [Ant(num_nodes) for _ in range(num_ants)]

        # Best solution
        self.best_path: List[int] = []
        self.best_cost = float('inf')

        # Statistics
        self.iterations = 0

    def optimize(
        self,
        distance_matrix: np.ndarray,
        max_iterations: int = 100
    ) -> List[int]:
        """Run ACO optimization"""
        logger.info(f"Starting ACO optimization with {self.num_ants} ants")

        for iteration in range(max_iterations):
            # Each ant constructs a solution
            for ant in self.ants:
                ant.reset()
                self._construct_solution(ant, distance_matrix)

                # Update best solution
                if ant.path_cost < self.best_cost:
                    self.best_cost = ant.path_cost
                    self.best_path = ant.path.copy()

            # Update pheromones
            self._update_pheromones()

            self.iterations += 1

            if iteration % 10 == 0:
                logger.debug(
                    f"Iteration {iteration}: Best cost = {self.best_cost:.4f}"
                )

        logger.info(f"ACO completed: Best cost = {self.best_cost:.4f}")
        return self.best_path

    def _construct_solution(self, ant: Ant, distance_matrix: np.ndarray):
        """Construct solution for one ant"""
        # Start at random node
        current_node = np.random.randint(0, self.num_nodes)
        ant.path.append(current_node)
        ant.visited.add(current_node)

        # Visit all nodes
        while len(ant.visited) < self.num_nodes:
            next_node = self._select_next_node(ant, current_node, distance_matrix)

            # Move to next node
            ant.path.append(next_node)
            ant.visited.add(next_node)
            ant.path_cost += distance_matrix[current_node, next_node]

            current_node = next_node

    def _select_next_node(
        self,
        ant: Ant,
        current_node: int,
        distance_matrix: np.ndarray
    ) -> int:
        """Select next node based on pheromones and heuristic"""
        unvisited = [n for n in range(self.num_nodes) if n not in ant.visited]

        if not unvisited:
            return current_node

        # Calculate probabilities
        probabilities = []
        for node in unvisited:
            pheromone = self.pheromones[current_node, node] ** self.alpha
            distance = distance_matrix[current_node, node]
            heuristic = (1.0 / (distance + 0.001)) ** self.beta
            probabilities.append(pheromone * heuristic)

        # Normalize probabilities
        total = sum(probabilities)
        if total > 0:
            probabilities = [p / total for p in probabilities]
        else:
            probabilities = [1.0 / len(unvisited)] * len(unvisited)

        # Select node based on probability
        selected_idx = np.random.choice(len(unvisited), p=probabilities)
        return unvisited[selected_idx]

    def _update_pheromones(self):
        """Update pheromone levels"""
        # Evaporation
        self.pheromones *= (1 - self.evaporation_rate)

        # Add new pheromones from ants
        for ant in self.ants:
            if ant.path_cost > 0:
                deposit = self.q / ant.path_cost

                for i in range(len(ant.path) - 1):
                    from_node = ant.path[i]
                    to_node = ant.path[i + 1]
                    self.pheromones[from_node, to_node] += deposit
                    self.pheromones[to_node, from_node] += deposit

    def get_best_solution(self) -> Dict[str, Any]:
        """Get the best solution found"""
        return {
            "path": self.best_path,
            "cost": self.best_cost,
            "iterations": self.iterations
        }

    def reset(self):
        """Reset the optimizer"""
        self.pheromones = np.ones((self.num_nodes, self.num_nodes))
        self.ants = [Ant(self.num_nodes) for _ in range(self.num_ants)]
        self.best_path = []
        self.best_cost = float('inf')
        self.iterations = 0

