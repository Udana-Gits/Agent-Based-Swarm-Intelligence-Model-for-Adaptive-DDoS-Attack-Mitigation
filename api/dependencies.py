"""
Dependency injection for API endpoints
"""
from typing import Generator

from simulation.engine import SimulationEngine
from metrics.collector import MetricsCollector


# Singleton instances
_simulation_engine: SimulationEngine | None = None
_metrics_collector: MetricsCollector | None = None


def get_simulation_engine() -> Generator[SimulationEngine, None, None]:
    """Get or create simulation engine instance"""
    global _simulation_engine
    if _simulation_engine is None:
        _simulation_engine = SimulationEngine()
    yield _simulation_engine


def get_metrics_collector() -> Generator[MetricsCollector, None, None]:
    """Get or create metrics collector instance"""
    global _metrics_collector
    if _metrics_collector is None:
        _metrics_collector = MetricsCollector()
    yield _metrics_collector

