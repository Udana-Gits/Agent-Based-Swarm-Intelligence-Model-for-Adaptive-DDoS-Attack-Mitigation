"""Automated experiments for the DDoS simulator."""
import argparse
import json
import random
from dataclasses import dataclass, asdict
from statistics import mean
from typing import Dict, List


@dataclass
class RunResult:
    scenario: str
    run_index: int
    server_overload_time: int
    legit_success_rate: float
    false_positive_rate: float
    detection_time: int
    recovery_time: int


@dataclass
class ScenarioSummary:
    scenario: str
    runs: int
    avg_server_overload_time: float
    avg_legit_success_rate: float
    avg_false_positive_rate: float
    avg_detection_time: float
    avg_recovery_time: float


def simulate_run(scenario: str, steps: int, seed: int) -> RunResult:
    rng = random.Random(seed)

    capacity = 1000
    base_attackers = 10
    base_legit = 50

    max_start = max(1, steps - 2)
    start_low = min(50, max_start)
    start_high = min(100, max_start)
    if start_low > start_high:
        start_low = max(1, max_start // 2)
        start_high = max_start
    attack_start = rng.randint(start_low, start_high)

    max_duration = max(1, steps // 2)
    min_duration = min(200, max_duration)
    if min_duration > max_duration:
        min_duration = max_duration
    attack_duration = rng.randint(min_duration, max_duration)
    attack_end = min(steps - 1, attack_start + attack_duration)

    if scenario == "no_defense":
        effectiveness = 0.0
        fp_rate = 0.0
        detection_delay = None
    elif scenario == "normal_defense":
        effectiveness = 0.5
        fp_rate = 0.05
        detection_delay = rng.randint(10, 30)
    else:  # swarm_rl_defense
        effectiveness = 0.8
        fp_rate = 0.03
        detection_delay = rng.randint(3, 10)

    detection_step = attack_start + detection_delay if detection_delay is not None else None

    overload_steps = 0
    total_legit = 0
    served_legit = 0
    false_positive = 0

    overload_threshold = 0.9
    recovery_threshold = 0.7
    recovery_start = None
    recovery_time = None

    for step in range(steps):
        attack_multiplier = rng.randint(10, 20) if attack_start <= step <= attack_end else rng.randint(1, 3)
        attack_traffic = base_attackers * attack_multiplier
        legit_traffic = base_legit * rng.randint(1, 3)

        defense_active = detection_step is not None and step >= detection_step
        applied_effectiveness = effectiveness if defense_active else 0.0
        applied_fp_rate = fp_rate if defense_active else 0.0

        blocked_attack = int(attack_traffic * applied_effectiveness)
        blocked_legit = int(legit_traffic * applied_fp_rate)

        unblocked_attack = attack_traffic - blocked_attack
        served_legit_step = max(0, legit_traffic - blocked_legit)

        total_legit += legit_traffic
        served_legit += served_legit_step
        false_positive += blocked_legit

        server_load = (unblocked_attack + served_legit_step) / capacity

        if server_load >= overload_threshold:
            overload_steps += 1

        if step == attack_end:
            recovery_start = step

        if recovery_start is not None and recovery_time is None:
            if server_load < recovery_threshold:
                recovery_time = step - recovery_start

    if recovery_time is None:
        recovery_time = max(0, steps - 1 - (recovery_start or 0))

    if detection_step is None or detection_step > attack_end:
        detection_time = steps
    else:
        detection_time = detection_step - attack_start

    legit_success_rate = served_legit / total_legit if total_legit else 0.0
    false_positive_rate = false_positive / total_legit if total_legit else 0.0

    return RunResult(
        scenario=scenario,
        run_index=seed,
        server_overload_time=overload_steps,
        legit_success_rate=legit_success_rate,
        false_positive_rate=false_positive_rate,
        detection_time=detection_time,
        recovery_time=recovery_time,
    )


def run_experiments(steps: int, runs: int, seed: int) -> Dict[str, Dict[str, object]]:
    scenarios = ["no_defense", "normal_defense", "swarm_rl_defense"]
    results: Dict[str, Dict[str, object]] = {}

    for scenario in scenarios:
        run_results: List[RunResult] = []
        for i in range(runs):
            run_seed = seed + i + (scenarios.index(scenario) * 1000)
            run_results.append(simulate_run(scenario, steps, run_seed))

        summary = ScenarioSummary(
            scenario=scenario,
            runs=runs,
            avg_server_overload_time=mean(r.server_overload_time for r in run_results),
            avg_legit_success_rate=mean(r.legit_success_rate for r in run_results),
            avg_false_positive_rate=mean(r.false_positive_rate for r in run_results),
            avg_detection_time=mean(r.detection_time for r in run_results),
            avg_recovery_time=mean(r.recovery_time for r in run_results),
        )

        results[scenario] = {
            "summary": asdict(summary),
            "runs": [asdict(r) for r in run_results],
        }

    return results


def print_summary(results: Dict[str, Dict[str, object]]) -> None:
    print("\nDDoS Simulator Test Summary")
    print("=" * 32)

    for scenario, payload in results.items():
        summary = payload["summary"]
        print(f"\nScenario: {scenario}")
        print(f"  Runs: {summary['runs']}")
        print(f"  Avg Overload Time: {summary['avg_server_overload_time']:.2f} steps")
        print(f"  Avg Legit Success Rate: {summary['avg_legit_success_rate']:.4f}")
        print(f"  Avg False Positive Rate: {summary['avg_false_positive_rate']:.4f}")
        print(f"  Avg Detection Time: {summary['avg_detection_time']:.2f} steps")
        print(f"  Avg Recovery Time: {summary['avg_recovery_time']:.2f} steps")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run DDoS simulator experiments")
    parser.add_argument("--steps", type=int, default=1000, help="Steps per run")
    parser.add_argument("--runs", type=int, default=10, help="Runs per scenario")
    parser.add_argument("--seed", type=int, default=42, help="Base random seed")
    parser.add_argument("--output", type=str, default="test_results.json", help="JSON output file")

    args = parser.parse_args()

    results = run_experiments(args.steps, args.runs, args.seed)

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print_summary(results)
    print(f"\nJSON results written to: {args.output}")


if __name__ == "__main__":
    main()

