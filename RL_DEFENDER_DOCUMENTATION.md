# ✅ Q-Learning Defender Agent - Complete Documentation

## 🎯 Overview

A comprehensive **Q-learning based defender agent** for adaptive DDoS defense with discrete state representation and epsilon-greedy exploration.

---

## ✅ **All Requirements Implemented**

### 1. **✓ Q-table using Dictionary**
```python
self.q_table: Dict[Tuple[Tuple[int, int, int], int], float] = {}
```
- Maps (state, action) tuples to Q-values
- Efficient lookup and updates
- Automatically handles new states

### 2. **✓ Required Methods**

#### **choose_action(state)**
```python
def choose_action(self, state: State) -> int:
    """Choose action using epsilon-greedy policy"""
```
- Epsilon-greedy exploration/exploitation
- Returns action index (0, 1, or 2)
- Tracks exploration vs exploitation stats

#### **update_q(state, action, reward, next_state)**
```python
def update_q(self, state, action, reward, next_state, done=False):
    """Update Q-value using Q-learning rule"""
```
- Standard Q-learning update: `Q(s,a) = Q(s,a) + α[r + γ·max(Q(s',a')) - Q(s,a)]`
- Handles terminal states
- Epsilon decay
- Detailed logging

### 3. **✓ Action Space**
```python
class DefenseAction(IntEnum):
    ALLOW = 0        # Let traffic through
    RATE_LIMIT = 1   # Throttle traffic
    BLOCK = 2        # Block traffic
```

### 4. **✓ Hyperparameters**
```python
alpha: float = 0.1      # Learning rate
gamma: float = 0.95     # Discount factor
epsilon: float = 0.1    # Exploration rate
```
- Configurable on initialization
- Epsilon decay with min threshold
- Saved/loaded with Q-table

### 5. **✓ Discrete State Representation**
```python
@dataclass
class State:
    traffic_level: int      # 0=low, 1=medium, 2=high, 3=critical
    suspicion_level: int    # 0=low, 1=medium, 2=high, 3=critical
    server_load_level: int  # 0=low, 1=medium, 2=high, 3=critical
```

---

## 📋 **Class Structure**

### **Main Class: QLearningDefenderAgent**

```python
agent = QLearningDefenderAgent(
    alpha=0.1,          # Learning rate
    gamma=0.95,         # Discount factor
    epsilon=0.1,        # Initial exploration rate
    epsilon_min=0.01,   # Minimum epsilon
    epsilon_decay=0.995 # Decay rate per update
)
```

### **State Class**

```python
state = State(
    traffic_level=2,    # 0-3
    suspicion_level=2,  # 0-3
    server_load_level=1 # 0-3
)
```

---

## 🚀 **Usage Examples**

### **1. Basic Usage**

```python
from rl.q_learning_defender import QLearningDefenderAgent, State

# Initialize agent
agent = QLearningDefenderAgent(
    alpha=0.1,
    gamma=0.95,
    epsilon=0.1
)

# Create state
state = State(
    traffic_level=2,      # High traffic
    suspicion_level=2,    # High suspicion
    server_load_level=1   # Medium load
)

# Choose action
action = agent.choose_action(state)
print(f"Action: {action}")  # 0=allow, 1=rate_limit, 2=block

# After taking action and observing reward
next_state = State(
    traffic_level=1,      # Traffic reduced
    suspicion_level=1,    # Suspicion reduced
    server_load_level=1   # Load stable
)

reward = 5.0  # Positive reward for good action

# Update Q-values
agent.update_q(state, action, reward, next_state)
```

### **2. Training Loop**

```python
from simulation.engine import SimulationEngine
from rl.q_learning_defender import (
    QLearningDefenderAgent,
    create_state_from_simulation
)

# Initialize
engine = SimulationEngine()
agent = QLearningDefenderAgent()

# Training
for episode in range(1000):
    # Reset environment
    engine.reset()
    engine.running = True
    
    for step in range(100):
        # Get current state from simulation
        sim_state = engine.get_state()
        rl_state = create_state_from_simulation(
            traffic_rate=sim_state.total_requests,
            attacker_ratio=sim_state.active_attackers / (sim_state.active_attackers + sim_state.active_legitimate + 1),
            server_load=sim_state.server_load,
            false_positive_rate=sim_state.false_positive_rate
        )
        
        # Choose action
        action = agent.choose_action(rl_state)
        
        # Apply action in simulation (implement this)
        # ...
        
        # Step simulation
        prev_sim_state = sim_state
        next_sim_state = engine.step()
        
        # Calculate reward
        reward = engine.calculate_reward(prev_sim_state)
        
        # Get next state
        next_rl_state = create_state_from_simulation(
            traffic_rate=next_sim_state.total_requests,
            attacker_ratio=next_sim_state.active_attackers / (next_sim_state.active_attackers + next_sim_state.active_legitimate + 1),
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
        print(f"Episode {episode}: Q-table size={stats['q_table_size']}, ε={stats['epsilon']:.4f}")
```

