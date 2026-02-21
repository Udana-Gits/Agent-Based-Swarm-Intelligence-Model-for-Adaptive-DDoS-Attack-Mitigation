# 🚀 QUICK REFERENCE - HOW TO RUN

## ⚡ **TL;DR**

### **First Time:**
```powershell
.\setup.ps1
.\setup-frontend.ps1
```

### **Every Time:**
```powershell
.\start.ps1
```

### **Open:**
```
http://localhost:3000
```

**Done!** ✅

---

## 📋 **Commands Cheat Sheet**

| Action | Command |
|--------|---------|
| **Setup Backend** | `.\setup.ps1` |
| **Setup Frontend** | `.\setup-frontend.ps1` |
| **Start (Easy)** | `.\start.ps1` or `.\start.bat` |
| **Start Backend** | `.\venv\Scripts\Activate.ps1; python main.py` |
| **Start Frontend** | `cd frontend; npm run dev` |
| **Stop** | `Ctrl+C` in terminals |
| **Reinstall Backend** | `pip install -r requirements.txt` |
| **Reinstall Frontend** | `cd frontend; npm install` |

---

## 🌐 **URLs**

- **App**: http://localhost:3000
- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/docs

---

## ✅ **Success Indicators**

- ✅ Backend: "Uvicorn running on http://0.0.0.0:8000"
- ✅ Frontend: "Local: http://localhost:3000/"
- ✅ Browser: Green "connected" indicator
- ✅ 3D scenes visible on both sides

---

## 🐛 **Quick Fixes**

| Problem | Solution |
|---------|----------|
| Python not found | `py --version` |
| Can't activate venv | `Set-ExecutionPolicy RemoteSigned` |
| Port 8000 in use | `netstat -ano \| findstr :8000; taskkill /PID <PID> /F` |
| WebSocket error | Restart both services |

---

## 🎮 **Controls**

- ▶️ Start Simulation
- ⏹️ Stop Simulation
- ⚙️ Config Settings
- 🖱️ Left Drag = Rotate 3D
- 🖱️ Scroll = Zoom
- 🖱️ Right Drag = Pan

---

## 📖 **Full Docs**

- `HOW_TO_RUN.md` - Complete guide
- `QUICKSTART.md` - Quick start
- `README.md` - Overview

---

**Print this page for quick reference!** 📄

