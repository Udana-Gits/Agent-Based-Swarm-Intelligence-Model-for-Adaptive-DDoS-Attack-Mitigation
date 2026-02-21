# DDoS Defense Visualizer - Frontend

A React-based 3D visualization dashboard for real-time DDoS defense simulation with split-screen comparison between normal and swarm intelligence defense strategies.

## 🚀 Features

### 🎨 Visual Components
- **3D Network Visualization** - Interactive Three.js scene with React Three Fiber
- **Split-Screen Comparison** - Side-by-side view of Normal vs Swarm Defense
- **Real-time Metrics Dashboard** - Live charts and statistics
- **Traffic Particle System** - Animated network traffic visualization
- **Server Health Indicator** - Visual representation of server status

### 📊 Metrics Tracking
- Server health and load
- Attack success/block rates
- False positive rates
- Detection times
- System uptime
- Historical trend charts

### 🔌 Real-time Communication
- WebSocket connection to backend
- Auto-reconnection on disconnect
- Live simulation updates
- Bi-directional messaging

## 🛠️ Tech Stack

- **React 18** - UI framework
- **Vite** - Build tool and dev server
- **React Three Fiber** - Three.js React renderer
- **@react-three/drei** - Three.js helpers
- **Tailwind CSS** - Utility-first CSS
- **Recharts** - Chart library
- **Zustand** - State management

## 📦 Installation

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

## 🔧 Configuration

### Vite Config (`vite.config.js`)
```javascript
{
  server: {
    port: 3000,
    proxy: {
      '/api': 'http://localhost:8000',
      '/ws': 'ws://localhost:8000'
    }
  }
}
```

### Backend Connection
The frontend connects to the Python FastAPI backend at `ws://localhost:8000/ws`

## 📁 Project Structure

```
frontend/
├── public/              # Static assets
├── src/
│   ├── components/      # React components
│   │   ├── NetworkVisualization.jsx   # 3D scene
│   │   ├── MetricsPanel.jsx          # Metrics dashboard
│   │   └── ControlPanel.jsx          # Control interface
│   ├── hooks/          # Custom React hooks
│   │   └── useWebSocket.js           # WebSocket hook
│   ├── store/          # State management
│   │   └── simulationStore.js        # Zustand store
│   ├── App.jsx         # Main app component
│   ├── main.jsx        # Entry point
│   └── index.css       # Global styles
├── index.html          # HTML template
├── package.json        # Dependencies
├── vite.config.js      # Vite configuration
├── tailwind.config.js  # Tailwind configuration
└── postcss.config.js   # PostCSS configuration
```

## 🎮 Usage

### Starting the Application

1. **Start Backend Server**
   ```bash
   cd ..
   python main.py
   ```

2. **Start Frontend Development Server**
   ```bash
   cd frontend
   npm run dev
   ```

3. **Open in Browser**
   - Navigate to `http://localhost:3000`
   - The app will automatically connect to the WebSocket

### Interacting with the Simulation

#### Control Panel
- **Start/Stop** - Control simulation execution
- **Config** - Adjust simulation parameters
  - Number of attackers
  - Number of legitimate users
  - Number of defenders
  - Server capacity
- **Reset** - Reset the simulation

#### 3D Visualization
- **Rotate** - Click and drag to rotate view
- **Zoom** - Scroll to zoom in/out
- **Pan** - Right-click and drag to pan

#### Legend
- 🔴 **Red Spheres** - Attackers
- 🔵 **Blue Spheres** - Legitimate Users
- 🟣 **Purple Spheres** - Defenders
- 💎 **Octahedron** - Server (color indicates health)
- ✨ **Particles** - Network traffic

## 📊 Metrics Explained

### Server Health
- **100%** - Perfect condition (green)
- **70-100%** - Good condition (green)
- **40-70%** - Warning (yellow)
- **0-40%** - Critical (red)

### Server Load
- **0-50%** - Normal (green)
- **50-80%** - Elevated (yellow)
- **80-100%** - Overload (red)

### Attack Metrics
- **Attacks Blocked** - Successfully defended attacks
- **Attacks Successful** - Attacks that got through
- **False Positives** - Legitimate traffic incorrectly blocked

### Detection Time
- Time taken to detect and respond to attacks
- Lower is better
- **< 2s** - Excellent (green)
- **2-5s** - Good (yellow)
- **> 5s** - Needs improvement (red)

## 🔄 WebSocket Message Format

### Receiving Messages from Backend

```javascript
{
  "type": "update",
  "status": {
    "step": 123,
    "server_load": 0.65,
    "active_attackers": 10,
    "active_legitimate": 50,
    "active_defenders": 5,
    "blocked_traffic": 45,
    "legit_traffic_served": 150,
    "total_requests": 200
  },
  "metrics": {
    "detection_time": 2.5,
    "attacks_successful": 5,
    "false_positives": 2
  }
}
```

### Sending Messages to Backend

```javascript
{
  "action": "start",
  "config": {
    "attackers": 10,
    "legitimate": 50,
    "defenders": 5
  }
}
```

## 🎨 Customization

### Changing Colors

Edit `tailwind.config.js`:
```javascript
theme: {
  extend: {
    colors: {
      primary: '#3b82f6',    // Blue
      secondary: '#8b5cf6',  // Purple
      success: '#10b981',    // Green
      warning: '#f59e0b',    // Yellow
      danger: '#ef4444',     // Red
    }
  }
}
```

### Modifying 3D Scene

Edit `src/components/NetworkVisualization.jsx`:
- Change agent positions
- Adjust particle counts
- Modify lighting
- Update camera settings

### Customizing Charts

Edit `src/components/MetricsPanel.jsx`:
- Add new chart types
- Modify chart colors
- Adjust chart data ranges
- Add custom tooltips

## 🐛 Troubleshooting

### WebSocket Connection Issues

**Problem**: WebSocket fails to connect

**Solutions**:
1. Ensure backend is running on port 8000
2. Check firewall settings
3. Verify proxy configuration in `vite.config.js`
4. Check browser console for errors

### 3D Rendering Issues

**Problem**: 3D scene not rendering

**Solutions**:
1. Ensure WebGL is enabled in browser
2. Update graphics drivers
3. Try a different browser (Chrome/Firefox recommended)
4. Check for Three.js errors in console

### Performance Issues

**Problem**: Slow rendering or lag

**Solutions**:
1. Reduce particle count in NetworkVisualization
2. Decrease agent counts in configuration
3. Lower chart history length
4. Close other resource-intensive applications

## 📝 Development

### Adding New Components

1. Create component file in `src/components/`
2. Import and use in `App.jsx`
3. Connect to Zustand store if needed

### Adding New Metrics

1. Update `simulationStore.js` state
2. Modify `updateSimulationData` function
3. Add chart/display in `MetricsPanel.jsx`

### Styling Guidelines

- Use Tailwind CSS utility classes
- Follow existing color scheme
- Maintain responsive design
- Keep dark theme consistent

## 🚀 Production Build

```bash
# Build for production
npm run build

# Output in dist/ directory
# Serve with any static file server
npm run preview
```

### Deployment Options

- **Netlify** - `netlify deploy --prod`
- **Vercel** - `vercel --prod`
- **GitHub Pages** - Push `dist/` to gh-pages branch
- **Docker** - Serve with nginx

## 📄 License

See main project LICENSE file.

## 🤝 Contributing

See main project CONTRIBUTING.md for guidelines.

## 📞 Support

For issues or questions:
- Check documentation
- Review example code
- Open an issue on GitHub

---

**Happy Visualizing! 🎉**

