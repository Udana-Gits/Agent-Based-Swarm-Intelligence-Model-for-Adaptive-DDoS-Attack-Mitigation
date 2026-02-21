"""
Simple Simulation Engine for DDoS Defense Visualization
"""
import random
import asyncio
from typing import Dict, Any


class SimulationState:
    """Holds the current state of the simulation"""
    def __init__(self):
        self.step = 0
        self.server_load = 0.0
        self.active_attackers = 0
        self.active_legitimate = 0
        self.active_defenders = 0
        self.blocked_traffic = 0
        self.legit_traffic_served = 0
        self.total_requests = 0


class SimulationEngine:
    """
    Simple simulation engine for DDoS defense
    """

    def __init__(self):
        self.state = SimulationState()
        self.running = False
        self.step_count = 0

        # Initialize with some default values
        self.state.active_attackers = 10
        self.state.active_legitimate = 50
        self.state.active_defenders = 5

    def reset(self):
        """Reset the simulation to initial state"""
        self.state = SimulationState()
        self.state.active_attackers = 10
        self.state.active_legitimate = 50
        self.state.active_defenders = 5
        self.step_count = 0
        self.running = False

    def step(self):
        """Execute one simulation step"""
        if not self.running:
            return self.state

        self.step_count += 1
        self.state.step = self.step_count

        # Simulate traffic
        attack_traffic = self.state.active_attackers * random.randint(5, 15)
        legit_traffic = self.state.active_legitimate * random.randint(1, 3)

        self.state.total_requests = attack_traffic + legit_traffic

        # Simple defense logic
        defense_capacity = self.state.active_defenders * 10
        blocked = min(attack_traffic, defense_capacity)

        self.state.blocked_traffic = blocked
        self.state.legit_traffic_served = legit_traffic

        # Calculate server load
        unblocked_attacks = attack_traffic - blocked
        total_load = (unblocked_attacks + legit_traffic) / 1000.0
        self.state.server_load = min(1.0, max(0.0, total_load))

        # Vary agent counts slightly
        if random.random() < 0.1:
            self.state.active_attackers = max(5, self.state.active_attackers + random.randint(-2, 3))

        return self.state

    def get_state(self) -> Dict[str, Any]:
        """Get current simulation state as dict"""
        return {
            'step': self.state.step,
            'server_load': self.state.server_load,
            'active_attackers': self.state.active_attackers,
            'active_legitimate': self.state.active_legitimate,
            'active_defenders': self.state.active_defenders,
            'blocked_traffic': self.state.blocked_traffic,
            'legit_traffic_served': self.state.legit_traffic_served,
            'total_requests': self.state.total_requests
        }

    def is_running(self) -> bool:
        """Check if simulation is running"""
        return self.running

    def get_status(self) -> Dict[str, Any]:
        """Get current simulation status"""
        return self.get_state()

    def get_metrics(self) -> Dict[str, Any]:
        """Get simulation metrics"""
        return {
            'attacks_successful': max(0, int(self.state.server_load * 100)),
            'false_positives': 0,
            'detection_time': 0.5
        }

    async def start(self, config: Dict[str, Any] = None):
        """Start the simulation"""
        self.running = True
        if config:
            defense_mode = config.get('defense_mode', 'normal')
            if defense_mode == 'swarm':
                self.state.active_defenders = 10
            else:
                self.state.active_defenders = 5

    async def stop(self):
        """Stop the simulation"""
        self.running = False

