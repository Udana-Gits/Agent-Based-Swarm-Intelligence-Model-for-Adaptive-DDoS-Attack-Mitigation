"""
Swarm Communication Logic for Defender Agents
Implements pheromone-like suspicion tracking with decay and neighbor influence
"""
import time
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from collections import defaultdict
import threading

from utils.logger import setup_logger

logger = setup_logger(__name__)


@dataclass
class SuspicionEntry:
    """Individual suspicion entry for an IP address"""
    value: float  # Suspicion score (0.0 to 1.0)
    last_updated: float  # Timestamp of last update
    update_count: int = 0  # Number of times updated
    contributors: List[str] = field(default_factory=list)  # Agent IDs that contributed


class SwarmCommunication:
    """
    Swarm communication system for defender agents

    Implements a pheromone-like suspicion table where:
    - Agents share suspicion scores for IP addresses
    - Suspicions decay over time like pheromones
    - Neighbors influence each other's decisions
    - Global consensus emerges from local interactions
    """

    def __init__(
        self,
        decay_rate: float = 0.1,
        decay_interval: float = 1.0,
        max_suspicion: float = 1.0,
        min_suspicion: float = 0.0,
        neighbor_influence_weight: float = 0.3
    ):
        """
        Initialize swarm communication system

        Args:
            decay_rate: Rate at which suspicion decays (0.0 to 1.0)
            decay_interval: Time interval for decay in seconds
            max_suspicion: Maximum suspicion value
            min_suspicion: Minimum suspicion value
            neighbor_influence_weight: Weight of neighbor influence (0.0 to 1.0)
        """
        # Suspicion table: IP -> SuspicionEntry
        self.suspicion_table: Dict[str, SuspicionEntry] = {}

        # Agent neighbor graph: agent_id -> list of neighbor agent_ids
        self.agent_neighbors: Dict[str, List[str]] = defaultdict(list)

        # Agent local suspicions: agent_id -> {ip -> suspicion}
        self.agent_local_suspicions: Dict[str, Dict[str, float]] = defaultdict(dict)

        # Configuration
        self.decay_rate = decay_rate
        self.decay_interval = decay_interval
        self.max_suspicion = max_suspicion
        self.min_suspicion = min_suspicion
        self.neighbor_influence_weight = neighbor_influence_weight

        # Thread safety
        self.lock = threading.Lock()

        # Statistics
        self.total_updates = 0
        self.total_decays = 0
        self.high_suspicion_count = 0

        logger.info(
            f"Swarm communication initialized: "
            f"decay_rate={decay_rate}, interval={decay_interval}s"
        )

    def update_suspicion(
        self,
        ip: str,
        value: float,
        agent_id: Optional[str] = None
    ) -> float:
        """
        Update suspicion score for an IP address

        Args:
            ip: IP address to update
            value: Suspicion value to add (0.0 to 1.0)
            agent_id: ID of the agent reporting suspicion

        Returns:
            Updated global suspicion value
        """
        with self.lock:
            current_time = time.time()

            # Get or create suspicion entry
            if ip not in self.suspicion_table:
                self.suspicion_table[ip] = SuspicionEntry(
                    value=0.0,
                    last_updated=current_time,
                    update_count=0,
                    contributors=[]
                )

            entry = self.suspicion_table[ip]

            # Update suspicion (additive with saturation)
            entry.value = min(
                self.max_suspicion,
                entry.value + value
            )
            entry.last_updated = current_time
            entry.update_count += 1

            # Track contributing agent
            if agent_id and agent_id not in entry.contributors:
                entry.contributors.append(agent_id)

            # Update agent's local suspicion
            if agent_id:
                self.agent_local_suspicions[agent_id][ip] = entry.value

            self.total_updates += 1

            # Track high suspicion IPs
            if entry.value >= 0.7:
                self.high_suspicion_count += 1

            logger.debug(
                f"Suspicion updated: IP={ip}, value={entry.value:.3f}, "
                f"agent={agent_id}, updates={entry.update_count}"
            )

            return entry.value

    def get_global_suspicion(self, ip: str) -> float:
        """
        Get global suspicion score for an IP address

        Args:
            ip: IP address to query

        Returns:
            Global suspicion value (0.0 to 1.0)
        """
        with self.lock:
            if ip not in self.suspicion_table:
                return 0.0

            return self.suspicion_table[ip].value

    def decay(self) -> int:
        """
        Apply decay to all suspicion scores (pheromone evaporation)

        Returns:
            Number of entries decayed
        """
        with self.lock:
            current_time = time.time()
            decayed_count = 0
            ips_to_remove = []

            for ip, entry in self.suspicion_table.items():
                # Calculate time since last update
                time_elapsed = current_time - entry.last_updated

                # Apply decay if enough time has passed
                if time_elapsed >= self.decay_interval:
                    # Exponential decay
                    decay_factor = self.decay_rate * (time_elapsed / self.decay_interval)
                    entry.value *= (1.0 - decay_factor)
                    entry.value = max(self.min_suspicion, entry.value)

                    decayed_count += 1

                    # Mark for removal if suspicion is too low
                    if entry.value < 0.01:
                        ips_to_remove.append(ip)

            # Remove entries with negligible suspicion
            for ip in ips_to_remove:
                del self.suspicion_table[ip]
                logger.debug(f"Removed IP {ip} (suspicion too low)")

            self.total_decays += 1

            logger.debug(
                f"Decay applied: {decayed_count} entries decayed, "
                f"{len(ips_to_remove)} removed"
            )

            return decayed_count

    def get_neighbor_influenced_suspicion(
        self,
        ip: str,
        agent_id: str
    ) -> float:
        """
        Get suspicion score influenced by neighbor agents

        Args:
            ip: IP address to query
            agent_id: Querying agent ID

        Returns:
            Suspicion value influenced by neighbors
        """
        with self.lock:
            # Get global suspicion
            global_suspicion = self.get_global_suspicion(ip)

            # Get agent's local suspicion
            local_suspicion = self.agent_local_suspicions.get(agent_id, {}).get(ip, 0.0)

            # Get neighbors' suspicions
            neighbors = self.agent_neighbors.get(agent_id, [])
            if not neighbors:
                # No neighbors, return global suspicion
                return global_suspicion

            # Calculate average neighbor suspicion
            neighbor_suspicions = []
            for neighbor_id in neighbors:
                neighbor_suspicion = self.agent_local_suspicions.get(
                    neighbor_id, {}
                ).get(ip, 0.0)
                neighbor_suspicions.append(neighbor_suspicion)

            avg_neighbor_suspicion = (
                sum(neighbor_suspicions) / len(neighbor_suspicions)
                if neighbor_suspicions else 0.0
            )

            # Combine local, global, and neighbor suspicions
            influenced_suspicion = (
                local_suspicion * (1.0 - self.neighbor_influence_weight) +
                avg_neighbor_suspicion * self.neighbor_influence_weight
            )

            # Bias towards global consensus
            influenced_suspicion = (influenced_suspicion + global_suspicion) / 2.0

            return min(self.max_suspicion, influenced_suspicion)

    def register_agent_neighbors(
        self,
        agent_id: str,
        neighbor_ids: List[str]
    ):
        """
        Register neighbor relationships for an agent

        Args:
            agent_id: Agent ID
            neighbor_ids: List of neighbor agent IDs
        """
        with self.lock:
            self.agent_neighbors[agent_id] = neighbor_ids
            logger.debug(
                f"Agent {agent_id} neighbors registered: {len(neighbor_ids)} neighbors"
            )

    def share_suspicion_with_neighbors(
        self,
        agent_id: str,
        ip: str,
        suspicion: float
    ):
        """
        Share suspicion score with neighbor agents

        Args:
            agent_id: Sharing agent ID
            ip: IP address
            suspicion: Suspicion value to share
        """
        with self.lock:
            neighbors = self.agent_neighbors.get(agent_id, [])

            for neighbor_id in neighbors:
                # Update neighbor's awareness of this suspicion
                if neighbor_id not in self.agent_local_suspicions:
                    self.agent_local_suspicions[neighbor_id] = {}

                # Neighbors get influenced by shared information
                current = self.agent_local_suspicions[neighbor_id].get(ip, 0.0)
                influenced = current + (suspicion * 0.5)  # 50% influence
                self.agent_local_suspicions[neighbor_id][ip] = min(
                    self.max_suspicion,
                    influenced
                )

            logger.debug(
                f"Agent {agent_id} shared suspicion for {ip} with {len(neighbors)} neighbors"
            )

    def get_top_suspicious_ips(
        self,
        limit: int = 10,
        threshold: float = 0.5
    ) -> List[Tuple[str, float]]:
        """
        Get top suspicious IP addresses

        Args:
            limit: Maximum number of IPs to return
            threshold: Minimum suspicion threshold

        Returns:
            List of (ip, suspicion) tuples sorted by suspicion
        """
        with self.lock:
            # Filter by threshold
            suspicious_ips = [
                (ip, entry.value)
                for ip, entry in self.suspicion_table.items()
                if entry.value >= threshold
            ]

            # Sort by suspicion (descending)
            suspicious_ips.sort(key=lambda x: x[1], reverse=True)

            return suspicious_ips[:limit]

    def get_suspicion_stats(self) -> Dict[str, any]:
        """
        Get statistics about suspicion tracking

        Returns:
            Dictionary with statistics
        """
        with self.lock:
            if not self.suspicion_table:
                return {
                    "total_ips": 0,
                    "avg_suspicion": 0.0,
                    "max_suspicion": 0.0,
                    "high_suspicion_ips": 0,
                    "total_updates": self.total_updates,
                    "total_decays": self.total_decays
                }

            suspicions = [entry.value for entry in self.suspicion_table.values()]
            high_suspicion = sum(1 for s in suspicions if s >= 0.7)

            return {
                "total_ips": len(self.suspicion_table),
                "avg_suspicion": sum(suspicions) / len(suspicions),
                "max_suspicion": max(suspicions),
                "high_suspicion_ips": high_suspicion,
                "total_updates": self.total_updates,
                "total_decays": self.total_decays,
                "active_agents": len(self.agent_local_suspicions)
            }

    def get_agent_suspicions(self, agent_id: str) -> Dict[str, float]:
        """
        Get all suspicions known to a specific agent

        Args:
            agent_id: Agent ID

        Returns:
            Dictionary of IP -> suspicion
        """
        with self.lock:
            return self.agent_local_suspicions.get(agent_id, {}).copy()

    def clear_suspicion(self, ip: str):
        """
        Clear suspicion for an IP address (e.g., false positive)

        Args:
            ip: IP address to clear
        """
        with self.lock:
            if ip in self.suspicion_table:
                del self.suspicion_table[ip]
                logger.info(f"Cleared suspicion for IP: {ip}")

    def reset(self):
        """Reset the entire suspicion system"""
        with self.lock:
            self.suspicion_table.clear()
            self.agent_neighbors.clear()
            self.agent_local_suspicions.clear()
            self.total_updates = 0
            self.total_decays = 0
            self.high_suspicion_count = 0
            logger.info("Swarm communication system reset")

    def export_suspicion_table(self) -> Dict[str, Dict[str, any]]:
        """
        Export suspicion table for analysis or persistence

        Returns:
            Dictionary with full suspicion data
        """
        with self.lock:
            return {
                ip: {
                    "value": entry.value,
                    "last_updated": entry.last_updated,
                    "update_count": entry.update_count,
                    "contributors": entry.contributors.copy()
                }
                for ip, entry in self.suspicion_table.items()
            }

    def import_suspicion_table(self, data: Dict[str, Dict[str, any]]):
        """
        Import suspicion table from exported data

        Args:
            data: Dictionary with suspicion data
        """
        with self.lock:
            current_time = time.time()

            for ip, entry_data in data.items():
                self.suspicion_table[ip] = SuspicionEntry(
                    value=entry_data.get("value", 0.0),
                    last_updated=entry_data.get("last_updated", current_time),
                    update_count=entry_data.get("update_count", 0),
                    contributors=entry_data.get("contributors", [])
                )

            logger.info(f"Imported {len(data)} suspicion entries")


