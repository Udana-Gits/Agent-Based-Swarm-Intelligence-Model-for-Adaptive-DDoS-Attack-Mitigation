"""
Configuration Management
Manages application configuration using environment variables
"""
from typing import List
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings"""

    # Server Configuration
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # CORS Configuration
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]

    # Simulation Parameters
    MAX_AGENTS: int = 100
    SIMULATION_SPEED: float = 1.0
    SIMULATION_DURATION: int = 300

    # Q-Learning Parameters
    Q_LEARNING_RATE: float = 0.1
    Q_DISCOUNT_FACTOR: float = 0.95
    Q_EPSILON: float = 0.1
    Q_EPSILON_DECAY: float = 0.995

    # Swarm Parameters
    SWARM_SIZE: int = 50
    PSO_INERTIA: float = 0.5
    PSO_COGNITIVE: float = 1.5
    PSO_SOCIAL: float = 1.5

    # Network Parameters
    NETWORK_NODES: int = 1000
    ATTACK_THRESHOLD: float = 0.7
    NORMAL_TRAFFIC_RATE: int = 100

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()

