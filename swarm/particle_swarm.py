"""
Particle Swarm Optimization (PSO)
Implements PSO for optimizing defense strategies
"""
import numpy as np
from typing import List, Dict, Any, Callable

from utils.logger import setup_logger
from utils.config import get_settings

logger = setup_logger(__name__)
settings = get_settings()


class Particle:
    """Represents a single particle in PSO"""

    def __init__(self, dimensions: int):
        self.position = np.random.rand(dimensions)
        self.velocity = np.random.rand(dimensions) * 0.1
        self.best_position = self.position.copy()
        self.best_fitness = float('-inf')
        self.fitness = float('-inf')


class ParticleSwarmOptimizer:
    """Particle Swarm Optimization algorithm"""

    def __init__(
        self,
        num_particles: int = None,
        dimensions: int = 4,
        inertia: float = None,
        cognitive: float = None,
        social: float = None
    ):
        self.num_particles = num_particles or settings.SWARM_SIZE
        self.dimensions = dimensions
        self.inertia = inertia or settings.PSO_INERTIA
        self.cognitive = cognitive or settings.PSO_COGNITIVE
        self.social = social or settings.PSO_SOCIAL

        # Initialize particles
        self.particles: List[Particle] = [
            Particle(dimensions) for _ in range(self.num_particles)
        ]

        # Global best
        self.global_best_position = np.random.rand(dimensions)
        self.global_best_fitness = float('-inf')

        # Statistics
        self.iterations = 0
        self.fitness_history = []

    def optimize(
        self,
        fitness_function: Callable[[np.ndarray], float],
        max_iterations: int = 100
    ) -> np.ndarray:
        """Run PSO optimization"""
        logger.info(f"Starting PSO optimization with {self.num_particles} particles")

        for iteration in range(max_iterations):
            # Evaluate fitness for all particles
            for particle in self.particles:
                particle.fitness = fitness_function(particle.position)

                # Update personal best
                if particle.fitness > particle.best_fitness:
                    particle.best_fitness = particle.fitness
                    particle.best_position = particle.position.copy()

                # Update global best
                if particle.fitness > self.global_best_fitness:
                    self.global_best_fitness = particle.fitness
                    self.global_best_position = particle.position.copy()

            # Update velocities and positions
            for particle in self.particles:
                # Cognitive component
                cognitive_velocity = self.cognitive * np.random.rand() * \
                    (particle.best_position - particle.position)

                # Social component
                social_velocity = self.social * np.random.rand() * \
                    (self.global_best_position - particle.position)

                # Update velocity
                particle.velocity = (
                    self.inertia * particle.velocity +
                    cognitive_velocity +
                    social_velocity
                )

                # Update position
                particle.position += particle.velocity

                # Clip to valid range [0, 1]
                particle.position = np.clip(particle.position, 0, 1)

            self.iterations += 1
            self.fitness_history.append(self.global_best_fitness)

            if iteration % 10 == 0:
                logger.debug(
                    f"Iteration {iteration}: Best fitness = {self.global_best_fitness:.4f}"
                )

        logger.info(
            f"PSO completed: Best fitness = {self.global_best_fitness:.4f}"
        )
        return self.global_best_position

    def get_best_solution(self) -> Dict[str, Any]:
        """Get the best solution found"""
        return {
            "position": self.global_best_position.tolist(),
            "fitness": self.global_best_fitness,
            "iterations": self.iterations
        }

    def reset(self):
        """Reset the optimizer"""
        self.particles = [
            Particle(self.dimensions) for _ in range(self.num_particles)
        ]
        self.global_best_position = np.random.rand(self.dimensions)
        self.global_best_fitness = float('-inf')
        self.iterations = 0
        self.fitness_history.clear()

