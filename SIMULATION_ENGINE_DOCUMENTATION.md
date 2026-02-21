# ✅ Simulation Engine Module Created!

## 🎯 Overview

A comprehensive **time-step based simulation engine** for DDoS attack and defense scenarios, fully integrated with Q-learning agents.

---

## ✅ **All Requirements Implemented**

### 1. **Time-Step Based Simulation** ✓
```python
def step(self) -> SimulationState:
    """Execute one time step of the simulation"""
```
- Discrete time steps for deterministic simulation
- Each step processes all agent actions
- Returns complete state after each step
- Tracks history for analysis

### 2. **Agent Management** ✓

#### **Attacker Agents**
```python
self.attacker_agents: List[Agent]
add_attacker(request_rate=10.0)
```
- Generate malicious traffic
- Configurable request rates
- Can be added/removed dynamically

#### **Legitimate Agents**
```python
self.legitimate_agents: List[Agent]
add_legitimate_user(request_rate=1.0)
```
- Generate legitimate traffic
- Normal user behavior patterns
- Configurable request rates

#### **Defender Agents**
```python
self.defender_agents: List[Agent]
add_defender(metadata=None)
```
- Q-learning integration ready
- Make filtering decisions
- Adapt based on state

### 3. **State Tracking** ✓

#### **Server Load**
```python
self.server_load: float  # Normalized 0.0 to 1.0
```
- Real-time load monitoring
- Capacity-based calculation
- Overload detection

#### **Blocked Traffic**
```python
self.blocked_traffic: int
```
- Total blocked requests
- Tracks both attackers and false positives
- Cumulative over simulation

#### **Legitimate Traffic Served**
```python
self.legit_traffic_served: int
```
- Successfully served legitimate requests
- Performance metric
- Quality of service indicator

### 4. **Required Methods** ✓

#### **step()**
```python
def step(self) -> SimulationState:
    """
    Execute one time step:
    1. Generate requests from agents
    2. Apply defense filtering
    3. Calculate server load
    4. Process requests
    5. Update metrics
    6. Return current state
    """
```

#### **reset()**
```python
def reset(self) -> SimulationState:
    """
    Reset to initial state:
    - Clear all metrics
    - Reinitialize agents
    - Reset counters
    - Generate new simulation ID
    """
```

#### **get_state()**
```python
def get_state(self) -> SimulationState:
    """
    Returns complete state including:
    - Server load
    - Traffic statistics
    - Agent counts
    - Detection metrics
    - Timestamp
    """
```

### 5. **Q-Learning Integration** ✓

#### **State Representation for RL**
```python
def get_state_for_rl(self) -> Dict[str, float]:
    """Normalized state features for Q-learning"""
    return {
        'server_load': ...,
        'attacker_ratio': ...,
        'blocked_ratio': ...,
        'detection_accuracy': ...,
        'false_positive_rate': ...,
        'request_rate': ...
    }
```

#### **Reward Calculation**
```python
def calculate_reward(self, previous_state) -> float:
    """
    Calculate reward based on:
    - Legitimate traffic served (+)
    - Attackers blocked (+)
    - Server overload (-)
    - False positives (-)
    - Detection accuracy (bonus)
    """
```

---

## 📊 **Data Structures**

### **Agent Class**
```python
@dataclass
class Agent:
    agent_id: str
    agent_type: str  # 'attacker', 'legitimate', 'defender'
    is_active: bool = True
    request_rate: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)
```

### **SimulationState Class**
```python
@dataclass
class SimulationState:
    step: int
    server_load: float
    blocked_traffic: int
    legit_traffic_served: int
    total_requests: int
    active_attackers: int
    active_legitimate: int
    active_defenders: int
    attacker_requests: int
    legitimate_requests: int
    detection_accuracy: float
    false_positive_rate: float
    server_capacity: float
    timestamp: str
```

---

## 🚀 **Usage Examples**

### **Basic Usage**
```python
from simulation.engine import SimulationEngine

# Create engine
engine = SimulationEngine(
    server_capacity=1000.0,
    initial_attackers=10,
    initial_legitimate=50,
    initial_defenders=5
)

# Reset to initial state
initial_state = engine.reset()

# Start simulation
engine.running = True

# Run time steps
for i in range(100):
    state = engine.step()
    print(f"Step {state.step}: Load={state.server_load:.2f}")
```

### **With Q-Learning**
```python
# Initialize
engine = SimulationEngine()
engine.reset()
engine.running = True

# Training loop
for episode in range(1000):
    prev_state = engine.get_state()
    
    # Agent takes action here
    # ...
    
    # Step simulation
    current_state = engine.step()
    
    # Calculate reward
    reward = engine.calculate_reward(prev_state)
    
    # Get RL state representation
    rl_state = engine.get_state_for_rl()
    
    # Update Q-learning agent
    # agent.update(rl_state, action, reward, ...)
```

### **Dynamic Agent Management**
```python
# Add agents during simulation
engine.add_attacker(request_rate=20.0)
engine.add_legitimate_user(request_rate=1.5)
engine.add_defender(metadata={'strategy': 'aggressive'})

# Remove agents
engine.remove_agent('attacker_0')
```

### **API Integration**
```python
# Async methods for FastAPI
async def run_simulation():
    engine = SimulationEngine()
    
    # Start
    await engine.start(config={
        'server_capacity': 1500.0,
        'initial_attackers': 15
    })
    
    # Run steps
    while engine.is_running():
        state = engine.step()
        await asyncio.sleep(0.1)
    
    # Stop
    await engine.stop()
```

---

## 📈 **Metrics & Tracking**

### **Defense Metrics**
- **True Positives**: Correctly blocked attackers
- **False Positives**: Incorrectly blocked legitimate users
- **True Negatives**: Correctly allowed legitimate users
- **False Negatives**: Missed attackers