# ============================================
# Helper Functions
# ============================================

def create_neighbor_topology(
    swarm: SwarmCommunication,
    agent_ids: List[str],
    topology: str = "ring"
):
    """
    Create neighbor topology for agents

    Args:
        swarm: SwarmCommunication instance
        agent_ids: List of agent IDs
        topology: Topology type ("ring", "mesh", "star", "random")
    """
    if topology == "ring":
        # Each agent connected to next and previous
        for i, agent_id in enumerate(agent_ids):
            prev_idx = (i - 1) % len(agent_ids)
            next_idx = (i + 1) % len(agent_ids)
            neighbors = [agent_ids[prev_idx], agent_ids[next_idx]]
            swarm.register_agent_neighbors(agent_id, neighbors)

    elif topology == "mesh":
        # Fully connected (all agents are neighbors)
        for agent_id in agent_ids:
            neighbors = [a for a in agent_ids if a != agent_id]
            swarm.register_agent_neighbors(agent_id, neighbors)

    elif topology == "star":
        # One central agent, others connect to it
        if agent_ids:
            central = agent_ids[0]
            others = agent_ids[1:]

            # Central agent knows all others
            swarm.register_agent_neighbors(central, others)

            # Others only know central
            for agent_id in others:
                swarm.register_agent_neighbors(agent_id, [central])

    elif topology == "random":
        # Random connections (each agent has 2-4 neighbors)
        import random
        for agent_id in agent_ids:
            num_neighbors = random.randint(2, min(4, len(agent_ids) - 1))
            neighbors = random.sample(
                [a for a in agent_ids if a != agent_id],
                num_neighbors
            )
            swarm.register_agent_neighbors(agent_id, neighbors)

    logger.info(f"Created {topology} topology for {len(agent_ids)} agents")


def calculate_consensus_suspicion(
    swarm: SwarmCommunication,
    ip: str,
    agent_ids: List[str]
) -> float:
    """
    Calculate consensus suspicion across multiple agents

    Args:
        swarm: SwarmCommunication instance
        ip: IP address
        agent_ids: List of agent IDs to poll

    Returns:
        Consensus suspicion value
    """
    suspicions = []

    for agent_id in agent_ids:
        suspicion = swarm.get_neighbor_influenced_suspicion(ip, agent_id)
        suspicions.append(suspicion)

    if not suspicions:
        return 0.0

    # Weighted average (more weight to higher suspicions)
    weighted_sum = sum(s * s for s in suspicions)  # Square for emphasis
    weight_total = sum(suspicions)

    if weight_total == 0:
        return 0.0

    consensus = weighted_sum / weight_total
    return min(1.0, consensus)

