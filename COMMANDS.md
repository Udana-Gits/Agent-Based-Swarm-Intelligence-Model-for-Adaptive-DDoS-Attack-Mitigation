# Terminal Commands Reference

## Complete Setup Commands

### Windows PowerShell

```powershell
# Navigate to project directory
cd "C:\Users\udana\Desktop\KDU\3 - Git\Agent-Based Swarm Intelligence Model for Adaptive DDoS Attack Mitigation"

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Upgrade pip
python -m pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Create environment file
Copy-Item .env.example .env

# Run the application
python main.py
```

### Windows Command Prompt

```cmd
cd "C:\Users\udana\Desktop\KDU\3 - Git\Agent-Based Swarm Intelligence Model for Adaptive DDoS Attack Mitigation"
python -m venv venv
venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
python main.py
```

### Linux/macOS Bash

```bash
cd "Agent-Based Swarm Intelligence Model for Adaptive DDoS Attack Mitigation"
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
python main.py
```

---

## Alternative: One-Line Setup

### Windows PowerShell
```powershell
cd "C:\Users\udana\Desktop\KDU\3 - Git\Agent-Based Swarm Intelligence Model for Adaptive DDoS Attack Mitigation"; python -m venv venv; .\venv\Scripts\Activate.ps1; python -m pip install --upgrade pip; pip install -r requirements.txt; Copy-Item .env.example .env; python main.py
```

### Linux/macOS
```bash
python3 -m venv venv && source venv/bin/activate && pip install --upgrade pip && pip install -r requirements.txt && cp .env.example .env && python main.py
```

---

## Using Setup Scripts (Recommended)

### Windows
```powershell
# Run automated setup
.\setup.ps1

# Then start the application
.\venv\Scripts\Activate.ps1
python main.py
```

### Linux/macOS
```bash
# Make script executable
chmod +x setup.sh

# Run automated setup
./setup.sh

# Then start the application
source venv/bin/activate
python main.py
```

---

## Post-Installation Commands

### Verify Installation
```bash
# Check if virtual environment is activated
which python  # Linux/macOS
where python  # Windows

# Test the API
curl http://localhost:8000/
```

### Run Tests
```bash
# Activate virtual environment first
# Windows: .\venv\Scripts\Activate.ps1
# Linux/macOS: source venv/bin/activate

# Run tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test
pytest tests/test_api.py
```

### Development Server
```bash
# With auto-reload
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Production mode
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Code Quality
```bash
# Format code
black .

# Lint code
flake8 .

# Type checking
mypy .
```

---

## API Testing Commands

### Using curl

```bash
# Health check
curl http://localhost:8000/

# Get status
curl http://localhost:8000/api/v1/status

# Start simulation
curl -X POST http://localhost:8000/api/v1/simulation/start \
  -H "Content-Type: application/json" \
  -d "{}"

# Stop simulation
curl -X POST http://localhost:8000/api/v1/simulation/stop

# Get simulation status
curl http://localhost:8000/api/v1/simulation/status

# Get metrics
curl http://localhost:8000/api/v1/metrics

# Get metrics history
curl "http://localhost:8000/api/v1/metrics/history?limit=50"

# Reset simulation
curl -X POST http://localhost:8000/api/v1/simulation/reset
```

### Using PowerShell (Invoke-RestMethod)

```powershell
# Health check
Invoke-RestMethod -Uri "http://localhost:8000/" -Method Get

# Start simulation
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/simulation/start" `
  -Method Post `
  -ContentType "application/json" `
  -Body "{}"

# Get status
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/simulation/status" -Method Get

# Get metrics
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/metrics" -Method Get
```

---

## WebSocket Testing

### Using wscat (install with: npm install -g wscat)

```bash
# Connect to simulation stream
wscat -c ws://localhost:8000/ws/simulation

# Connect to metrics stream
wscat -c ws://localhost:8000/ws/metrics
```

### Using Python

```python
import asyncio
import websockets
import json

async def test_websocket():
    uri = "ws://localhost:8000/ws/simulation"
    async with websockets.connect(uri) as websocket:
        # Send command
        await websocket.send(json.dumps({"command": "get_status"}))
        
        # Receive response
        response = await websocket.recv()
        print(f"Received: {response}")

asyncio.run(test_websocket())
```

---

## Maintenance Commands

### Update Dependencies
```bash
pip install --upgrade -r requirements.txt
```

### Clean Project
```bash
# Remove Python cache
find . -type d -name __pycache__ -exec rm -rf {} +  # Linux/macOS
Get-ChildItem -Recurse -Directory -Filter __pycache__ | Remove-Item -Recurse -Force  # PowerShell

# Remove pytest cache
rm -rf .pytest_cache  # Linux/macOS
Remove-Item -Recurse -Force .pytest_cache  # PowerShell

# Remove coverage reports
rm -rf htmlcov .coverage  # Linux/macOS
Remove-Item -Recurse -Force htmlcov, .coverage  # PowerShell
```

### Deactivate Virtual Environment
```bash
deactivate
```

### Remove Virtual Environment
```bash
# Windows
Remove-Item -Recurse -Force venv

# Linux/macOS
rm -rf venv
```

---

## Environment Variables

Edit `.env` file to configure:

```env
# Server
HOST=0.0.0.0
PORT=8000
DEBUG=True

# Simulation
MAX_AGENTS=100
SIMULATION_SPEED=1.0

# Q-Learning
Q_LEARNING_RATE=0.1
Q_DISCOUNT_FACTOR=0.95
Q_EPSILON=0.1

# Swarm
SWARM_SIZE=50
PSO_INERTIA=0.5

# Network
NETWORK_NODES=1000
ATTACK_THRESHOLD=0.7
NORMAL_TRAFFIC_RATE=100
```

---

## Quick Reference

| Task | Command |
|------|---------|
| Create venv | `python -m venv venv` |
| Activate venv (Win) | `.\venv\Scripts\Activate.ps1` |
| Activate venv (Unix) | `source venv/bin/activate` |
| Install deps | `pip install -r requirements.txt` |
| Run server | `python main.py` |
| Run tests | `pytest` |
| Format code | `black .` |
| API docs | `http://localhost:8000/docs` |
| Deactivate venv | `deactivate` |

---

## Troubleshooting

### Execution Policy Error (Windows)
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Permission Denied (Linux/macOS)
```bash
chmod +x setup.sh
```

### Module Not Found Error
```bash
pip install -r requirements.txt --force-reinstall
```

### Port Already in Use
```bash
# Find process using port 8000
# Windows
netstat -ano | findstr :8000

# Linux/macOS
lsof -i :8000

# Then kill the process or change PORT in .env
```