### **3. Using Helper Functions**

```python
from rl.q_learning_defender import (
    create_state_from_simulation,
    discretize_traffic_level,
    discretize_suspicion_level,
    discretize_server_load_level
)

# Discretize individual metrics
traffic_level = discretize_traffic_level(traffic_rate=200)  # -> 2 (high)
suspicion_level = discretize_suspicion_level(
    attacker_ratio=0.4,
    false_positive_rate=0.05
)  # -> 2 (high)
server_load_level = discretize_server_load_level(server_load=0.7)  # -> 2 (high)

# Or create state directly from simulation metrics
state = create_state_from_simulation(
    traffic_rate=200,
    attacker_ratio=0.4,
    server_load=0.7,
    false_positive_rate=0.05
)
```

### **4. Saving and Loading Q-table**

```python
# Train agent
agent = QLearningDefenderAgent()
# ... training code ...

# Save Q-table
agent.save_q_table('models/defender_qtable.pkl')

# Later, load trained Q-table
new_agent = QLearningDefenderAgent()
new_agent.load_q_table('models/defender_qtable.pkl')

# Use for inference (set epsilon to 0 for pure exploitation)
new_agent.epsilon = 0.0
action = new_agent.choose_action(state)
```

### **5. Analyzing Agent Behavior**

```python
# Get policy for a specific state
state = State(traffic_level=2, suspicion_level=2, server_load_level=2)
policy = agent.get_policy(state)

print(f"Best action: {policy['best_action']}")
print(f"Q-values: {policy['q_values']}")

# Get Q-values for all actions
q_values = agent.get_q_values(state)
print(f"Q(allow): {q_values['allow']:.2f}")
print(f"Q(rate_limit): {q_values['rate_limit']:.2f}")
print(f"Q(block): {q_values['block']:.2f}")

# Get statistics
stats = agent.get_statistics()
print(f"Total updates: {stats['total_updates']}")
print(f"Q-table size: {stats['q_table_size']}")
print(f"Exploration rate: {stats['exploration_rate']:.2%}")

# Print top Q-values
agent.print_q_table(top_n=10)
```

---

## 🎯 **Action Meanings**

| Action ID | Name | Description |
|-----------|------|-------------|
| 0 | ALLOW | Let all traffic through |
| 1 | RATE_LIMIT | Throttle traffic to manageable levels |
| 2 | BLOCK | Block traffic completely |

---

## 📊 **State Space**

### **State Dimensions**

Each dimension has 4 levels (0-3):

1. **Traffic Level**
   - 0: Low (< 50 req/sec)
   - 1: Medium (50-150 req/sec)
   - 2: High (150-300 req/sec)
   - 3: Critical (> 300 req/sec)

2. **Suspicion Level**
   - 0: Low suspicion (< 10% attackers)
   - 1: Medium suspicion (10-30% attackers)
   - 2: High suspicion (30-50% attackers)
   - 3: Critical suspicion (> 50% attackers)

3. **Server Load Level**
   - 0: Low load (< 30%)
   - 1: Medium load (30-60%)
   - 2: High load (60-80%)
   - 3: Critical load (> 80%)

### **Total State Space Size**
- 4 × 4 × 4 = **64 possible states**
- With 3 actions = **192 Q-values** maximum

---

## ⚙️ **Hyperparameters**

### **Alpha (Learning Rate)**
```python
alpha: float = 0.1  # Range: 0.0 to 1.0
```
- **Higher α**: Fast learning, but unstable
- **Lower α**: Slow learning, but stable
- **Recommended**: 0.1 - 0.3

### **Gamma (Discount Factor)**
```python
gamma: float = 0.95  # Range: 0.0 to 1.0
```
- **Higher γ**: Values long-term rewards
- **Lower γ**: Values immediate rewards
- **Recommended**: 0.9 - 0.99

### **Epsilon (Exploration Rate)**
```python
epsilon: float = 0.1  # Range: 0.0 to 1.0
```
- **Higher ε**: More exploration
- **Lower ε**: More exploitation
- **Decays over time** with `epsilon_decay`
- **Recommended start**: 0.1 - 0.3

---

## 🔧 **Advanced Features**

### **1. Heuristic Fallback**

For unvisited states, uses intelligent heuristic:
```python
def _heuristic_action(self, state: State) -> int:
    # High threat -> BLOCK
    if all_high:
        return DefenseAction.BLOCK
    # Medium threat -> RATE_LIMIT
    elif medium_threat:
        return DefenseAction.RATE_LIMIT
    # Low threat -> ALLOW
    else:
        return DefenseAction.ALLOW
```

### **2. Epsilon Decay**

