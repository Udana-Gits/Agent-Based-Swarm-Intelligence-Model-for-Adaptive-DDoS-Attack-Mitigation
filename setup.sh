#!/bin/bash
# Bash Setup Script for DDoS Defense Simulator
# Run this script to set up the project environment on Linux/macOS

echo "============================================"
echo "DDoS Defense Simulator - Setup Script"
echo "============================================"
echo ""

# Check if Python is installed
echo "Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    PYTHON_CMD="python3"
    echo "✓ Found Python: $PYTHON_VERSION"
else
    echo "✗ Python not found. Please install Python 3.10+"
    exit 1
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
$PYTHON_CMD -m venv venv
if [ $? -eq 0 ]; then
    echo "✓ Virtual environment created"
else
    echo "✗ Failed to create virtual environment"
    exit 1
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate
if [ $? -eq 0 ]; then
    echo "✓ Virtual environment activated"
else
    echo "✗ Failed to activate virtual environment"
    exit 1
fi

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip --quiet
if [ $? -eq 0 ]; then
    echo "✓ pip upgraded successfully"
else
    echo "✗ Failed to upgrade pip"
fi

# Install dependencies
echo ""
echo "Installing dependencies (this may take a few minutes)..."
pip install -r requirements.txt
if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed successfully"
else
    echo "✗ Failed to install dependencies"
    exit 1
fi

# Copy environment file
echo ""
echo "Setting up environment configuration..."
if [ -f .env ]; then
    echo "  .env file already exists, skipping..."
else
    cp .env.example .env
    echo "✓ Environment file created (.env)"
fi

# Summary
echo ""
echo "============================================"
echo "Setup Complete!"
echo "============================================"
echo ""
echo "To start the application:"
echo "  1. Activate virtual environment: source venv/bin/activate"
echo "  2. Run the server: python main.py"
echo "  3. Open browser: http://localhost:8000/docs"
echo ""
echo "For more information, see README.md and SETUP.md"

