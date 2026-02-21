"""
Example: Training Q-Learning Defender Agent
Demonstrates how to train the Q-learning agent with the simulation engine
"""
import sys
sys.path.append('.')

from rl.q_learning_defender import (
    QLearningDefenderAgent,
    State,
    DefenseAction,
    create_state_from_simulation
)
from utils.logger import setup_logger

logger = setup_logger(__name__)


def example_1_basic_usage():
    """Example 1: Basic usage of Q-learning agent"""
    print("\n" + "="*70)
    print("Example 1: Basic Usage")
    print("="*70)

    # Initialize agent
    agent = QLearningDefenderAgent(
        alpha=0.1,
        gamma=0.95,
        epsilon=0.1
    )

    # Create a state
    state = State(
        traffic_level=2,      # High traffic
        suspicion_level=2,    # High suspicion
        server_load_level=1   # Medium load
    )

    print(f"State: {state.to_tuple()}")

    # Choose action
    action = agent.choose_action(state)
    action_names = {0: "ALLOW", 1: "RATE_LIMIT", 2: "BLOCK"}
    print(f"Chosen action: {action} ({action_names[action]})")

    # Simulate taking action and getting reward
    next_state = State(
        traffic_level=1,      # Traffic reduced
        suspicion_level=1,    # Suspicion reduced
        server_load_level=1   # Load stable
    )
    reward = 10.0  # Positive reward for good action

    print(f"Next state: {next_state.to_tuple()}")
    print(f"Reward: {reward}")

    # Update Q-values
    agent.update_q(state, action, reward, next_state)

    # Check Q-values
    q_values = agent.get_q_values(state)
    print(f"\nQ-values after update:")
    for action_name, q_val in q_values.items():
        print(f"  {action_name}: {q_val:.4f}")


def example_2_training_loop():
    """Example 2: Simple training loop"""
    print("\n" + "="*70)
    print("Example 2: Training Loop")
    print("="*70)

    # Initialize agent
    agent = QLearningDefenderAgent(
        alpha=0.1,
        gamma=0.95,
        epsilon=0.3,
        epsilon_decay=0.99
    )

    # Simulate training episodes
    num_episodes = 100

    for episode in range(num_episodes):
        # Reset environment (simulated)
        state = State(
            traffic_level=2,
            suspicion_level=2,
            server_load_level=2
        )

        episode_reward = 0

        for step in range(10):
            # Choose action
            action = agent.choose_action(state)

            # Simulate environment response
            if action == DefenseAction.BLOCK:
                # Blocking reduces threat
                next_state = State(
                    traffic_level=max(0, state.traffic_level - 1),
                    suspicion_level=max(0, state.suspicion_level - 1),
                    server_load_level=max(0, state.server_load_level - 1)
                )
                reward = 5.0
            elif action == DefenseAction.RATE_LIMIT:
                # Rate limiting helps moderately
                next_state = State(
                    traffic_level=state.traffic_level,
                    suspicion_level=max(0, state.suspicion_level - 1),
                    server_load_level=state.server_load_level
                )
                reward = 3.0
            else:  # ALLOW
                # Allowing might increase threat
                next_state = State(
                    traffic_level=min(3, state.traffic_level + 1),
                    suspicion_level=state.suspicion_level,
                    server_load_level=min(3, state.server_load_level + 1)
                )
                reward = -2.0

            # Update Q-values
            done = (step == 9)
            agent.update_q(state, action, reward, next_state, done)

            episode_reward += reward
            state = next_state

        # Log progress
        if episode % 20 == 0:
            stats = agent.get_statistics()
            print(f"Episode {episode:3d}: "
                  f"Reward={episode_reward:6.2f}, "
                  f"ε={stats['epsilon']:.4f}, "
                  f"Q-table size={stats['q_table_size']}")

    # Final statistics
    print("\n" + "-"*70)
    stats = agent.get_statistics()
    print(f"Training complete!")
    print(f"  Total updates: {stats['total_updates']}")
    print(f"  Q-table size: {stats['q_table_size']}")
    print(f"  Final epsilon: {stats['epsilon']:.4f}")
    print(f"  Exploration rate: {stats['exploration_rate']:.2%}")


def example_3_policy_analysis():
    """Example 3: Analyze learned policy"""
    print("\n" + "="*70)
    print("Example 3: Policy Analysis")
    print("="*70)

    # Create and train agent
    agent = QLearningDefenderAgent(alpha=0.2, gamma=0.95, epsilon=0.2)

    # Quick training
    for _ in range(500):
        state = State(2, 2, 2)
        action = agent.choose_action(state)
        next_state = State(1, 1, 1)
        reward = 10.0 if action == DefenseAction.BLOCK else -5.0
        agent.update_q(state, action, reward, next_state)

    # Analyze policy for different states
    print("\nLearned Policy:")
    print("-"*70)

    test_states = [
        State(0, 0, 0),  # Low everything
        State(1, 1, 1),  # Medium everything
        State(2, 2, 2),  # High everything
        State(3, 3, 3),  # Critical everything
        State(0, 3, 0),  # Low traffic but high suspicion
        State(3, 0, 0),  # High traffic but low suspicion
    ]

    for state in test_states:
        policy = agent.get_policy(state)
        print(f"\nState {state.to_tuple()}:")
        print(f"  Best action: {policy['best_action']}")
        print(f"  Q-values:")
        for action_name, q_val in policy['q_values'].items():
            print(f"    {action_name:12s}: {q_val:8.4f}")


