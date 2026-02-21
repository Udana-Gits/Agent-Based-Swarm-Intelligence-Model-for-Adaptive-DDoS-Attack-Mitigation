# Quick Start Commands - DDoS Defense Simulator

## Summary

A complete Python backend project structure has been created with:
- ✅ FastAPI backend with WebSocket support
- ✅ Modular architecture (simulation, agents, RL, swarm, API, utils, metrics)
- ✅ Q-learning implementation for adaptive defense
- ✅ Swarm intelligence (PSO and ACO)
- ✅ Comprehensive testing suite
- ✅ Configuration management
- ✅ Logging and monitoring
- ✅ Documentation (README.md, SETUP.md)

---

## Windows PowerShell - Quick Setup

```powershell
# Navigate to project directory
cd "C:\Users\udana\Desktop\KDU\3 - Git\Agent-Based Swarm Intelligence Model for Adaptive DDoS Attack Mitigation"

# Option 1: Use automated setup script
.\setup.ps1

# Option 2: Manual setup
# Step 1: Create virtual environment
python -m venv venv

# Step 2: Activate virtual environment
.\venv\Scripts\Activate.ps1

# Step 3: Upgrade pip
python -m pip install --upgrade pip

# Step 4: Install dependencies
pip install -r requirements.txt

# Step 5: Copy environment file
Copy-Item .env.example .env

# Step 6: Run the application
python main.py
```

---

## Linux/macOS - Quick Setup

```bash
# Navigate to project directory
cd "Agent-Based Swarm Intelligence Model for Adaptive DDoS Attack Mitigation"

# Option 1: Use automated setup script
chmod +x setup.sh
./setup.sh

# Option 2: Manual setup
# Step 1: Create virtual environment
python3 -m venv venv

# Step 2: Activate virtual environment
source venv/bin/activate

# Step 3: Upgrade pip
pip install --upgrade pip

# Step 4: Install dependencies
pip install -r requirements.txt

# Step 5: Copy environment file
cp .env.example .env

# Step 6: Run the application
python main.py
```

---

## After Installation

### Access the API
- **API Base**: http://localhost:8000
- **Swagger Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Test the API
```bash
# Health check
curl http://localhost:8000/

# Start simulation
curl -X POST http://localhost:8000/api/v1/simulation/start -H "Content-Type: application/json" -d "{}"

# Get simulation status
curl http://localhost:8000/api/v1/simulation/status

# Get metrics
curl http://localhost:8000/api/v1/metrics
```

### WebSocket Testing
Connect to WebSocket endpoints:
- Real-time simulation: `ws://localhost:8000/ws/simulation`
- Real-time metrics: `ws://localhost:8000/ws/metrics`

---

## Development Commands

### Run Tests
```bash
pytest                              # Run all tests
pytest --cov=. --cov-report=html   # With coverage report
pytest tests/test_simulation.py     # Specific test file
```

### Code Quality
```bash
black .      # Format code
flake8 .     # Lint code
mypy .       # Type checking
```

### Run Server (Development)
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Run Server (Production)
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

---

## Troubleshooting

### Execution Policy Error (Windows)
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Python Not Found (Windows)
Try using `py` instead of `python`:
```powershell
py -m venv venv
```

### Port Already in Use
Change port in `.env` file:
```
PORT=8080
```

---

## Project Structure Overview

```
.
├── main.py                  # Application entry point
├── requirements.txt         # Python dependencies
├── README.md               # Project documentation
├── SETUP.md                # Setup instructions
├── setup.ps1               # Windows setup script
├── setup.sh                # Linux/macOS setup script
├── .gitignore              # Git ignore rules
├── .env.example            # Environment template
│
├── api/                    # API endpoints
│   ├── routes.py          # REST API routes
│   ├── websocket.py       # WebSocket handlers
│   └── dependencies.py    # Dependency injection
│
├── simulation/             # Core simulation
│   ├── engine.py          # Simulation controller
│   ├── network.py         # Network topology
│   ├── traffic.py         # Traffic generation
│   └── attack.py          # Attack scenarios
│
├── agents/                 # Agent system
│   ├── base_agent.py      # Base agent class
│   ├── defense_agent.py   # Defense agents
│   └── monitor_agent.py   # Monitor agents
│
├── rl/                     # Q-learning
│   ├── q_learning.py      # Q-learning agent
│   ├── state.py           # State space
│   ├── action.py          # Action space
│   └── reward.py          # Reward function
│
├── swarm/                  # Swarm intelligence
│   ├── particle_swarm.py  # PSO algorithm
│   ├── ant_colony.py      # ACO algorithm
│   └── coordinator.py     # Swarm coordinator
│
├── metrics/                # Analytics
│   ├── collector.py       # Metrics collection
│   ├── analyzer.py        # Data analysis
│   └── visualizer.py      # Visualization
│
├── utils/                  # Utilities
│   ├── logger.py          # Logging setup
│   ├── config.py          # Configuration
│   └── validators.py      # Input validation
│
└── tests/                  # Test suite
    ├── test_simulation.py
    ├── test_agents.py
    ├── test_rl.py
    └── test_api.py
```

---

## Next Steps

1. ✅ Project structure created
2. ⏭️ Create virtual environment and install dependencies
3. ⏭️ Configure `.env` file with your preferences
4. ⏭️ Run the server: `python main.py`
5. ⏭️ Test the API at http://localhost:8000/docs
6. ⏭️ Start building your frontend or integrate with existing systems

---

## Additional Resources

- **README.md**: Comprehensive project documentation
- **SETUP.md**: Detailed setup and troubleshooting guide
- **API Docs**: Interactive documentation at `/docs` endpoint
- **Tests**: Example usage in `tests/` directory

For questions or issues, refer to the documentation or check the logs in `logs/app.log`.

