"""
Traffic Generator
Generates normal and attack traffic patterns
"""
import random
from typing import List, Dict, Any

from utils.logger import setup_logger
from utils.config import get_settings

logger = setup_logger(__name__)
settings = get_settings()


class TrafficGenerator:
    """Generates network traffic for simulation"""

    def __init__(self):
        self.base_rate = settings.NORMAL_TRAFFIC_RATE
        self.packet_count = 0

    async def generate(self) -> List[Dict[str, Any]]:
        """Generate normal traffic"""
        # Generate random number of packets based on base rate
        num_packets = random.randint(
            int(self.base_rate * 0.8),
            int(self.base_rate * 1.2)
        )

        traffic = []
        for i in range(num_packets):
            packet = self._create_packet()
            traffic.append(packet)
            self.packet_count += 1

        return traffic

    def _create_packet(self) -> Dict[str, Any]:
        """Create a single traffic packet"""
        packet_types = ["HTTP", "HTTPS", "DNS", "TCP", "UDP"]

        return {
            "packet_id": self.packet_count,
            "type": random.choice(packet_types),
            "source": f"client_{random.randint(0, 999)}",
            "target": f"server_{random.randint(0, 9)}",
            "size": random.randint(64, 1500),  # bytes
            "is_malicious": False
        }

    def adjust_rate(self, multiplier: float):
        """Adjust traffic generation rate"""
        self.base_rate = int(self.base_rate * multiplier)
        logger.info(f"Traffic rate adjusted to {self.base_rate}")