def example_4_save_load():
    """Example 4: Save and load Q-table"""
    print("\n" + "="*70)
    print("Example 4: Save and Load Q-table")
    print("="*70)

    # Train agent
    print("Training agent...")
    agent1 = QLearningDefenderAgent()

    for _ in range(200):
        state = State(2, 2, 1)
        action = agent1.choose_action(state)
        next_state = State(1, 1, 1)
        reward = 5.0
        agent1.update_q(state, action, reward, next_state)

    stats1 = agent1.get_statistics()
    print(f"Agent 1 Q-table size: {stats1['q_table_size']}")

    # Save Q-table
    filepath = 'models/example_qtable.pkl'
    agent1.save_q_table(filepath)
    print(f"Q-table saved to {filepath}")

    # Create new agent and load Q-table
    print("\nLoading into new agent...")
    agent2 = QLearningDefenderAgent()
    agent2.load_q_table(filepath)

    stats2 = agent2.get_statistics()
    print(f"Agent 2 Q-table size: {stats2['q_table_size']}")

    # Test that they produce same actions
    test_state = State(2, 2, 1)
    agent1.epsilon = 0.0  # No exploration
    agent2.epsilon = 0.0

    action1 = agent1.choose_action(test_state)
    action2 = agent2.choose_action(test_state)

    print(f"\nTest state: {test_state.to_tuple()}")
    print(f"Agent 1 action: {action1}")
    print(f"Agent 2 action: {action2}")
    print(f"Actions match: {action1 == action2}")


def example_5_state_discretization():
    """Example 5: State discretization from continuous values"""
    print("\n" + "="*70)
    print("Example 5: State Discretization")
    print("="*70)

    # Example continuous values from simulation
    scenarios = [
        {"traffic_rate": 30, "attacker_ratio": 0.05, "server_load": 0.2},
        {"traffic_rate": 120, "attacker_ratio": 0.25, "server_load": 0.55},
        {"traffic_rate": 250, "attacker_ratio": 0.45, "server_load": 0.75},
        {"traffic_rate": 400, "attacker_ratio": 0.65, "server_load": 0.95},
    ]

    print("Converting continuous metrics to discrete states:\n")

    for i, metrics in enumerate(scenarios, 1):
        state = create_state_from_simulation(
            traffic_rate=metrics["traffic_rate"],
            attacker_ratio=metrics["attacker_ratio"],
            server_load=metrics["server_load"],
            false_positive_rate=0.05
        )

        print(f"Scenario {i}:")
        print(f"  Traffic rate: {metrics['traffic_rate']} req/s "
              f"→ Level {state.traffic_level}")
        print(f"  Attacker ratio: {metrics['attacker_ratio']:.2%} "
              f"→ Level {state.suspicion_level}")
        print(f"  Server load: {metrics['server_load']:.2%} "
              f"→ Level {state.server_load_level}")
        print(f"  Discrete state: {state.to_tuple()}\n")


def example_6_complete_integration():
    """Example 6: Complete integration example (conceptual)"""
    print("\n" + "="*70)
    print("Example 6: Complete Integration (Conceptual)")
    print("="*70)

    print("""
This example shows how to integrate the Q-learning agent
with a simulation engine (requires simulation.engine module):

```python
from simulation.engine import SimulationEngine
from rl.q_learning_defender import QLearningDefenderAgent, create_state_from_simulation

# Initialize
engine = SimulationEngine(
    server_capacity=1000.0,
    initial_attackers=10,
    initial_legitimate=50,
    initial_defenders=5
)
agent = QLearningDefenderAgent(alpha=0.1, gamma=0.95, epsilon=0.1)

# Training loop
for episode in range(1000):
    # Reset environment
    engine.reset()
    engine.running = True
    episode_reward = 0
    
    for step in range(100):
        # Get current simulation state
        sim_state = engine.get_state()
        
        # Convert to RL state
        rl_state = create_state_from_simulation(
            traffic_rate=sim_state.total_requests,
            attacker_ratio=sim_state.active_attackers / 
                          (sim_state.active_attackers + sim_state.active_legitimate + 1),
            server_load=sim_state.server_load,
            false_positive_rate=sim_state.false_positive_rate
        )
        
        # Choose action
        action = agent.choose_action(rl_state)
        
        # Apply action in simulation
        if action == DefenseAction.BLOCK:
            # Implement blocking logic
            pass
        elif action == DefenseAction.RATE_LIMIT:
            # Implement rate limiting logic
            pass
        # else: ALLOW - do nothing
        
        # Step simulation
        prev_sim_state = sim_state
        next_sim_state = engine.step()
        
        # Calculate reward
        reward = engine.calculate_reward(prev_sim_state)
        episode_reward += reward
        
        # Get next RL state
        next_rl_state = create_state_from_simulation(
            traffic_rate=next_sim_state.total_requests,
            attacker_ratio=next_sim_state.active_attackers / 
                          (next_sim_state.active_attackers + next_sim_state.active_legitimate + 1),
            server_load=next_sim_state.server_load,
            false_positive_rate=next_sim_state.false_positive_rate
        )
        
        # Update Q-values
        done = (step == 99)
        agent.update_q(rl_state, action, reward, next_rl_state, done)
    
    # Episode complete
    agent.total_episodes += 1
    
    if episode % 100 == 0:
        stats = agent.get_statistics()
        print(f"Episode {episode}: Reward={episode_reward:.2f}, "
              f"Q-table={stats['q_table_size']}, ε={stats['epsilon']:.4f}")

# Save trained agent
agent.save_q_table('models/trained_defender.pkl')
```
    """)


def main():
    """Run all examples"""
    print("\n" + "="*70)
    print("Q-Learning Defender Agent - Examples")
    print("="*70)

    # Run examples
    example_1_basic_usage()
    example_2_training_loop()
    example_3_policy_analysis()
    example_4_save_load()
    example_5_state_discretization()
    example_6_complete_integration()

    print("\n" + "="*70)
    print("All examples complete!")
    print("="*70)


if __name__ == "__main__":
    main()

