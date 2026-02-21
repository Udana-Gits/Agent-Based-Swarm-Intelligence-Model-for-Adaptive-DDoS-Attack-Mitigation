"""
Attack Simulator
Generates various DDoS attack patterns
"""
import random
from typing import List, Dict, Any
from enum import Enum

from utils.logger import setup_logger

logger = setup_logger(__name__)


class AttackType(Enum):
    """Types of DDoS attacks"""
    SYN_FLOOD = "syn_flood"
    UDP_FLOOD = "udp_flood"
    HTTP_FLOOD = "http_flood"
    DNS_AMPLIFICATION = "dns_amplification"
    SLOWLORIS = "slowloris"


class AttackSimulator:
    """Simulates various DDoS attack patterns"""

    def __init__(self):
        self.active_attacks = []
        self.attack_probability = 0.1  # 10% chance of attack per step
        self.attack_count = 0

    async def generate_attacks(self) -> List[Dict[str, Any]]:
        """Generate attack traffic"""
        attacks = []

        # Decide if attack occurs
        if random.random() < self.attack_probability:
            attack = self._create_attack()
            attacks.append(attack)
            self.active_attacks.append(attack)
            self.attack_count += 1
            logger.warning(f"Attack generated: {attack['type']}")

        # Continue active attacks
        active = []
        for attack in self.active_attacks:
            attack["duration"] -= 1
            if attack["duration"] > 0:
                active.append(attack)
                attacks.append(attack)

        self.active_attacks = active

        return attacks

    def _create_attack(self) -> Dict[str, Any]:
        """Create a single attack instance"""
        attack_type = random.choice(list(AttackType))

        return {
            "attack_id": self.attack_count,
            "type": attack_type.value,
            "target": f"server_{random.randint(0, 9)}",
            "intensity": random.randint(50, 200),
            "duration": random.randint(5, 20),  # steps
            "source_ips": self._generate_bot_ips(random.randint(10, 100))
        }

    def _generate_bot_ips(self, count: int) -> List[str]:
        """Generate fake botnet IP addresses"""
        ips = []
        for _ in range(count):
            ip = f"{random.randint(1, 255)}.{random.randint(0, 255)}." \
                 f"{random.randint(0, 255)}.{random.randint(0, 255)}"
            ips.append(ip)
        return ips

    def set_attack_probability(self, probability: float):
        """Adjust attack occurrence probability"""
        self.attack_probability = max(0.0, min(1.0, probability))
        logger.info(f"Attack probability set to {self.attack_probability}")

    def clear_attacks(self):
        """Clear all active attacks"""
        self.active_attacks.clear()
        logger.info("All attacks cleared")

