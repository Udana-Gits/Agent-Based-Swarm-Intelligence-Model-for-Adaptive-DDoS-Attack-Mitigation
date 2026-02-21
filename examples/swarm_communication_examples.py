"""
Example usage of Swarm Communication System
Demonstrates pheromone-like suspicion tracking for defender agents
"""
import time
import sys
sys.path.append('.')

from swarm.communication import (
    SwarmCommunication,
    create_neighbor_topology,
    calculate_consensus_suspicion
)
from utils.logger import setup_logger

logger = setup_logger(__name__)


def example_1_basic_usage():
    """Example 1: Basic suspicion tracking"""
    print("\n" + "="*70)
    print("Example 1: Basic Suspicion Tracking")
    print("="*70)

    # Initialize swarm communication
    swarm = SwarmCommunication(
        decay_rate=0.1,
        decay_interval=1.0
    )

    # Simulate agents detecting suspicious IPs
    print("\nAgent 1 detects suspicious activity from 192.168.1.100")
    suspicion = swarm.update_suspicion("192.168.1.100", 0.3, agent_id="agent_1")
    print(f"Global suspicion: {suspicion:.3f}")

    print("\nAgent 2 also detects suspicious activity from same IP")
    suspicion = swarm.update_suspicion("192.168.1.100", 0.4, agent_id="agent_2")
    print(f"Global suspicion: {suspicion:.3f}")

    print("\nAgent 3 detects different suspicious IP")
    suspicion = swarm.update_suspicion("192.168.1.101", 0.5, agent_id="agent_3")
    print(f"Global suspicion for 192.168.1.101: {suspicion:.3f}")

    # Query global suspicions
    print("\n--- Current Global Suspicions ---")
    for ip in ["192.168.1.100", "192.168.1.101"]:
        suspicion = swarm.get_global_suspicion(ip)
        print(f"{ip}: {suspicion:.3f}")

    # Get top suspicious IPs
    print("\n--- Top Suspicious IPs ---")
    top_ips = swarm.get_top_suspicious_ips(limit=5, threshold=0.3)
    for ip, suspicion in top_ips:
        print(f"{ip}: {suspicion:.3f}")


def example_2_decay():
    """Example 2: Pheromone-like decay"""
    print("\n" + "="*70)
    print("Example 2: Suspicion Decay (Pheromone Evaporation)")
    print("="*70)

    # Initialize with faster decay for demonstration
    swarm = SwarmCommunication(
        decay_rate=0.3,
        decay_interval=0.5
    )

    # Add suspicion
    ip = "10.0.0.50"
    swarm.update_suspicion(ip, 0.8, agent_id="agent_1")
    print(f"\nInitial suspicion for {ip}: {swarm.get_global_suspicion(ip):.3f}")

    # Observe decay over time
    print("\nDecay over time:")
    for i in range(5):
        time.sleep(0.6)  # Wait for decay interval
        swarm.decay()
        suspicion = swarm.get_global_suspicion(ip)
        print(f"  After {(i+1)*0.6:.1f}s: {suspicion:.3f}")

    print("\n✓ Suspicion decays over time like pheromone evaporation")


def example_3_neighbor_influence():
    """Example 3: Neighbor-influenced decision making"""
    print("\n" + "="*70)
    print("Example 3: Neighbor-Influenced Decisions")
    print("="*70)

    # Initialize swarm
    swarm = SwarmCommunication(neighbor_influence_weight=0.4)

    # Create agents
    agent_ids = ["agent_1", "agent_2", "agent_3", "agent_4"]

    # Set up ring topology (each agent has 2 neighbors)
    create_neighbor_topology(swarm, agent_ids, topology="ring")
    print(f"\nCreated ring topology with {len(agent_ids)} agents")

    # Simulate different agents having different local suspicions
    ip = "172.16.0.100"

    swarm.update_suspicion(ip, 0.8, agent_id="agent_1")  # High suspicion
    swarm.update_suspicion(ip, 0.2, agent_id="agent_2")  # Low suspicion
    swarm.update_suspicion(ip, 0.6, agent_id="agent_3")  # Medium suspicion
    swarm.update_suspicion(ip, 0.3, agent_id="agent_4")  # Low-medium suspicion

    # Check neighbor-influenced suspicions
    print(f"\n--- Suspicions for {ip} ---")
    print("Agent | Local | Neighbor-Influenced")
    print("-" * 45)

    for agent_id in agent_ids:
        local = swarm.get_agent_suspicions(agent_id).get(ip, 0.0)
        influenced = swarm.get_neighbor_influenced_suspicion(ip, agent_id)
        print(f"{agent_id:<8} | {local:.3f} | {influenced:.3f}")

    print("\n✓ Neighbors influence each other's suspicion assessments")


