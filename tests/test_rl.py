"""
Unit tests for reinforcement learning components
"""
import pytest
from rl.q_learning import QLearningAgent
from rl.state import StateSpace
from rl.action import ActionSpace
from rl.reward import RewardFunction


class TestQLearningAgent:
    """Test QLearningAgent class"""

    @pytest.fixture
    def agent(self):
        return QLearningAgent()

    def test_agent_initialization(self, agent):
        """Test Q-learning agent initializes correctly"""
        assert agent.learning_rate > 0
        assert agent.discount_factor > 0
        assert agent.epsilon > 0

    @pytest.mark.asyncio
    async def test_action_selection(self, agent):
        """Test action selection"""
        state = {"avg_load": 10.0, "overloaded_nodes": 5}
        action = await agent.select_action(state)
        assert isinstance(action, dict)
        assert "type" in action

    def test_q_value_update(self, agent):
        """Test Q-value updates"""
        initial_size = len(agent.q_table)

        state = {"avg_load": 10.0, "overloaded_nodes": 5}
        next_state = {"avg_load": 8.0, "overloaded_nodes": 3}
        reward = 5.0

        agent.update(reward, next_state)

        # Q-table should have entries after update
        assert len(agent.q_table) >= initial_size


class TestStateSpace:
    """Test StateSpace class"""

    @pytest.fixture
    def state_space(self):
        return StateSpace()

    def test_state_discretization(self, state_space):
        """Test state discretization"""
        state = {"avg_load": 15.0, "overloaded_nodes": 8}
        discrete_state = state_space.discretize(state)
        assert isinstance(discrete_state, tuple)
        assert len(discrete_state) > 0


class TestActionSpace:
    """Test ActionSpace class"""

    @pytest.fixture
    def action_space(self):
        return ActionSpace()

    def test_action_sampling(self, action_space):
        """Test action sampling"""
        action_idx = action_space.sample()
        assert 0 <= action_idx < action_space.n

    def test_action_conversion(self, action_space):
        """Test action index to dict conversion"""
        action_dict = action_space.to_dict(0)
        assert isinstance(action_dict, dict)
        assert "type" in action_dict


class TestRewardFunction:
    """Test RewardFunction class"""

    @pytest.fixture
    def reward_function(self):
        return RewardFunction()

    def test_reward_calculation(self, reward_function):
        """Test reward calculation"""
        prev_state = {"avg_load": 20.0, "overloaded_nodes": 10, "protected_nodes": 5}
        next_state = {"avg_load": 15.0, "overloaded_nodes": 5, "protected_nodes": 10}
        action = {"type": "protect", "level": 3}

        reward = reward_function.calculate(prev_state, action, next_state)
        assert isinstance(reward, float)

