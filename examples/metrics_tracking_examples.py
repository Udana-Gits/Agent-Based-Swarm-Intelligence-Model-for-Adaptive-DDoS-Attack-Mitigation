"""
Example usage of Metrics Tracking Module
Demonstrates comprehensive metrics tracking for DDoS defense simulation
"""
import sys
sys.path.append('.')

from metrics.tracker import MetricsTracker
from utils.logger import setup_logger

logger = setup_logger(__name__)


def example_1_basic_tracking():
    """Example 1: Basic metrics tracking"""
    print("\n" + "="*70)
    print("Example 1: Basic Metrics Tracking")
    print("="*70)

    tracker = MetricsTracker()

    # Simulate 10 steps
    for step in range(10):
        tracker.record_step(
            step=step,
            server_uptime=0.95 if step < 5 else 1.0,
            server_load=0.6,
            true_positives=10,
            false_positives=2,
            true_negatives=50,
            false_negatives=1,
            total_attacks=11,
            attacks_blocked=10,
            attacks_successful=1,
            total_legitimate=52,
            legitimate_blocked=2,
            total_requests=63,
            blocked_requests=12,
            served_requests=51
        )

    # Get summary
    summary = tracker.get_summary()
    print("\n--- Summary ---")
    print(f"Total steps: {summary['total_steps']}")
    print(f"Avg uptime: {summary['avg_uptime']:.2%}")
    print(f"Attack success rate: {summary['attack_success_rate']:.2f}%")
    print(f"False positive rate: {summary['false_positive_rate']:.2f}%")


def example_2_attack_detection():
    """Example 2: Attack detection tracking"""
    print("\n" + "="*70)
    print("Example 2: Attack Detection Tracking")
    print("="*70)

    tracker = MetricsTracker()

    # Attack starts at step 10
    tracker.record_attack_start("attack_001", step=10)
    print("Attack started at step 10")

    # Detected at step 13
    tracker.record_attack_detection("attack_001", step=13)
    print("Attack detected at step 13 (3 steps)")

    # Blocked at step 14
    tracker.record_attack_blocked("attack_001")
    print("Attack blocked at step 14")

    # Another attack
    tracker.record_attack_start("attack_002", step=20)
    tracker.record_attack_detection("attack_002", step=21)
    tracker.record_attack_blocked("attack_002")
    print("\nAnother attack: started at 20, detected at 21 (1 step)")

    # Export metrics
    metrics = tracker.export_metrics()
    detection_metrics = metrics['detection_metrics']

    print("\n--- Detection Metrics ---")
    print(f"Average detection time: {detection_metrics['average_detection_time']:.1f} steps")
    print(f"Min detection time: {detection_metrics['min_detection_time']} steps")
    print(f"Max detection time: {detection_metrics['max_detection_time']} steps")


