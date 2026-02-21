"""
Time-Step Based Simulation Engine
Manages attacker, legitimate, and defender agents with Q-learning integration
"""
import asyncio
import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime
from dataclasses import dataclass, field

from utils.logger import setup_logger
from utils.config import get_settings

logger = setup_logger(__name__)
settings = get_settings()


@dataclass
class Agent:
    """Base agent representation"""
    agent_id: str
    agent_type: str  # 'attacker', 'legitimate', 'defender'
    is_active: bool = True
    request_rate: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SimulationState:
    """Complete simulation state at a given time step"""
    step: int
    server_load: float
    blocked_traffic: int
    legit_traffic_served: int
    total_requests: int
    active_attackers: int
    active_legitimate: int
    active_defenders: int
    attacker_requests: int
    legitimate_requests: int
    detection_accuracy: float
    false_positive_rate: float
    server_capacity: float
    timestamp: str


class SimulationEngine:
    """
    Time-step based simulation engine for DDoS attack and defense
    Designed to integrate with Q-learning defender agents
    """

    def __init__(
        self,
        server_capacity: float = 1000.0,
        initial_attackers: int = 10,
        initial_legitimate: int = 50,
        initial_defenders: int = 5
    ):
        """
        Initialize simulation engine

        Args:
            server_capacity: Maximum requests per time step the server can handle
            initial_attackers: Initial number of attacker agents
            initial_legitimate: Initial number of legitimate user agents
            initial_defenders: Initial number of defender agents
        """
        # Simulation metadata
        self.simulation_id: Optional[str] = None
        self.running: bool = False
        self.current_step: int = 0
        self.start_time: Optional[datetime] = None

        # Server configuration
        self.server_capacity: float = server_capacity
        self.load_threshold: float = 0.8  # 80% capacity triggers alerts

        # Agents
        self.attacker_agents: List[Agent] = []
        self.legitimate_agents: List[Agent] = []
        self.defender_agents: List[Agent] = []

        # Initial agent counts
        self.initial_attackers = initial_attackers
        self.initial_legitimate = initial_legitimate
        self.initial_defenders = initial_defenders

        # Simulation state tracking
        self.server_load: float = 0.0
        self.blocked_traffic: int = 0
        self.legit_traffic_served: int = 0
        self.total_requests: int = 0
        self.attacker_requests_count: int = 0
        self.legitimate_requests_count: int = 0

        # Defense metrics
        self.true_positives: int = 0  # Correctly blocked attackers
        self.false_positives: int = 0  # Incorrectly blocked legitimate users
        self.true_negatives: int = 0  # Correctly allowed legitimate users
        self.false_negatives: int = 0  # Missed attackers

        # State history for learning
        self.state_history: List[SimulationState] = []
        self.max_history: int = 1000

        # Q-learning integration data
        self.defender_actions: List[Dict[str, Any]] = []
        self.rewards_history: List[float] = []

        logger.info("Simulation engine initialized")

    def step(self) -> SimulationState:
        """
        Execute one time step of the simulation

        Returns:
            SimulationState: Current state after the step
        """
        if not self.running:
            logger.warning("Cannot step: simulation not running")
            return self.get_state()

        # 1. Generate requests from all agents
        attacker_requests = self._generate_attacker_requests()
        legitimate_requests = self._generate_legitimate_requests()

        # 2. Apply defender filtering (Q-learning agents decide here)
        filtered_attackers, filtered_legitimate = self._apply_defense_filtering(
            attacker_requests,
            legitimate_requests
        )

        # 3. Calculate server load
        total_incoming = filtered_attackers + filtered_legitimate
        self.server_load = min(total_incoming / self.server_capacity, 1.0)

        # 4. Process requests based on server capacity
        served_requests = self._process_requests(filtered_legitimate, total_incoming)

        # 5. Update metrics
        self._update_metrics(
            attacker_requests,
            legitimate_requests,
            filtered_attackers,
            filtered_legitimate,
            served_requests
        )

        # 6. Increment step counter
        self.current_step += 1

        # 7. Get current state and save to history
        current_state = self.get_state()
        self._save_state_to_history(current_state)

        logger.debug(f"Step {self.current_step}: Load={self.server_load:.2f}, "
                    f"Served={self.legit_traffic_served}, Blocked={self.blocked_traffic}")

        return current_state

    def reset(self) -> SimulationState:
        """
        Reset simulation to initial state

        Returns:
            SimulationState: Initial state after reset
        """
        logger.info("Resetting simulation")

        # Reset simulation metadata
        self.simulation_id = str(uuid.uuid4())
        self.current_step = 0
        self.start_time = datetime.utcnow()
        self.running = False

        # Reset server state
        self.server_load = 0.0
        self.blocked_traffic = 0
        self.legit_traffic_served = 0
        self.total_requests = 0
        self.attacker_requests_count = 0
        self.legitimate_requests_count = 0

        # Reset defense metrics
        self.true_positives = 0
        self.false_positives = 0
        self.true_negatives = 0
        self.false_negatives = 0

        # Clear agents and reinitialize
        self.attacker_agents.clear()
        self.legitimate_agents.clear()
        self.defender_agents.clear()

        self._initialize_agents()

        # Clear histories
        self.state_history.clear()
        self.defender_actions.clear()
        self.rewards_history.clear()

        logger.info(f"Simulation reset with ID: {self.simulation_id}")

        return self.get_state()

    def get_state(self) -> SimulationState:
        """
        Get current simulation state

        Returns:
            SimulationState: Complete state information
        """
        # Calculate detection accuracy
        total_detections = self.true_positives + self.false_negatives
        detection_accuracy = (
            self.true_positives / total_detections
            if total_detections > 0 else 0.0
        )

        # Calculate false positive rate
        total_legitimate = self.true_negatives + self.false_positives
        false_positive_rate = (
            self.false_positives / total_legitimate
            if total_legitimate > 0 else 0.0
        )

        return SimulationState(
            step=self.current_step,
            server_load=self.server_load,
            blocked_traffic=self.blocked_traffic,
            legit_traffic_served=self.legit_traffic_served,
            total_requests=self.total_requests,
            active_attackers=len([a for a in self.attacker_agents if a.is_active]),
            active_legitimate=len([a for a in self.legitimate_agents if a.is_active]),
            active_defenders=len([a for a in self.defender_agents if a.is_active]),
            attacker_requests=self.attacker_requests_count,
            legitimate_requests=self.legitimate_requests_count,
            detection_accuracy=detection_accuracy,
            false_positive_rate=false_positive_rate,
            server_capacity=self.server_capacity,
            timestamp=datetime.utcnow().isoformat()
        )

    def get_state_for_rl(self) -> Dict[str, float]:
        """
        Get state representation optimized for Q-learning

        Returns:
            Dict with normalized state features for RL agent
        """
        state = self.get_state()

        return {
            'server_load': state.server_load,
            'attacker_ratio': (
                state.active_attackers /
                (state.active_attackers + state.active_legitimate + 1)
            ),
            'blocked_ratio': (
                state.blocked_traffic / (state.total_requests + 1)
            ),
            'detection_accuracy': state.detection_accuracy,
            'false_positive_rate': state.false_positive_rate,
            'request_rate': (
                state.total_requests / (state.step + 1)
            )
        }

    def calculate_reward(self, previous_state: SimulationState) -> float:
        """
        Calculate reward for Q-learning based on state transition

        Args:
            previous_state: Previous simulation state

        Returns:
            Reward value (higher is better)
        """
        current_state = self.get_state()

        reward = 0.0

        # Positive reward for serving legitimate traffic
        legit_served_delta = (
            current_state.legit_traffic_served -
            previous_state.legit_traffic_served
        )
        reward += legit_served_delta * 1.0

        # Positive reward for blocking attackers
        blocked_delta = current_state.blocked_traffic - previous_state.blocked_traffic
        if blocked_delta > 0:
            reward += blocked_delta * 0.5

        # Negative reward for high server load
        if current_state.server_load > self.load_threshold:
            reward -= (current_state.server_load - self.load_threshold) * 10.0

        # Penalty for false positives
        fp_delta = (
            current_state.false_positive_rate -
            previous_state.false_positive_rate
        )
        if fp_delta > 0:
            reward -= fp_delta * 5.0

        # Bonus for high detection accuracy
        if current_state.detection_accuracy > 0.9:
            reward += 2.0

        return reward

    # ============================================
    # Agent Management Methods
    # ============================================

    def add_attacker(self, request_rate: float = 10.0) -> Agent:
        """Add an attacker agent"""
        agent = Agent(
            agent_id=f"attacker_{len(self.attacker_agents)}",
            agent_type="attacker",
            request_rate=request_rate
        )
        self.attacker_agents.append(agent)
        logger.debug(f"Added attacker agent: {agent.agent_id}")
        return agent

    def add_legitimate_user(self, request_rate: float = 1.0) -> Agent:
        """Add a legitimate user agent"""
        agent = Agent(
            agent_id=f"legitimate_{len(self.legitimate_agents)}",
            agent_type="legitimate",
            request_rate=request_rate
        )
        self.legitimate_agents.append(agent)
        logger.debug(f"Added legitimate agent: {agent.agent_id}")
        return agent

    def add_defender(self, metadata: Dict[str, Any] = None) -> Agent:
        """Add a defender agent (for Q-learning integration)"""
        agent = Agent(
            agent_id=f"defender_{len(self.defender_agents)}",
            agent_type="defender",
            metadata=metadata or {}
        )
        self.defender_agents.append(agent)
        logger.debug(f"Added defender agent: {agent.agent_id}")
        return agent

    def remove_agent(self, agent_id: str) -> bool:
        """Remove an agent by ID"""
        for agent_list in [self.attacker_agents, self.legitimate_agents, self.defender_agents]:
            for agent in agent_list:
                if agent.agent_id == agent_id:
                    agent_list.remove(agent)
                    logger.debug(f"Removed agent: {agent_id}")
                    return True
        return False

    # ============================================
    # Async Methods for Integration
    # ============================================

    async def start(self, config: Dict[str, Any] = None):
        """Start the simulation (async version for integration)"""
        if config is None:
            config = {}

        self.running = True
        self.reset()

        # Apply configuration
        if 'server_capacity' in config:
            self.server_capacity = config['server_capacity']
        if 'initial_attackers' in config:
            self.initial_attackers = config['initial_attackers']
        if 'initial_legitimate' in config:
            self.initial_legitimate = config['initial_legitimate']
        if 'initial_defenders' in config:
            self.initial_defenders = config['initial_defenders']

        self._initialize_agents()

        logger.info(f"Simulation started: {self.simulation_id}")

    async def stop(self):
        """Stop the simulation (async version for integration)"""
        self.running = False
        logger.info(f"Simulation stopped at step {self.current_step}")

    def is_running(self) -> bool:
        """Check if simulation is running"""
        return self.running

    def get_status(self) -> Dict[str, Any]:
        """Get simulation status for API"""
        return {
            "simulation_id": self.simulation_id,
            "running": self.running,
            "current_step": self.current_step,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "elapsed_time": (
                (datetime.utcnow() - self.start_time).total_seconds()
                if self.start_time else 0
            ),
            "server_load": self.server_load,
            "total_agents": (
                len(self.attacker_agents) +
                len(self.legitimate_agents) +
                len(self.defender_agents)
            )
        }

    def get_metrics(self) -> Dict[str, Any]:
        """Get current metrics for API"""
        state = self.get_state()
        return {
            "step": state.step,
            "server_load": state.server_load,
            "blocked_traffic": state.blocked_traffic,
            "legit_traffic_served": state.legit_traffic_served,
            "total_requests": state.total_requests,
            "detection_accuracy": state.detection_accuracy,
            "false_positive_rate": state.false_positive_rate,
            "active_attackers": state.active_attackers,
            "active_legitimate": state.active_legitimate,
            "active_defenders": state.active_defenders
        }

    def get_metrics_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get historical metrics (for compatibility)"""
        states = self.state_history[-limit:] if limit else self.state_history
        return [
            {
                "step": s.step,
                "server_load": s.server_load,
                "blocked_traffic": s.blocked_traffic,
                "legit_traffic_served": s.legit_traffic_served,
                "total_requests": s.total_requests,
                "timestamp": s.timestamp
            }
            for s in states
        ]

    # ============================================
    # Private Helper Methods
    # ============================================

    def _initialize_agents(self):
        """Initialize agents with configured counts"""
        # Create attackers
        for _ in range(self.initial_attackers):
            self.add_attacker(request_rate=10.0)

        # Create legitimate users
        for _ in range(self.initial_legitimate):
            self.add_legitimate_user(request_rate=1.0)

        # Create defenders
        for _ in range(self.initial_defenders):
            self.add_defender()

        logger.info(
            f"Initialized {len(self.attacker_agents)} attackers, "
            f"{len(self.legitimate_agents)} legitimate users, "
            f"{len(self.defender_agents)} defenders"
        )

    def _generate_attacker_requests(self) -> int:
        """Generate requests from attacker agents"""
        total_requests = 0
        for agent in self.attacker_agents:
            if agent.is_active:
                total_requests += int(agent.request_rate)
        return total_requests

    def _generate_legitimate_requests(self) -> int:
        """Generate requests from legitimate agents"""
        total_requests = 0
        for agent in self.legitimate_agents:
            if agent.is_active:
                total_requests += int(agent.request_rate)
        return total_requests

    def _apply_defense_filtering(
        self,
        attacker_requests: int,
        legitimate_requests: int
    ) -> tuple[int, int]:
        """
        Apply defense filtering (placeholder for Q-learning integration)

        This is where Q-learning defender agents would make decisions
        about which traffic to block

        Returns:
            Tuple of (filtered_attacker_requests, filtered_legitimate_requests)
        """
        # Simple rule-based filtering (to be replaced by Q-learning)
        # Block percentage of attacker traffic
        block_rate = 0.7 if len(self.defender_agents) > 0 else 0.3

        blocked_attackers = int(attacker_requests * block_rate)
        passed_attackers = attacker_requests - blocked_attackers

        # Some legitimate traffic might be incorrectly blocked (false positives)
        false_positive_rate = 0.05 if len(self.defender_agents) > 0 else 0.1
        blocked_legitimate = int(legitimate_requests * false_positive_rate)
        passed_legitimate = legitimate_requests - blocked_legitimate

        # Update defense metrics
        self.true_positives += blocked_attackers
        self.false_negatives += passed_attackers
        self.false_positives += blocked_legitimate
        self.true_negatives += passed_legitimate

        # Update blocked traffic count
        self.blocked_traffic += blocked_attackers + blocked_legitimate

        return passed_attackers, passed_legitimate

    def _process_requests(
        self,
        legitimate_requests: int,
        total_incoming: int
    ) -> int:
        """
        Process requests based on server capacity

        Returns:
            Number of requests actually served
        """
        available_capacity = int(self.server_capacity)

        if total_incoming <= available_capacity:
            # Server can handle all traffic
            served = legitimate_requests
        else:
            # Server overloaded - serve proportionally
            serve_ratio = available_capacity / total_incoming
            served = int(legitimate_requests * serve_ratio)

        return served

    def _update_metrics(
        self,
        attacker_requests: int,
        legitimate_requests: int,
        filtered_attackers: int,
        filtered_legitimate: int,
        served_requests: int
    ):
        """Update simulation metrics"""
        self.attacker_requests_count += attacker_requests
        self.legitimate_requests_count += legitimate_requests
        self.total_requests += attacker_requests + legitimate_requests
        self.legit_traffic_served += served_requests

    def _save_state_to_history(self, state: SimulationState):
        """Save state to history with size limit"""
        self.state_history.append(state)
        if len(self.state_history) > self.max_history:
            self.state_history.pop(0)

