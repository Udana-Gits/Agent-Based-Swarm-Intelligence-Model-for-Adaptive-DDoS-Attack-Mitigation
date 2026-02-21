"""
Network Topology Simulation
Simulates network nodes, connections, and traffic flow
"""
from typing import Dict, Any, List
import random

from utils.logger import setup_logger
from utils.config import get_settings

logger = setup_logger(__name__)
settings = get_settings()


class NetworkNode:
    """Represents a network node"""

    def __init__(self, node_id: str, node_type: str):
        self.node_id = node_id
        self.node_type = node_type  # 'server', 'router', 'client'
        self.load = 0.0
        self.is_protected = False
        self.defense_level = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "node_id": self.node_id,
            "node_type": self.node_type,
            "load": self.load,
            "is_protected": self.is_protected,
            "defense_level": self.defense_level
        }


class NetworkSimulator:
    """Simulates network topology and traffic flow"""

    def __init__(self):
        self.nodes: Dict[str, NetworkNode] = {}
        self.connections: List[tuple] = []
        self.total_traffic = 0
        self.blocked_traffic = 0

    async def initialize(self, config: Dict[str, Any]):
        """Initialize network topology"""
        num_nodes = config.get("num_nodes", settings.NETWORK_NODES)

        logger.info(f"Initializing network with {num_nodes} nodes")

        # Create server nodes
        num_servers = max(1, num_nodes // 100)
        for i in range(num_servers):
            node = NetworkNode(f"server_{i}", "server")
            self.nodes[node.node_id] = node

        # Create router nodes
        num_routers = max(1, num_nodes // 50)
        for i in range(num_routers):
            node = NetworkNode(f"router_{i}", "router")
            self.nodes[node.node_id] = node

        # Create client nodes
        num_clients = num_nodes - num_servers - num_routers
        for i in range(num_clients):
            node = NetworkNode(f"client_{i}", "client")
            self.nodes[node.node_id] = node

        # Create connections
        self._create_connections()

        logger.info(f"Network initialized: {len(self.nodes)} nodes, {len(self.connections)} connections")

    def _create_connections(self):
        """Create network connections between nodes"""
        servers = [n for n in self.nodes.values() if n.node_type == "server"]
        routers = [n for n in self.nodes.values() if n.node_type == "router"]
        clients = [n for n in self.nodes.values() if n.node_type == "client"]

        # Connect servers to routers
        for server in servers:
            for router in routers:
                self.connections.append((server.node_id, router.node_id))

        # Connect clients to routers
        for client in clients:
            router = random.choice(routers) if routers else None
            if router:
                self.connections.append((client.node_id, router.node_id))

    async def process_traffic(self, traffic: List[Dict], attacks: List[Dict]):
        """Process network traffic and attacks"""
        self.total_traffic += len(traffic)

        # Distribute load across nodes
        for packet in traffic:
            target_node = packet.get("target")
            if target_node in self.nodes:
                node = self.nodes[target_node]
                node.load += packet.get("size", 1)

        # Process attacks
        for attack in attacks:
            target_node = attack.get("target")
            if target_node in self.nodes:
                node = self.nodes[target_node]

                # Check if attack is blocked
                if node.is_protected and node.defense_level > attack.get("intensity", 0):
                    self.blocked_traffic += 1
                else:
                    node.load += attack.get("intensity", 10)

        # Decay load over time
        for node in self.nodes.values():
            node.load = max(0, node.load * 0.9)

    async def apply_defense_action(self, action: Dict[str, Any]):
        """Apply defense action to network"""
        node_id = action.get("node_id")
        action_type = action.get("type")

        if node_id not in self.nodes:
            return

        node = self.nodes[node_id]

        if action_type == "protect":
            node.is_protected = True
            node.defense_level = action.get("level", 1)
        elif action_type == "block":
            node.load = max(0, node.load * 0.5)

    async def apply_swarm_decision(self, decision: Dict[str, Any]):
        """Apply swarm-coordinated decision"""
        target_nodes = decision.get("target_nodes", [])
        action = decision.get("action", "protect")

        for node_id in target_nodes:
            if node_id in self.nodes:
                node = self.nodes[node_id]
                if action == "protect":
                    node.is_protected = True
                    node.defense_level += 1

    def get_state(self) -> Dict[str, Any]:
        """Get current network state"""
        nodes_state = [node.to_dict() for node in self.nodes.values()]

        avg_load = sum(n.load for n in self.nodes.values()) / len(self.nodes) if self.nodes else 0
        overloaded = sum(1 for n in self.nodes.values() if n.load > 10)
        protected = sum(1 for n in self.nodes.values() if n.is_protected)

        return {
            "nodes": nodes_state[:10],  # Sample for performance
            "total_nodes": len(self.nodes),
            "avg_load": avg_load,
            "overloaded_nodes": overloaded,
            "protected_nodes": protected,
            "total_traffic": self.total_traffic,
            "blocked_traffic": self.blocked_traffic
        }

    def get_status(self) -> Dict[str, Any]:
        """Get network status summary"""
        return {
            "total_nodes": len(self.nodes),
            "total_connections": len(self.connections),
            "total_traffic": self.total_traffic,
            "blocked_traffic": self.blocked_traffic
        }

    async def reset(self):
        """Reset network to initial state"""
        self.nodes.clear()
        self.connections.clear()
        self.total_traffic = 0
        self.blocked_traffic = 0

