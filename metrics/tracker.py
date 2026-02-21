"""
Metrics Tracking Module
Comprehensive tracking for DDoS defense simulation metrics
"""
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field, asdict
from datetime import datetime
import json
import csv
from collections import defaultdict

from utils.logger import setup_logger

logger = setup_logger(__name__)


@dataclass
class StepMetrics:
    """Metrics for a single simulation step"""
    step: int
    timestamp: float

    # Server metrics
    server_uptime: float  # Percentage (0.0 - 1.0)
    server_load: float  # Load (0.0 - 1.0)

    # Detection metrics
    detection_time: float  # Time to detect attack in steps
    true_positives: int  # Correctly identified attacks
    false_positives: int  # Legitimate traffic blocked
    true_negatives: int  # Legitimate traffic allowed
    false_negatives: int  # Attacks missed

    # Attack metrics
    total_attacks: int
    attacks_blocked: int
    attacks_successful: int
    attack_success_rate: float  # Percentage

    # False positive metrics
    total_legitimate: int
    legitimate_blocked: int
    false_positive_rate: float  # Percentage

    # Recovery metrics
    recovery_time: Optional[float] = None  # Steps to recover from attack
    downtime_duration: float = 0.0  # Accumulated downtime

    # Traffic metrics
    total_requests: int = 0
    blocked_requests: int = 0
    served_requests: int = 0

    # Defense metrics
    active_defenders: int = 0
    defense_actions_taken: int = 0

    # Learning metrics (Q-learning)
    avg_q_value: float = 0.0
    epsilon: float = 0.0
    exploration_rate: float = 0.0
    q_table_size: int = 0