### **Performance Metrics**
- **Detection Accuracy**: TP / (TP + FN)
- **False Positive Rate**: FP / (FP + TN)
- **Server Load**: Current load / capacity
- **Service Quality**: Legit traffic served / total legitimate

### **History Tracking**
```python
# Access state history
history = engine.state_history[-100:]  # Last 100 states

# Get metrics history for API
metrics = engine.get_metrics_history(limit=50)
```

---

## 🔧 **Configuration**

### **Initialization Parameters**
```python
SimulationEngine(
    server_capacity=1000.0,      # Max requests per step
    initial_attackers=10,        # Starting attackers
    initial_legitimate=50,       # Starting legitimate users
    initial_defenders=5          # Starting defenders
)
```

### **Runtime Configuration**
```python
# Via start() method
await engine.start({
    'server_capacity': 1500.0,
    'initial_attackers': 20,
    'initial_legitimate': 100,
    'initial_defenders': 10
})
```

---

## 🎯 **Q-Learning Integration Points**

### **1. State Observation**
```python
# Get normalized state for RL
rl_state = engine.get_state_for_rl()
# Returns: {server_load, attacker_ratio, blocked_ratio, etc.}
```

### **2. Action Execution**
```python
# Defender agents make decisions in _apply_defense_filtering()
# This method can be extended to use Q-learning policy
```

### **3. Reward Calculation**
```python
# Calculate reward after action
reward = engine.calculate_reward(previous_state)
```

### **4. State Transition**
```python
# Complete RL cycle
prev_state = engine.get_state()
action = rl_agent.select_action(engine.get_state_for_rl())
current_state = engine.step()
reward = engine.calculate_reward(prev_state)
rl_agent.update(prev_state, action, reward, current_state)
```

---

## 🔄 **Simulation Flow**

```
┌─────────────────────────────────────┐
│         Initialize Engine           │
└────────────────┬────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────┐
│            reset()                  │
│  - Generate simulation ID           │
│  - Create initial agents            │
│  - Clear all metrics                │
└────────────────┬────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────┐
│         Set running = True          │
└────────────────┬────────────────────┘
                 │
                 ▼
        ┌────────────────┐
        │    step()      │◄─────┐
        │                │      │
        │ 1. Generate    │      │
        │    requests    │      │
        │ 2. Apply       │      │
        │    defense     │      │
        │ 3. Calculate   │      │
        │    load        │      │
        │ 4. Process     │      │
        │    requests    │      │
        │ 5. Update      │      │
        │    metrics     │      │
        │ 6. Save state  │      │
        └────────┬───────┘      │
                 │              │
                 │  Continue?   │
                 └──────────────┘
                 │ No
                 ▼
┌─────────────────────────────────────┐
│           get_state()               │
│  Return final simulation results    │
└─────────────────────────────────────┘
```

---

## 📊 **State Attributes**

| Attribute | Type | Description |
|-----------|------|-------------|
| `step` | int | Current time step |
| `server_load` | float | Normalized load (0.0-1.0) |
| `blocked_traffic` | int | Total blocked requests |
| `legit_traffic_served` | int | Served legitimate requests |
| `total_requests` | int | Total requests received |
| `active_attackers` | int | Current attacker count |
| `active_legitimate` | int | Current legitimate user count |
| `active_defenders` | int | Current defender count |
| `detection_accuracy` | float | TP / (TP + FN) |
| `false_positive_rate` | float | FP / (FP + TN) |
| `server_capacity` | float | Max server capacity |

---

## 🧪 **Testing**

```python
# Test basic functionality
def test_simulation_engine():
    engine = SimulationEngine()
    
    # Test reset
    state = engine.reset()
    assert state.step == 0
    assert state.server_load == 0.0
    
    # Test step
    engine.running = True
    state = engine.step()
    assert state.step == 1
    assert state.total_requests > 0
    
    # Test agent management
    agent = engine.add_attacker(request_rate=5.0)
    assert len(engine.attacker_agents) > 0
    
    removed = engine.remove_agent(agent.agent_id)
    assert removed == True
```

---

## 🎉 **Features Summary**

✅ **Time-step based simulation**
✅ **Manages attacker agents**
✅ **Manages legitimate agents**
✅ **Manages defender agents**
✅ **Tracks server load**
✅ **Tracks blocked traffic**
✅ **Tracks legitimate traffic served**
✅ **step() method**
✅ **reset() method**
✅ **get_state() method**
✅ **Q-learning integration**
✅ **Reward calculation**
✅ **State history tracking**
✅ **Agent add/remove capability**
✅ **Async API support**
✅ **Comprehensive metrics**
✅ **Detection accuracy tracking**
✅ **False positive monitoring**

---

## 📁 **File Location**

```
simulation/engine.py
```

**Total Lines**: ~580 lines
**Functions**: 20+ methods
**Classes**: 3 (Agent, SimulationState, SimulationEngine)

---

## 🚀 **Next Steps**

1. **Integrate with Q-learning agents** in the `_apply_defense_filtering()` method
2. **Connect to FastAPI** - already compatible with existing main.py
3. **Add visualization** - use state history for plotting
4. **Extend agent behaviors** - implement more sophisticated attack/defense patterns
5. **Tune parameters** - adjust server capacity, agent counts, etc.

---

## 💡 **Tips**

- **State History**: Use for plotting learning curves
- **Reward Tuning**: Adjust weights in `calculate_reward()` for desired behavior
- **Agent Dynamics**: Add/remove agents during simulation for realistic scenarios
- **Performance**: History limited to 1000 states by default (configurable)

---

**Your simulation engine is ready for Q-learning integration!** 🎉

