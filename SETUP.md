# Setup Guide

## Quick Start Commands

### Windows PowerShell

```powershell
# 1. Create virtual environment
python -m venv venv

# 2. Activate virtual environment
.\venv\Scripts\Activate.ps1

# 3. Upgrade pip
python -m pip install --upgrade pip

# 4. Install dependencies
pip install -r requirements.txt

# 5. Copy environment template
Copy-Item .env.example .env

# 6. Run the application
python main.py
```

### Windows Command Prompt

```cmd
# 1. Create virtual environment
python -m venv venv

# 2. Activate virtual environment
venv\Scripts\activate.bat

# 3. Upgrade pip
python -m pip install --upgrade pip

# 4. Install dependencies
pip install -r requirements.txt

# 5. Copy environment template
copy .env.example .env

# 6. Run the application
python main.py
```

### Linux/macOS

```bash
# 1. Create virtual environment
python3 -m venv venv

# 2. Activate virtual environment
source venv/bin/activate

# 3. Upgrade pip
pip install --upgrade pip

# 4. Install dependencies
pip install -r requirements.txt

# 5. Copy environment template
cp .env.example .env

# 6. Run the application
python main.py
```

## Development Commands

### Running Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_simulation.py
```

### Code Quality
```bash
# Format code with black
black .

# Lint with flake8
flake8 .

# Type checking with mypy
mypy .
```

### Running the Server

```bash
# Development mode (auto-reload)
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Production mode
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## Troubleshooting

### Python Version
Ensure you're using Python 3.10 or higher:
```bash
python --version
```

### Virtual Environment Activation Issues (Windows)
If you get an execution policy error:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Port Already in Use
If port 8000 is already in use, change it in `.env`:
```
PORT=8080
```

### Missing Dependencies
If you encounter import errors:
```bash
pip install -r requirements.txt --force-reinstall
```

## Verifying Installation

After installation, test the API:

1. Start the server: `python main.py`
2. Open browser: http://localhost:8000/docs
3. You should see the Swagger UI documentation

## Next Steps

1. Configure `.env` file with your settings
2. Read the API documentation at `/docs`
3. Start a simulation via API or WebSocket
4. Monitor metrics in real-time

