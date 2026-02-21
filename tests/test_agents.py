"""
Unit tests for agent components
"""
import pytest
from agents.base_agent import BaseAgent
from agents.defense_agent import DefenseAgent
from agents.monitor_agent import MonitorAgent


class TestDefenseAgent:
    """Test DefenseAgent class"""

    @pytest.fixture
    def agent(self):
        return DefenseAgent("test_defense_1")

    def test_agent_initialization(self, agent):
        """Test agent initializes correctly"""
        assert agent.agent_id == "test_defense_1"
        assert agent.is_active()

    @pytest.mark.asyncio
    async def test_agent_observation(self, agent):
        """Test agent can observe environment"""
        state = {"avg_load": 10.0, "overloaded_nodes": 5}
        await agent.observe(state)
        assert agent.state is not None

    @pytest.mark.asyncio
    async def test_agent_action(self, agent):
        """Test agent can decide action"""
        state = {"nodes": [{"node_id": "node_1", "load": 15}]}
        action = await agent.decide_action(state)
        assert isinstance(action, dict)
        assert "type" in action


class TestMonitorAgent:
    """Test MonitorAgent class"""

    @pytest.fixture
    def agent(self):
        return MonitorAgent("test_monitor_1")

    def test_agent_initialization(self, agent):
        """Test agent initializes correctly"""
        assert agent.agent_id == "test_monitor_1"
        assert agent.is_active()

    @pytest.mark.asyncio
    async def test_anomaly_detection(self, agent):
        """Test agent detects anomalies"""
        # Normal state
        normal_state = {"avg_load": 5.0, "overloaded_nodes": 0}
        await agent.observe(normal_state)

        # Anomalous state
        anomaly_state = {"avg_load": 50.0, "overloaded_nodes": 20}
        await agent.observe(anomaly_state)

        assert agent.anomalies_detected > 0