def example_4_suspicion_sharing():
    """Example 4: Suspicion sharing between agents"""
    print("\n" + "="*70)
    print("Example 4: Suspicion Sharing")
    print("="*70)

    swarm = SwarmCommunication()

    # Create mesh topology (all agents connected)
    agent_ids = ["agent_1", "agent_2", "agent_3"]
    create_neighbor_topology(swarm, agent_ids, topology="mesh")

    ip = "203.0.113.50"

    # Agent 1 detects high suspicion
    swarm.update_suspicion(ip, 0.9, agent_id="agent_1")
    print(f"\nAgent 1 detects high suspicion: {swarm.get_global_suspicion(ip):.3f}")

    # Agent 1 shares with neighbors
    swarm.share_suspicion_with_neighbors("agent_1", ip, 0.9)
    print("Agent 1 shares suspicion with neighbors")

    # Check what other agents now know
    print("\n--- Agent Knowledge After Sharing ---")
    for agent_id in agent_ids:
        suspicions = swarm.get_agent_suspicions(agent_id)
        agent_suspicion = suspicions.get(ip, 0.0)
        print(f"{agent_id}: {agent_suspicion:.3f}")

    print("\n✓ Information spreads through the swarm")


def example_5_consensus():
    """Example 5: Swarm consensus"""
    print("\n" + "="*70)
    print("Example 5: Swarm Consensus")
    print("="*70)

    swarm = SwarmCommunication()

    # Create agents with different observations
    agent_ids = [f"agent_{i}" for i in range(1, 6)]
    create_neighbor_topology(swarm, agent_ids, topology="mesh")

    ip = "198.51.100.75"

    # Agents have varying suspicions
    suspicions = [0.8, 0.7, 0.9, 0.6, 0.75]
    for agent_id, susp in zip(agent_ids, suspicions):
        swarm.update_suspicion(ip, susp, agent_id=agent_id)

    # Calculate consensus
    consensus = calculate_consensus_suspicion(swarm, ip, agent_ids)
    global_susp = swarm.get_global_suspicion(ip)

    print(f"\nIP: {ip}")
    print(f"Individual suspicions: {[f'{s:.2f}' for s in suspicions]}")
    print(f"Global suspicion: {global_susp:.3f}")
    print(f"Consensus suspicion: {consensus:.3f}")

    print("\n✓ Swarm reaches consensus through collective intelligence")


def example_6_statistics():
    """Example 6: Monitoring swarm statistics"""
    print("\n" + "="*70)
    print("Example 6: Swarm Statistics")
    print("="*70)

    swarm = SwarmCommunication()

    # Simulate activity
    agent_ids = ["agent_1", "agent_2", "agent_3"]

    # Multiple updates
    for i in range(10):
        ip = f"10.0.0.{100 + i}"
        agent = agent_ids[i % len(agent_ids)]
        suspicion = 0.3 + (i * 0.05)
        swarm.update_suspicion(ip, suspicion, agent_id=agent)

    # Get statistics
    stats = swarm.get_suspicion_stats()

    print("\n--- Swarm Statistics ---")
    print(f"Total IPs tracked: {stats['total_ips']}")
    print(f"Average suspicion: {stats['avg_suspicion']:.3f}")
    print(f"Max suspicion: {stats['max_suspicion']:.3f}")
    print(f"High suspicion IPs (≥0.7): {stats['high_suspicion_ips']}")
    print(f"Total updates: {stats['total_updates']}")
    print(f"Total decays: {stats['total_decays']}")
    print(f"Active agents: {stats['active_agents']}")

    # Get top suspicious
    print("\n--- Top Suspicious IPs ---")
    top_ips = swarm.get_top_suspicious_ips(limit=5)
    for ip, suspicion in top_ips:
        print(f"{ip}: {suspicion:.3f}")