Automatic exploration reduction:
```python
epsilon_new = max(epsilon_min, epsilon * epsilon_decay)
```

### **3. Statistics Tracking**

```python
stats = agent.get_statistics()
# Returns:
# - total_updates
# - q_table_size
# - epsilon
# - exploration_count
# - exploitation_count
# - exploration_rate
```

### **4. Q-table Persistence**

```python
# Save
agent.save_q_table('path/to/file.pkl')

# Load
agent.load_q_table('path/to/file.pkl')
```

---

## 🧪 **Testing the Agent**

```python
import unittest
from rl.q_learning_defender import QLearningDefenderAgent, State, DefenseAction

class TestQLearningAgent(unittest.TestCase):
    
    def setUp(self):
        self.agent = QLearningDefenderAgent()
    
    def test_choose_action(self):
        state = State(traffic_level=2, suspicion_level=2, server_load_level=1)
        action = self.agent.choose_action(state)
        self.assertIn(action, [0, 1, 2])
    
    def test_update_q(self):
        state = State(1, 1, 1)
        next_state = State(0, 0, 0)
        
        # Initial Q-value should be 0
        initial_q = self.agent._get_q_value(state.to_tuple(), DefenseAction.BLOCK)
        self.assertEqual(initial_q, 0.0)
        
        # Update Q-value
        self.agent.update_q(state, DefenseAction.BLOCK, 10.0, next_state)
        
        # Q-value should have changed
        updated_q = self.agent._get_q_value(state.to_tuple(), DefenseAction.BLOCK)
        self.assertGreater(updated_q, 0.0)
    
    def test_state_discretization(self):
        from rl.q_learning_defender import discretize_traffic_level
        
        level = discretize_traffic_level(200)
        self.assertEqual(level, 2)  # High traffic

if __name__ == '__main__':
    unittest.main()
```

---

## 📈 **Performance Tips**

### **1. Tuning Hyperparameters**

```python
# For fast learning (less stable):
agent = QLearningDefenderAgent(alpha=0.3, epsilon=0.3)

# For stable learning (slower):
agent = QLearningDefenderAgent(alpha=0.05, epsilon=0.05)

# For aggressive exploration:
agent = QLearningDefenderAgent(epsilon=0.5, epsilon_decay=0.99)
```

### **2. Reward Shaping**

Design rewards to guide learning:
```python
# Good defense
reward = +10 if blocked_attack else -5

# Minimize false positives
reward -= false_positives * 2

# Maintain service quality
reward += legitimate_served * 0.1
```

### **3. Episode Management**

```python
# Reset epsilon periodically for exploration bursts
if episode % 500 == 0:
    agent.reset_epsilon()

# Save checkpoints
if episode % 100 == 0:
    agent.save_q_table(f'checkpoint_ep{episode}.pkl')
```

---

## 🎉 **Summary**

✅ **Q-table**: Dictionary-based, efficient storage  
✅ **choose_action()**: Epsilon-greedy policy  
✅ **update_q()**: Standard Q-learning update  
✅ **Actions**: 0=allow, 1=rate_limit, 2=block  
✅ **Hyperparameters**: alpha, gamma, epsilon  
✅ **State**: traffic_level, suspicion_level, server_load_level  
✅ **Discrete states**: 4 levels per dimension  
✅ **Helper functions**: State discretization utilities  
✅ **Persistence**: Save/load Q-table  
✅ **Statistics**: Comprehensive tracking  
✅ **Heuristics**: Intelligent fallback for new states  

---

## 📁 **File Location**

```
rl/q_learning_defender.py
```

**Total Lines**: ~450 lines  
**Classes**: 3 (DefenseAction, State, QLearningDefenderAgent)  
**Methods**: 15+ methods  
**Helper Functions**: 4 discretization functions  

---

## 🚀 **Integration with Simulation**

```python
from simulation.engine import SimulationEngine
from rl.q_learning_defender import QLearningDefenderAgent, create_state_from_simulation

# Initialize
engine = SimulationEngine()
agent = QLearningDefenderAgent()

# Run simulation with Q-learning
engine.reset()
engine.running = True

while engine.current_step < 1000:
    # Get state
    sim_state = engine.get_state()
    rl_state = create_state_from_simulation(
        traffic_rate=sim_state.total_requests,
        attacker_ratio=sim_state.active_attackers / (sim_state.active_attackers + sim_state.active_legitimate + 1),
        server_load=sim_state.server_load
    )
    
    # Choose and apply action
    action = agent.choose_action(rl_state)
    
    # Step simulation
    prev_state = sim_state
    engine.step()
    
    # Learn
    reward = engine.calculate_reward(prev_state)
    next_rl_state = create_state_from_simulation(...)
    agent.update_q(rl_state, action, reward, next_rl_state)
```

---

**Your Q-learning defender agent is complete and ready to use!** 🎉

