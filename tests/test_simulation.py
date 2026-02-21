"""
Unit tests for simulation components
"""
import pytest
from simulation.engine import SimulationEngine
from simulation.network import NetworkSimulator
from simulation.traffic import TrafficGenerator
from simulation.attack import AttackSimulator


class TestSimulationEngine:
    """Test SimulationEngine class"""

    @pytest.fixture
    def engine(self):
        return SimulationEngine()

    def test_engine_initialization(self, engine):
        """Test engine initializes correctly"""
        assert engine is not None
        assert not engine.is_running()
        assert engine.simulation_id is None

    @pytest.mark.asyncio
    async def test_engine_start_stop(self, engine):
        """Test engine start and stop"""
        await engine.start({})
        assert engine.is_running()

        await engine.stop()
        assert not engine.is_running()


class TestNetworkSimulator:
    """Test NetworkSimulator class"""

    @pytest.fixture
    def network(self):
        return NetworkSimulator()

    @pytest.mark.asyncio
    async def test_network_initialization(self, network):
        """Test network initializes correctly"""
        await network.initialize({"num_nodes": 100})
        assert len(network.nodes) > 0
        assert len(network.connections) > 0


class TestTrafficGenerator:
    """Test TrafficGenerator class"""

    @pytest.fixture
    def generator(self):
        return TrafficGenerator()

    @pytest.mark.asyncio
    async def test_traffic_generation(self, generator):
        """Test traffic is generated"""
        traffic = await generator.generate()
        assert isinstance(traffic, list)
        assert len(traffic) > 0


class TestAttackSimulator:
    """Test AttackSimulator class"""

    @pytest.fixture
    def simulator(self):
        return AttackSimulator()

    @pytest.mark.asyncio
    async def test_attack_generation(self, simulator):
        """Test attacks are generated"""
        simulator.set_attack_probability(1.0)  # Always generate attack
        attacks = await simulator.generate_attacks()
        assert isinstance(attacks, list)