def example_7_export_import():
    """Example 7: Export and import suspicion table"""
    print("\n" + "="*70)
    print("Example 7: Persistence (Export/Import)")
    print("="*70)

    # Create and populate swarm
    swarm1 = SwarmCommunication()

    ips = ["192.168.1.10", "192.168.1.20", "192.168.1.30"]
    for ip in ips:
        swarm1.update_suspicion(ip, 0.7, agent_id="agent_1")

    print(f"\nSwarm 1 has {len(ips)} suspicious IPs")

    # Export
    exported_data = swarm1.export_suspicion_table()
    print(f"Exported {len(exported_data)} entries")

    # Create new swarm and import
    swarm2 = SwarmCommunication()
    swarm2.import_suspicion_table(exported_data)

    print(f"\nSwarm 2 imported {len(exported_data)} entries")

    # Verify
    print("\n--- Verification ---")
    for ip in ips:
        susp1 = swarm1.get_global_suspicion(ip)
        susp2 = swarm2.get_global_suspicion(ip)
        match = "✓" if abs(susp1 - susp2) < 0.001 else "✗"
        print(f"{ip}: {susp1:.3f} → {susp2:.3f} {match}")

    print("\n✓ Suspicion table can be persisted and restored")


def example_8_topologies():
    """Example 8: Different neighbor topologies"""
    print("\n" + "="*70)
    print("Example 8: Network Topologies")
    print("="*70)

    agent_ids = [f"agent_{i}" for i in range(1, 6)]
    topologies = ["ring", "mesh", "star", "random"]

    for topology in topologies:
        swarm = SwarmCommunication()
        create_neighbor_topology(swarm, agent_ids, topology=topology)

        # Count neighbors per agent
        neighbor_counts = []
        for agent_id in agent_ids:
            neighbors = swarm.agent_neighbors.get(agent_id, [])
            neighbor_counts.append(len(neighbors))

        print(f"\n{topology.upper()} topology:")
        print(f"  Avg neighbors per agent: {sum(neighbor_counts)/len(neighbor_counts):.1f}")
        print(f"  Min/Max neighbors: {min(neighbor_counts)}/{max(neighbor_counts)}")


def example_9_integration():
    """Example 9: Integration with defender agents"""
    print("\n" + "="*70)
    print("Example 9: Integration Example (Conceptual)")
    print("="*70)

    print("""
Integration with Q-learning defender agents:

```python
# Initialize swarm communication
swarm = SwarmCommunication(
    decay_rate=0.1,
    decay_interval=5.0,
    neighbor_influence_weight=0.3
)

# Register agents
agent_ids = ['defender_1', 'defender_2', 'defender_3']
create_neighbor_topology(swarm, agent_ids, topology='mesh')

# In each agent's decision loop:
class DefenderAgent:
    def decide_action(self, ip: str):
        # Get neighbor-influenced suspicion
        suspicion = swarm.get_neighbor_influenced_suspicion(ip, self.agent_id)
        
        # Make decision based on suspicion
        if suspicion > 0.8:
            action = 'block'
        elif suspicion > 0.5:
            action = 'rate_limit'
        else:
            action = 'allow'
        
        return action
    
    def observe_attack(self, ip: str, confidence: float):
        # Update global suspicion
        swarm.update_suspicion(ip, confidence, agent_id=self.agent_id)
        
        # Share with neighbors
        swarm.share_suspicion_with_neighbors(self.agent_id, ip, confidence)

# Periodic decay (in background thread)
import threading
def decay_loop():
    while True:
        time.sleep(5)
        swarm.decay()

threading.Thread(target=decay_loop, daemon=True).start()
```
    """)


def main():
    """Run all examples"""
    print("\n" + "="*70)
    print("Swarm Communication System - Examples")
    print("="*70)

    # Run examples
    example_1_basic_usage()
    example_2_decay()
    example_3_neighbor_influence()
    example_4_suspicion_sharing()
    example_5_consensus()
    example_6_statistics()
    example_7_export_import()
    example_8_topologies()
    example_9_integration()

    print("\n" + "="*70)
    print("All examples complete!")
    print("="*70)
    print("\nKey Features Demonstrated:")
    print("  ✓ Suspicion tracking and sharing")
    print("  ✓ Pheromone-like decay")
    print("  ✓ Neighbor influence")
    print("  ✓ Consensus building")
    print("  ✓ Various topologies")
    print("  ✓ Statistics and monitoring")
    print("  ✓ Persistence")


if __name__ == "__main__":
    main()

