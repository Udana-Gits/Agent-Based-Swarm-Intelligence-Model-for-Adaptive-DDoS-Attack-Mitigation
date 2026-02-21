# 🚀 HOW TO RUN THIS PROJECT

Complete guide to get the DDoS Defense Visualizer running on your system.

---

## 📋 **Prerequisites**

Before starting, ensure you have:

### **Required**
- ✅ **Python 3.10+** - [Download](https://www.python.org/downloads/)
- ✅ **Node.js 16+** - [Download](https://nodejs.org/)
- ✅ **npm** (comes with Node.js)

### **Verify Installation**
```powershell
# Check Python
python --version
# or
py --version

# Check Node.js
node --version

# Check npm
npm --version
```

---

## 🎯 **Quick Start (3 Steps)**

### **Step 1: Clone/Navigate to Project**
```powershell
cd "C:\Users\udana\Desktop\KDU\3 - Git\Agent-Based Swarm Intelligence Model for Adaptive DDoS Attack Mitigation"
```

### **Step 2: Install Everything**
```powershell
# Run automated setup (installs both backend and frontend)
.\setup.ps1
.\setup-frontend.ps1
```

### **Step 3: Start Both Services**

**Terminal 1 - Backend:**
```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Start backend server
python main.py
```

**Terminal 2 - Frontend:**
```powershell
# Navigate to frontend
cd frontend

# Start frontend dev server
npm run dev
```

### **Step 4: Open Browser**
```
http://localhost:3000
```

**✅ You're done! The application should be running.**

---

## 📝 **Detailed Step-by-Step Guide**

### **🐍 Backend Setup (Python)**

#### **1. Create Virtual Environment**
```powershell
# Using Python
python -m venv venv

# OR using py (if python doesn't work)
py -m venv venv
```

#### **2. Activate Virtual Environment**

**Windows PowerShell:**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**
```cmd
venv\Scripts\activate.bat
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

**✅ You should see `(venv)` in your prompt**

#### **3. Install Python Dependencies**
```powershell
pip install -r requirements.txt
```

**Expected packages:**
- FastAPI
- Uvicorn
- NumPy
- WebSockets
- Pydantic
- NetworkX
- Matplotlib (optional)

#### **4. Verify Backend Installation**
```powershell
python -c "import fastapi; import uvicorn; print('Backend dependencies OK!')"
```

---

### **⚛️ Frontend Setup (React)**

#### **1. Navigate to Frontend Directory**
```powershell
cd frontend
```

#### **2. Install Node Dependencies**
```powershell
npm install
```

**This installs:**
- React 18
- Vite
- React Three Fiber
- Tailwind CSS
- Recharts
- Zustand
- ~90 packages total (~150MB)

**⏱️ Takes 1-3 minutes depending on internet speed**

#### **3. Verify Frontend Installation**
```powershell
npm list react react-dom vite
```

---

## ▶️ **Running the Application**

### **Method 1: Two Terminals (Recommended)**

**Terminal 1 - Backend:**
```powershell
# From project root
.\venv\Scripts\Activate.ps1
python main.py
```

**Output:**
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Terminal 2 - Frontend:**
```powershell
# From project root
cd frontend
npm run dev
```

**Output:**
```
VITE v5.0.8  ready in 500 ms

➜  Local:   http://localhost:3000/
➜  Network: use --host to expose
```

### **Method 2: Background Backend (Alternative)**

**Windows PowerShell:**
```powershell
# Start backend in background
Start-Process powershell -ArgumentList "-Command", "cd '$PWD'; .\venv\Scripts\Activate.ps1; python main.py"

# Start frontend in current terminal
cd frontend
npm run dev
```

---

## 🌐 **Access the Application**

### **Frontend (Main UI)**
```
http://localhost:3000
```

### **Backend API**
```
http://localhost:8000
```

### **API Documentation (Swagger)**
```
http://localhost:8000/docs
```

### **WebSocket Endpoint**
```
ws://localhost:8000/ws
```

---

## 🎮 **Using the Application**

### **1. Check Connection Status**
- Look for **green indicator** in header: "Connected"
- If red: Backend may not be running

### **2. Start Simulation**
1. Click **"⚙️ Config"** button (optional - adjust settings)
2. Click **"▶ Start Simulation"** button
3. Watch the 3D visualization come to life!

### **3. View Metrics**
- **Left side**: Normal Defense metrics
- **Right side**: Swarm Defense metrics
- **Bottom panels**: Real-time charts

### **4. Interact with 3D Scene**
- **Rotate**: Left click + drag
- **Zoom**: Mouse wheel
- **Pan**: Right click + drag

### **5. Stop Simulation**
- Click **"⏹ Stop Simulation"** button

---

## 🔧 **Troubleshooting**

### **Problem: "Python not found"**

**Solution:**
```powershell
# Try 'py' instead
py --version

# Or add Python to PATH:
# 1. Search "Environment Variables" in Windows
# 2. Edit "Path" under System Variables
# 3. Add Python installation directory
# 4. Restart terminal
```

### **Problem: "Cannot activate virtual environment"**

**Solution:**
```powershell
# Enable script execution (run as Administrator)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Then try activating again
.\venv\Scripts\Activate.ps1
```

### **Problem: "Module not found"**

**Solution:**
```powershell
# Make sure venv is activated (you should see (venv) in prompt)
.\venv\Scripts\Activate.ps1

# Reinstall dependencies
pip install -r requirements.txt
```

### **Problem: "Port 8000 already in use"**

**Solution:**
```powershell
# Find and kill process using port 8000
netstat -ano | findstr :8000
taskkill /PID <PID_NUMBER> /F

# Or change port in main.py:
# uvicorn.run(app, host="0.0.0.0", port=8001)
```

### **Problem: "npm install fails"**

**Solution:**
```powershell
# Clear npm cache
npm cache clean --force

# Delete node_modules and package-lock.json
Remove-Item -Recurse -Force node_modules
Remove-Item package-lock.json

# Try again
npm install
```

### **Problem: "WebSocket not connecting"**

**Check:**
1. ✅ Backend is running on port 8000
2. ✅ No firewall blocking
3. ✅ Browser console for errors (F12)
4. ✅ Try manual connection: `ws://localhost:8000/ws`

**Solution:**
```powershell
# Restart both services
# Kill backend (Ctrl+C)
# Kill frontend (Ctrl+C)
# Start backend again
python main.py
# Start frontend again
npm run dev
```

### **Problem: "Frontend won't start"**

**Solution:**
```powershell
# Check Node version (needs 16+)
node --version

# Update Node if needed
# Download from https://nodejs.org/

# Clear Vite cache
cd frontend
Remove-Item -Recurse -Force node_modules/.vite
npm run dev
```

### **Problem: "3D scene not rendering"**

**Check:**
1. ✅ WebGL supported: Visit `chrome://gpu`
2. ✅ Graphics drivers updated
3. ✅ Try different browser (Chrome/Firefox)
4. ✅ Hardware acceleration enabled

---

## 🔍 **Verification Checklist**

Before starting, verify:

```powershell
# ✅ Python installed
python --version  # Should show 3.10+

# ✅ Node.js installed
node --version    # Should show 16+

# ✅ In correct directory
Get-Location      # Should end with "...Agent-Based Swarm Intelligence Model for Adaptive DDoS Attack Mitigation"

# ✅ Virtual environment exists
Test-Path venv    # Should return True

# ✅ Frontend directory exists
Test-Path frontend # Should return True

# ✅ Dependencies installed (backend)
.\venv\Scripts\Activate.ps1
pip list | Select-String "fastapi"  # Should show fastapi

# ✅ Dependencies installed (frontend)
cd frontend
Test-Path node_modules  # Should return True
```

---

## 📊 **Expected Behavior**

### **Backend (Terminal 1)**
```
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### **Frontend (Terminal 2)**
```
VITE v5.0.8  ready in 500 ms

➜  Local:   http://localhost:3000/
➜  Network: use --host to expose
```

### **Browser**
- ✅ Page loads at `http://localhost:3000`
- ✅ Header shows "DDoS Defense Visualizer"
- ✅ Connection status: **Green** "connected"
- ✅ Split screen visible (Normal | Swarm)
- ✅ 3D scenes render
- ✅ Start button clickable

---

## 🎯 **Common Workflows**

### **Daily Development**
```powershell
# Start backend
.\venv\Scripts\Activate.ps1
python main.py

# New terminal - Start frontend
cd frontend
npm run dev

# Open http://localhost:3000
```

### **After Pulling Updates**
```powershell
# Update backend dependencies
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Update frontend dependencies
cd frontend
npm install
```

### **Clean Install**
```powershell
# Remove virtual environment
Remove-Item -Recurse -Force venv

# Recreate
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Remove frontend node_modules
cd frontend
Remove-Item -Recurse -Force node_modules
npm install
```

---

## 📁 **Project Structure**

```
Project Root/
├── venv/              # Python virtual environment (after setup)
├── main.py            # Backend entry point ← Start here
├── requirements.txt   # Python dependencies
├── agents/            # Agent logic
├── api/               # FastAPI routes
├── metrics/           # Metrics tracking
├── rl/                # Q-learning
├── simulation/        # Simulation engine
├── swarm/             # Swarm intelligence
├── utils/             # Utilities
└── frontend/          # React frontend
    ├── src/           # React source
    ├── node_modules/  # Node dependencies (after npm install)
    ├── package.json   # Frontend dependencies
    └── vite.config.js # Vite config
```

---

## 🆘 **Getting Help**

### **Check Logs**
```powershell
# Backend logs appear in Terminal 1
# Frontend logs appear in Terminal 2
# Browser console (F12) for frontend errors
```

### **Documentation**
- `README.md` - Project overview
- `SETUP.md` - Detailed setup
- `QUICKSTART.md` - Quick start guide
- `COMPLETE_PROJECT_SUMMARY.md` - Full project details
- `frontend/README.md` - Frontend specific

### **Test Components**
```powershell
# Test backend
curl http://localhost:8000/health

# Test WebSocket (in browser console)
ws = new WebSocket('ws://localhost:8000/ws')
ws.onopen = () => console.log('Connected!')
```

---

## ✅ **Success Indicators**

You know it's working when:

1. ✅ Backend terminal shows "Uvicorn running on http://0.0.0.0:8000"
2. ✅ Frontend terminal shows "Local: http://localhost:3000/"
3. ✅ Browser opens and shows the app
4. ✅ Header shows green "connected" indicator
5. ✅ 3D scenes are visible on both sides
6. ✅ Clicking "Start Simulation" makes things move
7. ✅ Metrics update in real-time
8. ✅ No red errors in browser console (F12)

---

## 🎉 **You're All Set!**

The application should now be running with:
- 🐍 **Backend**: Python FastAPI server on port 8000
- ⚛️ **Frontend**: React + Vite dev server on port 3000
- 🔌 **WebSocket**: Real-time connection established
- 🎨 **3D Visualization**: Rendering with React Three Fiber
- 📊 **Metrics**: Live charts updating

**Enjoy visualizing DDoS defense with AI swarm intelligence!** 🚀

---

## 📞 **Quick Commands Reference**

```powershell
# Backend
.\venv\Scripts\Activate.ps1      # Activate venv
python main.py                    # Start backend
deactivate                        # Deactivate venv

# Frontend  
cd frontend                       # Go to frontend
npm install                       # Install deps
npm run dev                       # Start dev server
npm run build                     # Build for production

# Verification
python --version                  # Check Python
node --version                    # Check Node
pip list                          # List Python packages
npm list                          # List Node packages

# Troubleshooting
pip install -r requirements.txt   # Reinstall Python deps
npm cache clean --force           # Clear npm cache
netstat -ano | findstr :8000      # Check port 8000
taskkill /PID <PID> /F           # Kill process
```

---

**Date**: February 21, 2026  
**Status**: ✅ Production Ready  
**Version**: 1.0.0