class MetricsTracker:
    """
    Comprehensive metrics tracking system for DDoS defense simulation

    Tracks server uptime, detection time, attack success rate,
    false positive rate, recovery time, and learning curve data
    """

    def __init__(self):
        """Initialize metrics tracker"""
        # Step-by-step metrics
        self.step_metrics: List[StepMetrics] = []

        # Aggregate metrics
        self.total_steps: int = 0
        self.simulation_start_time: Optional[float] = None
        self.simulation_end_time: Optional[float] = None

        # Server uptime tracking
        self.total_uptime: float = 0.0
        self.total_downtime: float = 0.0
        self.downtime_events: List[Dict[str, Any]] = []
        self.current_downtime_start: Optional[int] = None

        # Detection tracking
        self.detection_times: List[float] = []
        self.attack_start_steps: Dict[str, int] = {}  # attack_id -> step
        self.attack_detection_steps: Dict[str, int] = {}  # attack_id -> step

        # Attack tracking
        self.total_attacks_launched: int = 0
        self.total_attacks_blocked: int = 0
        self.total_attacks_successful: int = 0

        # False positive tracking
        self.total_fp_count: int = 0
        self.false_positive_events: List[Dict[str, Any]] = []

        # Recovery tracking
        self.recovery_times: List[float] = []
        self.recovery_events: List[Dict[str, Any]] = []

        # Learning curve data
        self.learning_data: Dict[str, List[float]] = {
            'avg_q_value': [],
            'epsilon': [],
            'reward': [],
            'accuracy': [],
            'loss': []
        }

        # Performance benchmarks
        self.best_performance: Dict[str, float] = {
            'highest_uptime': 0.0,
            'fastest_detection': float('inf'),
            'lowest_attack_success': 1.0,
            'lowest_false_positive': 1.0,
            'fastest_recovery': float('inf')
        }

        logger.info("Metrics tracker initialized")

    def record_step(
        self,
        step: int,
        server_uptime: float,
        server_load: float,
        detection_time: Optional[float] = None,
        true_positives: int = 0,
        false_positives: int = 0,
        true_negatives: int = 0,
        false_negatives: int = 0,
        total_attacks: int = 0,
        attacks_blocked: int = 0,
        attacks_successful: int = 0,
        total_legitimate: int = 0,
        legitimate_blocked: int = 0,
        recovery_time: Optional[float] = None,
        total_requests: int = 0,
        blocked_requests: int = 0,
        served_requests: int = 0,
        active_defenders: int = 0,
        defense_actions_taken: int = 0,
        avg_q_value: float = 0.0,
        epsilon: float = 0.0,
        exploration_rate: float = 0.0,
        q_table_size: int = 0
    ):
        """
        Record metrics for a simulation step

        Args:
            step: Current simulation step
            server_uptime: Server uptime percentage (0.0-1.0)
            server_load: Current server load (0.0-1.0)
            detection_time: Time to detect attack (in steps)
            true_positives: Attacks correctly blocked
            false_positives: Legitimate traffic incorrectly blocked
            true_negatives: Legitimate traffic correctly allowed
            false_negatives: Attacks that got through
            total_attacks: Total attacks in this step
            attacks_blocked: Attacks blocked in this step
            attacks_successful: Successful attacks in this step
            total_legitimate: Total legitimate requests
            legitimate_blocked: Legitimate requests blocked
            recovery_time: Time to recover from attack (in steps)
            total_requests: Total requests processed
            blocked_requests: Total blocked requests
            served_requests: Total served requests
            active_defenders: Number of active defender agents
            defense_actions_taken: Number of defense actions
            avg_q_value: Average Q-value (Q-learning)
            epsilon: Current epsilon value
            exploration_rate: Current exploration rate
            q_table_size: Size of Q-table
        """
        current_time = time.time()

        if self.simulation_start_time is None:
            self.simulation_start_time = current_time

        # Calculate rates
        attack_success_rate = (
            attacks_successful / total_attacks if total_attacks > 0 else 0.0
        )

        false_positive_rate = (
            legitimate_blocked / total_legitimate if total_legitimate > 0 else 0.0
        )

        # Calculate downtime duration
        downtime_duration = 0.0
        if server_uptime < 1.0:
            downtime_duration = 1.0 - server_uptime
            if self.current_downtime_start is None:
                self.current_downtime_start = step
        elif self.current_downtime_start is not None:
            # Server recovered
            downtime_event = {
                'start_step': self.current_downtime_start,
                'end_step': step,
                'duration': step - self.current_downtime_start
            }
            self.downtime_events.append(downtime_event)
            self.current_downtime_start = None

        # Create step metrics
        metrics = StepMetrics(
            step=step,
            timestamp=current_time,
            server_uptime=server_uptime,
            server_load=server_load,
            detection_time=detection_time or 0.0,
            true_positives=true_positives,
            false_positives=false_positives,
            true_negatives=true_negatives,
            false_negatives=false_negatives,
            total_attacks=total_attacks,
            attacks_blocked=attacks_blocked,
            attacks_successful=attacks_successful,
            attack_success_rate=attack_success_rate,
            total_legitimate=total_legitimate,
            legitimate_blocked=legitimate_blocked,
            false_positive_rate=false_positive_rate,
            recovery_time=recovery_time,
            downtime_duration=downtime_duration,
            total_requests=total_requests,
            blocked_requests=blocked_requests,
            served_requests=served_requests,
            active_defenders=active_defenders,
            defense_actions_taken=defense_actions_taken,
            avg_q_value=avg_q_value,
            epsilon=epsilon,
            exploration_rate=exploration_rate,
            q_table_size=q_table_size
        )

        self.step_metrics.append(metrics)
        self.total_steps += 1

        # Update aggregates
        self._update_aggregates(metrics)

        # Update learning curve data
        self._update_learning_data(metrics)

        # Update performance benchmarks
        self._update_benchmarks(metrics)

        logger.debug(f"Recorded metrics for step {step}")

    def record_attack_start(self, attack_id: str, step: int):
        """Record when an attack starts"""
        self.attack_start_steps[attack_id] = step
        self.total_attacks_launched += 1
        logger.debug(f"Attack {attack_id} started at step {step}")

    def record_attack_detection(self, attack_id: str, step: int):
        """Record when an attack is detected"""
        if attack_id in self.attack_start_steps:
            start_step = self.attack_start_steps[attack_id]
            detection_time = step - start_step
            self.detection_times.append(detection_time)
            self.attack_detection_steps[attack_id] = step
            logger.debug(f"Attack {attack_id} detected after {detection_time} steps")

    def record_attack_blocked(self, attack_id: str):
        """Record when an attack is successfully blocked"""
        self.total_attacks_blocked += 1
        logger.debug(f"Attack {attack_id} blocked")

    def record_attack_success(self, attack_id: str):
        """Record when an attack succeeds"""
        self.total_attacks_successful += 1
        logger.debug(f"Attack {attack_id} succeeded")

    def record_false_positive(self, step: int, details: Dict[str, Any]):
        """Record a false positive event"""
        self.total_fp_count += 1
        event = {
            'step': step,
            'timestamp': time.time(),
            **details
        }
        self.false_positive_events.append(event)
        logger.debug(f"False positive recorded at step {step}")

    def record_recovery(self, step: int, recovery_time: float, details: Dict[str, Any]):
        """Record a recovery event"""
        self.recovery_times.append(recovery_time)
        event = {
            'step': step,
            'recovery_time': recovery_time,
            'timestamp': time.time(),
            **details
        }
        self.recovery_events.append(event)
        logger.debug(f"Recovery recorded: {recovery_time} steps at step {step}")

    def export_metrics(
        self,
        filepath: Optional[str] = None,
        format: str = 'json'
    ) -> Dict[str, Any]:
        """
        Export all tracked metrics

        Args:
            filepath: Optional file path to save metrics
            format: Export format ('json' or 'csv')

        Returns:
            Dictionary with all metrics
        """
        self.simulation_end_time = time.time()

        # Compile comprehensive metrics
        metrics_data = {
            'simulation_info': self._get_simulation_info(),
            'server_uptime': self._get_uptime_metrics(),
            'detection_metrics': self._get_detection_metrics(),
            'attack_metrics': self._get_attack_metrics(),
            'false_positive_metrics': self._get_false_positive_metrics(),
            'recovery_metrics': self._get_recovery_metrics(),
            'learning_curve': self._get_learning_curve_data(),
            'performance_benchmarks': self.best_performance,
            'step_by_step': [asdict(m) for m in self.step_metrics]
        }

        # Save to file if specified
        if filepath:
            if format == 'json':
                self._export_json(metrics_data, filepath)
            elif format == 'csv':
                self._export_csv(metrics_data, filepath)
            else:
                logger.warning(f"Unknown format: {format}, using JSON")
                self._export_json(metrics_data, filepath)

        logger.info(f"Metrics exported: {self.total_steps} steps tracked")

        return metrics_data

    def get_summary(self) -> Dict[str, Any]:
        """Get summary of key metrics"""
        return {
            'total_steps': self.total_steps,
            'avg_uptime': self._calculate_avg_uptime(),
            'avg_detection_time': self._calculate_avg_detection_time(),
            'attack_success_rate': self._calculate_attack_success_rate(),
            'false_positive_rate': self._calculate_false_positive_rate(),
            'avg_recovery_time': self._calculate_avg_recovery_time(),
            'total_attacks': self.total_attacks_launched,
            'attacks_blocked': self.total_attacks_blocked,
            'attacks_successful': self.total_attacks_successful,
            'false_positives': self.total_fp_count
        }

    def reset(self):
        """Reset all metrics"""
        self.step_metrics.clear()
        self.total_steps = 0
        self.simulation_start_time = None
        self.simulation_end_time = None
        self.total_uptime = 0.0
        self.total_downtime = 0.0
        self.downtime_events.clear()
        self.current_downtime_start = None
        self.detection_times.clear()
        self.attack_start_steps.clear()
        self.attack_detection_steps.clear()
        self.total_attacks_launched = 0
        self.total_attacks_blocked = 0
        self.total_attacks_successful = 0
        self.total_fp_count = 0
        self.false_positive_events.clear()
        self.recovery_times.clear()
        self.recovery_events.clear()

        for key in self.learning_data:
            self.learning_data[key].clear()

        logger.info("Metrics tracker reset")

    # ============================================
    # Private Helper Methods
    # ============================================

    def _update_aggregates(self, metrics: StepMetrics):
        """Update aggregate metrics"""
        self.total_uptime += metrics.server_uptime
        self.total_downtime += metrics.downtime_duration

    def _update_learning_data(self, metrics: StepMetrics):
        """Update learning curve data"""
        self.learning_data['avg_q_value'].append(metrics.avg_q_value)
        self.learning_data['epsilon'].append(metrics.epsilon)
        self.learning_data['exploration_rate'].append(metrics.exploration_rate)

        # Calculate accuracy
        total = (metrics.true_positives + metrics.false_positives +
                metrics.true_negatives + metrics.false_negatives)
        accuracy = (
            (metrics.true_positives + metrics.true_negatives) / total
            if total > 0 else 0.0
        )
        self.learning_data['accuracy'].append(accuracy)

    def _update_benchmarks(self, metrics: StepMetrics):
        """Update performance benchmarks"""
        if metrics.server_uptime > self.best_performance['highest_uptime']:
            self.best_performance['highest_uptime'] = metrics.server_uptime

        if metrics.detection_time > 0:
            if metrics.detection_time < self.best_performance['fastest_detection']:
                self.best_performance['fastest_detection'] = metrics.detection_time

        if metrics.attack_success_rate < self.best_performance['lowest_attack_success']:
            self.best_performance['lowest_attack_success'] = metrics.attack_success_rate

        if metrics.false_positive_rate < self.best_performance['lowest_false_positive']:
            self.best_performance['lowest_false_positive'] = metrics.false_positive_rate

        if metrics.recovery_time and metrics.recovery_time > 0:
            if metrics.recovery_time < self.best_performance['fastest_recovery']:
                self.best_performance['fastest_recovery'] = metrics.recovery_time

    def _get_simulation_info(self) -> Dict[str, Any]:
        """Get simulation information"""
        duration = 0.0
        if self.simulation_start_time and self.simulation_end_time:
            duration = self.simulation_end_time - self.simulation_start_time

        return {
            'total_steps': self.total_steps,
            'start_time': datetime.fromtimestamp(self.simulation_start_time).isoformat() if self.simulation_start_time else None,
            'end_time': datetime.fromtimestamp(self.simulation_end_time).isoformat() if self.simulation_end_time else None,
            'duration_seconds': duration,
            'steps_per_second': self.total_steps / duration if duration > 0 else 0
        }

    def _get_uptime_metrics(self) -> Dict[str, Any]:
        """Get server uptime metrics"""
        return {
            'average_uptime': self._calculate_avg_uptime(),
            'total_uptime': self.total_uptime,
            'total_downtime': self.total_downtime,
            'uptime_percentage': (
                self.total_uptime / self.total_steps * 100
                if self.total_steps > 0 else 0
            ),
            'downtime_events': len(self.downtime_events),
            'downtime_event_details': self.downtime_events
        }

    def _get_detection_metrics(self) -> Dict[str, Any]:
        """Get detection metrics"""
        return {
            'average_detection_time': self._calculate_avg_detection_time(),
            'min_detection_time': min(self.detection_times) if self.detection_times else 0,
            'max_detection_time': max(self.detection_times) if self.detection_times else 0,
            'total_detections': len(self.detection_times),
            'detection_times': self.detection_times
        }

    def _get_attack_metrics(self) -> Dict[str, Any]:
        """Get attack metrics"""
        return {
            'total_attacks_launched': self.total_attacks_launched,
            'total_attacks_blocked': self.total_attacks_blocked,
            'total_attacks_successful': self.total_attacks_successful,
            'attack_success_rate': self._calculate_attack_success_rate(),
            'attack_block_rate': (
                self.total_attacks_blocked / self.total_attacks_launched * 100
                if self.total_attacks_launched > 0 else 0
            )
        }

    def _get_false_positive_metrics(self) -> Dict[str, Any]:
        """Get false positive metrics"""
        return {
            'total_false_positives': self.total_fp_count,
            'false_positive_rate': self._calculate_false_positive_rate(),
            'false_positive_events': len(self.false_positive_events),
            'false_positive_event_details': self.false_positive_events
        }

    def _get_recovery_metrics(self) -> Dict[str, Any]:
        """Get recovery metrics"""
        return {
            'average_recovery_time': self._calculate_avg_recovery_time(),
            'min_recovery_time': min(self.recovery_times) if self.recovery_times else 0,
            'max_recovery_time': max(self.recovery_times) if self.recovery_times else 0,
            'total_recoveries': len(self.recovery_times),
            'recovery_times': self.recovery_times,
            'recovery_event_details': self.recovery_events
        }

    def _get_learning_curve_data(self) -> Dict[str, Any]:
        """Get learning curve data"""
        return {
            'avg_q_values': self.learning_data['avg_q_value'],
            'epsilon_values': self.learning_data['epsilon'],
            'exploration_rates': self.learning_data['exploration_rate'],
            'accuracy_values': self.learning_data['accuracy'],
            'final_q_value': self.learning_data['avg_q_value'][-1] if self.learning_data['avg_q_value'] else 0,
            'final_epsilon': self.learning_data['epsilon'][-1] if self.learning_data['epsilon'] else 0,
            'final_accuracy': self.learning_data['accuracy'][-1] if self.learning_data['accuracy'] else 0
        }

    def _calculate_avg_uptime(self) -> float:
        """Calculate average uptime"""
        return self.total_uptime / self.total_steps if self.total_steps > 0 else 0.0

    def _calculate_avg_detection_time(self) -> float:
        """Calculate average detection time"""
        return (
            sum(self.detection_times) / len(self.detection_times)
            if self.detection_times else 0.0
        )

    def _calculate_attack_success_rate(self) -> float:
        """Calculate attack success rate"""
        return (
            self.total_attacks_successful / self.total_attacks_launched * 100
            if self.total_attacks_launched > 0 else 0.0
        )

    def _calculate_false_positive_rate(self) -> float:
        """Calculate false positive rate"""
        if not self.step_metrics:
            return 0.0

        total_legit = sum(m.total_legitimate for m in self.step_metrics)
        total_fp = sum(m.false_positives for m in self.step_metrics)

        return total_fp / total_legit * 100 if total_legit > 0 else 0.0

    def _calculate_avg_recovery_time(self) -> float:
        """Calculate average recovery time"""
        return (
            sum(self.recovery_times) / len(self.recovery_times)
            if self.recovery_times else 0.0
        )

    def _export_json(self, data: Dict[str, Any], filepath: str):
        """Export metrics to JSON file"""
        try:
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2)
            logger.info(f"Metrics exported to JSON: {filepath}")
        except Exception as e:
            logger.error(f"Failed to export JSON: {e}")

    def _export_csv(self, data: Dict[str, Any], filepath: str):
        """Export step-by-step metrics to CSV file"""
        try:
            if not data.get('step_by_step'):
                logger.warning("No step data to export to CSV")
                return

            step_data = data['step_by_step']

            with open(filepath, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=step_data[0].keys())
                writer.writeheader()
                writer.writerows(step_data)

            logger.info(f"Metrics exported to CSV: {filepath}")
        except Exception as e:
            logger.error(f"Failed to export CSV: {e}")