def example_3_learning_curve():
    """Example 3: Learning curve tracking"""
    print("\n" + "="*70)
    print("Example 3: Learning Curve Tracking")
    print("="*70)

    tracker = MetricsTracker()

    # Simulate Q-learning progress over 20 steps
    for step in range(20):
        # Q-values improve over time
        avg_q_value = 0.1 + (step * 0.04)
        # Epsilon decays
        epsilon = max(0.01, 0.5 * (0.95 ** step))
        # Exploration rate decreases
        exploration_rate = epsilon

        tracker.record_step(
            step=step,
            server_uptime=1.0,
            server_load=0.5,
            true_positives=10 + step,
            false_positives=max(0, 10 - step // 2),
            true_negatives=50,
            false_negatives=max(0, 5 - step // 4),
            avg_q_value=avg_q_value,
            epsilon=epsilon,
            exploration_rate=exploration_rate,
            q_table_size=10 + step * 2
        )

    # Export and show learning curve
    metrics = tracker.export_metrics()
    learning_curve = metrics['learning_curve']

    print("\n--- Learning Progress ---")
    print(f"Initial Q-value: {learning_curve['avg_q_values'][0]:.3f}")
    print(f"Final Q-value: {learning_curve['final_q_value']:.3f}")
    print(f"Initial epsilon: {learning_curve['epsilon_values'][0]:.3f}")
    print(f"Final epsilon: {learning_curve['final_epsilon']:.3f}")
    print(f"Final accuracy: {learning_curve['final_accuracy']:.2%}")

    print("\n✓ Q-learning agent shows improvement over time")


def example_4_recovery_tracking():
    """Example 4: Recovery time tracking"""
    print("\n" + "="*70)
    print("Example 4: Recovery Time Tracking")
    print("="*70)

    tracker = MetricsTracker()

    # Simulate attacks with recovery
    print("Simulating attacks and recovery...")

    # Attack 1: 5 steps to recover
    tracker.record_recovery(
        step=15,
        recovery_time=5.0,
        details={'attack_id': 'attack_001', 'severity': 'medium'}
    )
    print("  Attack 1 recovered in 5 steps")

    # Attack 2: 3 steps to recover
    tracker.record_recovery(
        step=25,
        recovery_time=3.0,
        details={'attack_id': 'attack_002', 'severity': 'low'}
    )
    print("  Attack 2 recovered in 3 steps")

    # Attack 3: 8 steps to recover
    tracker.record_recovery(
        step=40,
        recovery_time=8.0,
        details={'attack_id': 'attack_003', 'severity': 'high'}
    )
    print("  Attack 3 recovered in 8 steps")

    metrics = tracker.export_metrics()
    recovery_metrics = metrics['recovery_metrics']

    print("\n--- Recovery Metrics ---")
    print(f"Average recovery time: {recovery_metrics['average_recovery_time']:.1f} steps")
    print(f"Min recovery time: {recovery_metrics['min_recovery_time']} steps")
    print(f"Max recovery time: {recovery_metrics['max_recovery_time']} steps")
    print(f"Total recoveries: {recovery_metrics['total_recoveries']}")


def example_5_false_positives():
    """Example 5: False positive tracking"""
    print("\n" + "="*70)
    print("Example 5: False Positive Tracking")
    print("="*70)

    tracker = MetricsTracker()

    # Record false positive events
    tracker.record_false_positive(
        step=10,
        details={'ip': '192.168.1.100', 'reason': 'burst_traffic', 'confidence': 0.7}
    )

    tracker.record_false_positive(
        step=15,
        details={'ip': '192.168.1.101', 'reason': 'unusual_pattern', 'confidence': 0.6}
    )

    tracker.record_false_positive(
        step=22,
        details={'ip': '192.168.1.102', 'reason': 'geo_location', 'confidence': 0.5}
    )

    print("Recorded 3 false positive events")

    # Also record in step metrics
    for step in range(30):
        fp_rate = max(0, 5 - step // 6)  # Decreasing false positives
        tracker.record_step(
            step=step,
            server_uptime=1.0,
            server_load=0.5,
            false_positives=fp_rate,
            total_legitimate=50
        )

    metrics = tracker.export_metrics()
    fp_metrics = metrics['false_positive_metrics']

    print("\n--- False Positive Metrics ---")
    print(f"Total false positives: {fp_metrics['total_false_positives']}")
    print(f"False positive rate: {fp_metrics['false_positive_rate']:.2f}%")
    print(f"False positive events: {fp_metrics['false_positive_events']}")


def example_6_export_metrics():
    """Example 6: Export metrics to file"""
    print("\n" + "="*70)
    print("Example 6: Export Metrics")
    print("="*70)

    tracker = MetricsTracker()

    # Simulate some activity
    for step in range(50):
        tracker.record_step(
            step=step,
            server_uptime=0.98,
            server_load=0.6 + (step % 10) * 0.03,
            true_positives=8 + step % 5,
            false_positives=2,
            true_negatives=40,
            false_negatives=1,
            total_attacks=10,
            attacks_blocked=9,
            attacks_successful=1,
            total_legitimate=42,
            legitimate_blocked=2,
            avg_q_value=0.5 + step * 0.01,
            epsilon=max(0.01, 0.5 * (0.98 ** step)),
            q_table_size=50 + step
        )

    # Export to JSON
    print("\nExporting to JSON...")
    json_data = tracker.export_metrics('metrics_output.json', format='json')
    print(f"✓ Exported to metrics_output.json")

    # Export to CSV
    print("\nExporting to CSV...")
    tracker.export_metrics('metrics_output.csv', format='csv')
    print(f"✓ Exported to metrics_output.csv")

    print("\n--- Export Summary ---")
    print(f"Total steps tracked: {json_data['simulation_info']['total_steps']}")
    print(f"Duration: {json_data['simulation_info']['duration_seconds']:.2f} seconds")


def example_7_performance_benchmarks():
    """Example 7: Performance benchmarks"""
    print("\n" + "="*70)
    print("Example 7: Performance Benchmarks")
    print("="*70)

    tracker = MetricsTracker()

    # Simulate varying performance
    for step in range(30):
        # Performance improves over time
        uptime = 0.8 + (step * 0.006)  # 80% -> 98%
        detection_time = max(1, 10 - step // 3)  # 10 -> 1 steps
        attack_success = max(0.01, 0.5 - step * 0.015)  # 50% -> 1%
        fp_rate = max(0.01, 0.2 - step * 0.006)  # 20% -> 1%

        tracker.record_step(
            step=step,
            server_uptime=uptime,
            server_load=0.6,
            detection_time=detection_time,
            total_attacks=10,
            attacks_successful=int(10 * attack_success),
            total_legitimate=50,
            legitimate_blocked=int(50 * fp_rate),
            recovery_time=max(1, 10 - step // 3)
        )

    metrics = tracker.export_metrics()
    benchmarks = metrics['performance_benchmarks']

    print("\n--- Performance Benchmarks ---")
    print(f"Highest uptime: {benchmarks['highest_uptime']:.2%}")
    print(f"Fastest detection: {benchmarks['fastest_detection']:.1f} steps")
    print(f"Lowest attack success: {benchmarks['lowest_attack_success']:.2%}")
    print(f"Lowest false positive: {benchmarks['lowest_false_positive']:.2%}")
    print(f"Fastest recovery: {benchmarks['fastest_recovery']:.1f} steps")

    print("\n✓ Performance improves significantly over time")


def example_8_complete_simulation():
    """Example 8: Complete simulation with all metrics"""
    print("\n" + "="*70)
    print("Example 8: Complete Simulation")
    print("="*70)

    tracker = MetricsTracker()

    print("Running complete simulation with all metrics...")

    # Simulate 100 steps with various events
    for step in range(100):
        # Server uptime varies
        uptime = 1.0 if step < 30 or step > 40 else 0.7

        # Learning improves
        avg_q = 0.1 + step * 0.008
        epsilon = max(0.01, 0.3 * (0.98 ** step))

        tracker.record_step(
            step=step,
            server_uptime=uptime,
            server_load=0.5 + (step % 20) * 0.02,
            detection_time=max(1, 8 - step // 12),
            true_positives=12 + step % 5,
            false_positives=max(0, 5 - step // 20),
            true_negatives=45 + step % 3,
            false_negatives=max(0, 3 - step // 30),
            total_attacks=15,
            attacks_blocked=13 + (step // 10),
            attacks_successful=max(0, 2 - step // 50),
            total_legitimate=50,
            legitimate_blocked=max(0, 5 - step // 20),
            recovery_time=max(1, 10 - step // 10) if step in [35, 45, 60] else None,
            total_requests=65,
            blocked_requests=15,
            served_requests=50,
            active_defenders=5,
            defense_actions_taken=10 + step % 5,
            avg_q_value=avg_q,
            epsilon=epsilon,
            exploration_rate=epsilon * 0.8,
            q_table_size=100 + step * 2
        )

        # Some attack events
        if step == 10:
            tracker.record_attack_start("attack_001", step)
        if step == 12:
            tracker.record_attack_detection("attack_001", step)
            tracker.record_attack_blocked("attack_001")

        if step == 30:
            tracker.record_attack_start("attack_002", step)
        if step == 31:
            tracker.record_attack_detection("attack_002", step)
            tracker.record_attack_success("attack_002")

        # Some false positive events
        if step in [20, 50, 80]:
            tracker.record_false_positive(
                step, {'ip': f'192.168.1.{100+step}', 'confidence': 0.6}
            )

    # Export comprehensive report
    summary = tracker.get_summary()

    print("\n--- Comprehensive Summary ---")
    print(f"Total steps: {summary['total_steps']}")
    print(f"Average uptime: {summary['avg_uptime']:.2%}")
    print(f"Average detection time: {summary['avg_detection_time']:.2f} steps")
    print(f"Attack success rate: {summary['attack_success_rate']:.2f}%")
    print(f"False positive rate: {summary['false_positive_rate']:.2f}%")
    print(f"Average recovery time: {summary['avg_recovery_time']:.2f} steps")
    print(f"Total attacks: {summary['total_attacks']}")
    print(f"Attacks blocked: {summary['attacks_blocked']}")
    print(f"Attacks successful: {summary['attacks_successful']}")

    print("\n✓ Complete simulation tracked successfully")


def example_9_integration():
    """Example 9: Integration with simulation engine"""
    print("\n" + "="*70)
    print("Example 9: Integration Example (Conceptual)")
    print("="*70)

    print("""
Integration with simulation engine:

```python
from metrics.tracker import MetricsTracker
from simulation.engine import SimulationEngine
from rl.q_learning_defender import QLearningDefenderAgent

# Initialize
tracker = MetricsTracker()
engine = SimulationEngine()
agent = QLearningDefenderAgent()

# Reset and start
engine.reset()
engine.running = True

# Simulation loop
for step in range(1000):
    # Get current state
    prev_state = engine.get_state()
    
    # Step simulation
    current_state = engine.step()
    
    # Calculate metrics
    detection_time = None
    if current_state.active_attackers < prev_state.active_attackers:
        detection_time = 1.0  # Detected in this step
    
    # Get agent stats
    agent_stats = agent.get_statistics()
    
    # Record metrics
    tracker.record_step(
        step=step,
        server_uptime=1.0 - current_state.server_load if current_state.server_load < 1.0 else 1.0,
        server_load=current_state.server_load,
        detection_time=detection_time,
        true_positives=engine.true_positives,
        false_positives=engine.false_positives,
        true_negatives=engine.true_negatives,
        false_negatives=engine.false_negatives,
        total_attacks=current_state.active_attackers,
        attacks_blocked=current_state.blocked_traffic,
        attacks_successful=engine.false_negatives,
        total_legitimate=current_state.active_legitimate,
        legitimate_blocked=engine.false_positives,
        total_requests=current_state.total_requests,
        blocked_requests=current_state.blocked_traffic,
        served_requests=current_state.legit_traffic_served,
        active_defenders=current_state.active_defenders,
        avg_q_value=sum(agent.get_q_values(state).values()) / 3,
        epsilon=agent.epsilon,
        exploration_rate=agent_stats['exploration_rate'],
        q_table_size=agent_stats['q_table_size']
    )
    
    # Record attack events
    if current_state.active_attackers > prev_state.active_attackers:
        tracker.record_attack_start(f"attack_{step}", step)

# Export comprehensive metrics
metrics = tracker.export_metrics('simulation_metrics.json')
print(f"Simulation complete! Metrics exported.")
```
    """)


def main():
    """Run all examples"""
    print("\n" + "="*70)
    print("Metrics Tracking Module - Examples")
    print("="*70)

    # Run examples
    example_1_basic_tracking()
    example_2_attack_detection()
    example_3_learning_curve()
    example_4_recovery_tracking()
    example_5_false_positives()
    example_6_export_metrics()
    example_7_performance_benchmarks()
    example_8_complete_simulation()
    example_9_integration()

    print("\n" + "="*70)
    print("All examples complete!")
    print("="*70)
    print("\nKey Features Demonstrated:")
    print("  ✓ Server uptime tracking")
    print("  ✓ Detection time measurement")
    print("  ✓ Attack success rate calculation")
    print("  ✓ False positive rate monitoring")
    print("  ✓ Recovery time tracking")
    print("  ✓ Learning curve data collection")
    print("  ✓ Metrics export (JSON & CSV)")
    print("  ✓ Performance benchmarking")
    print("  ✓ Comprehensive summaries")


if __name__ == "__main__":
    main()

