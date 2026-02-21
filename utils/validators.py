"""
Input Validators
Validation functions for API inputs and configuration
"""
from typing import Dict, Any, List
from pydantic import BaseModel, Field, validator


class SimulationConfig(BaseModel):
    """Validation model for simulation configuration"""
    num_defense_agents: int = Field(default=50, ge=1, le=1000)
    num_monitor_agents: int = Field(default=5, ge=1, le=100)
    simulation_speed: float = Field(default=1.0, ge=0.1, le=10.0)
    attack_probability: float = Field(default=0.1, ge=0.0, le=1.0)
    network_nodes: int = Field(default=1000, ge=10, le=10000)

    @validator('num_defense_agents')
    def validate_defense_agents(cls, v):
        if v < 1:
            raise ValueError('Must have at least 1 defense agent')
        return v


class NetworkConfig(BaseModel):
    """Validation model for network configuration"""
    num_nodes: int = Field(default=1000, ge=10, le=10000)
    num_servers: int = Field(default=10, ge=1, le=100)
    num_routers: int = Field(default=20, ge=1, le=200)

    @validator('num_servers')
    def validate_servers(cls, v, values):
        if 'num_nodes' in values and v > values['num_nodes']:
            raise ValueError('Number of servers cannot exceed total nodes')
        return v


class DefenseAction(BaseModel):
    """Validation model for defense actions"""
    action_type: str = Field(..., regex="^(protect|block|monitor|rate_limit)$")
    target_node: str
    level: int = Field(default=1, ge=1, le=10)


def validate_simulation_config(config: Dict[str, Any]) -> SimulationConfig:
    """Validate simulation configuration"""
    return SimulationConfig(**config)


def validate_network_config(config: Dict[str, Any]) -> NetworkConfig:
    """Validate network configuration"""
    return NetworkConfig(**config)


def validate_defense_action(action: Dict[str, Any]) -> DefenseAction:
    """Validate defense action"""
    return DefenseAction(**action)


def validate_metric_query(limit: int = 100, offset: int = 0) -> Dict[str, int]:
    """Validate metrics query parameters"""
    if limit < 1:
        limit = 1
    if limit > 1000:
        limit = 1000
    if offset < 0:
        offset = 0

    return {"limit": limit, "offset": offset}

