# Agent-Based Swarm Intelligence Model for Adaptive DDoS Attack Mitigation

An AI-powered DDoS defense simulator using swarm intelligence and reinforcement learning (Q-learning) for adaptive threat mitigation. This system simulates real-time DDoS attacks and defense mechanisms with a FastAPI backend and WebSocket support for live monitoring.

## 🚀 Features

- **Real-time Simulation**: WebSocket-based streaming for live attack/defense monitoring
- **Swarm Intelligence**: Collaborative agent-based defense mechanisms
- **Q-Learning**: Adaptive reinforcement learning for intelligent threat response
- **Modular Architecture**: Clean, maintainable project structure
- **RESTful API**: FastAPI-powered backend with automatic documentation
- **Comprehensive Metrics**: Real-time performance monitoring and analytics

## 📋 Requirements

- Python 3.10 or higher
- pip (Python package manager)

## 🛠️ Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd "Agent-Based Swarm Intelligence Model for Adaptive DDoS Attack Mitigation"
```

### 2. Create Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv venv
```

**Linux/macOS:**
```bash
python3 -m venv venv
```

### 3. Activate Virtual Environment

**Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
venv\Scripts\activate.bat
```

**Linux/macOS:**
```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## 🏃 Running the Application

### Start the Server

```bash
python main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API Base URL**: http://localhost:8000
- **API Documentation (Swagger UI)**: http://localhost:8000/docs
- **API Documentation (ReDoc)**: http://localhost:8000/redoc

## 📁 Project Structure

```
.
├── main.py                     # Application entry point
├── requirements.txt            # Python dependencies
├── README.md                   # Project documentation
├── .gitignore                  # Git ignore rules
├── .env.example                # Environment variables template
│
├── api/                        # API endpoints and routing
│   ├── __init__.py
│   ├── routes.py              # API route definitions
│   ├── websocket.py           # WebSocket handlers
│   └── dependencies.py        # Dependency injection
│
├── simulation/                 # Core simulation engine
│   ├── __init__.py
│   ├── engine.py              # Main simulation controller
│   ├── network.py             # Network topology simulation
│   ├── traffic.py             # Traffic generation
│   └── attack.py              # Attack scenario definitions
│
├── agents/                     # Agent-based system components
│   ├── __init__.py
│   ├── base_agent.py          # Abstract base agent
│   ├── defense_agent.py       # Defense mechanism agents
│   └── monitor_agent.py       # Monitoring agents
│
├── rl/                         # Reinforcement Learning (Q-learning)
│   ├── __init__.py
│   ├── q_learning.py          # Q-learning implementation
│   ├── state.py               # State representation
│   ├── action.py              # Action space definition
│   └── reward.py              # Reward function
│
├── swarm/                      # Swarm intelligence algorithms
│   ├── __init__.py
│   ├── particle_swarm.py      # PSO implementation
│   ├── ant_colony.py          # ACO implementation
│   └── coordinator.py         # Swarm coordination
│
├── metrics/                    # Performance metrics and analytics
│   ├── __init__.py
│   ├── collector.py           # Metrics collection
│   ├── analyzer.py            # Data analysis
│   └── visualizer.py          # Visualization utilities
│
├── utils/                      # Utility functions and helpers
│   ├── __init__.py
│   ├── logger.py              # Logging configuration
│   ├── config.py              # Configuration management
│   └── validators.py          # Input validation
│
├── models/                     # Saved ML models
│   └── .gitkeep
│
├── logs/                       # Application logs
│   └── .gitkeep
│
└── tests/                      # Unit and integration tests
    ├── __init__.py
    ├── test_simulation.py
    ├── test_agents.py
    ├── test_rl.py
    └── test_api.py
```

## 🔌 API Endpoints

### Core Endpoints

- `GET /` - Health check
- `GET /api/v1/status` - System status
- `POST /api/v1/simulation/start` - Start simulation
- `POST /api/v1/simulation/stop` - Stop simulation
- `GET /api/v1/simulation/status` - Get simulation status
- `GET /api/v1/metrics` - Get performance metrics

### WebSocket Endpoints

- `WS /ws/simulation` - Real-time simulation updates
- `WS /ws/metrics` - Real-time metrics streaming

## 🧪 Testing

Run the test suite:

```bash
pytest
```

Run with coverage:

```bash
pytest --cov=. --cov-report=html
```

## 🔧 Configuration

Create a `.env` file in the root directory (copy from `.env.example`):

```env
# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=True

# Simulation Parameters
MAX_AGENTS=100
SIMULATION_SPEED=1.0
Q_LEARNING_RATE=0.1
Q_DISCOUNT_FACTOR=0.95
```

## 📊 Metrics and Monitoring

The system tracks:
- Attack detection rate
- False positive/negative rates
- Response time
- Resource utilization
- Agent collaboration efficiency
- Q-learning convergence

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Authors

Your Name - Initial work

## 🙏 Acknowledgments

- FastAPI for the excellent web framework
- Research papers on swarm intelligence and DDoS mitigation
- Open-source community

## 📧 Contact

For questions or support, please open an issue on GitHub.

