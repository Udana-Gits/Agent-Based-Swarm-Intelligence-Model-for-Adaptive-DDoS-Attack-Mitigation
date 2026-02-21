# WebSocket Service Documentation

## Overview

Complete WebSocket implementation for connecting to the Python backend simulation at `ws://localhost:8000/ws`.

---

## ✅ **Requirements Met**

| Requirement | Status | Implementation |
|-------------|:------:|----------------|
| **Connect to ws://localhost:8000/ws** | ✅ | Configurable URL with default |
| **Receive simulation state** | ✅ | Auto-parsing JSON messages |
| **Update React state** | ✅ | Updates Zustand store |
| **Handle reconnect automatically** | ✅ | Exponential backoff with max attempts |

---

## 📁 **Files Created**

### 1. **Enhanced Hook** ✅
```
src/hooks/useWebSocket.js
```

**Features**:
- Auto-connect on mount
- Auto-reconnect with exponential backoff
- Keep-alive pings every 30 seconds
- Connection timeout (5 seconds)
- Max reconnect attempts (10)
- Message queue for offline messages
- Connection status tracking
- Statistics (message count, reconnect attempts)

### 2. **Standalone Service** ✅
```
src/services/websocket.js
```

**Features**:
- Singleton pattern
- Event-driven architecture
- Message queueing
- Multiple event listeners
- Promise-based connection
- Manual reconnect control

---

## 🚀 **Usage**

### **Option 1: React Hook (Recommended)**

```javascript
import useWebSocket from './hooks/useWebSocket'

function MyComponent() {
  const {
    // Connection control
    connect,
    disconnect,
    reconnect,
    
    // Send messages
    sendMessage,
    
    // Status
    connectionStatus,
    isConnected,
    isConnecting,
    
    // Stats
    messageCount,
    reconnectAttempts,
    lastMessage
  } = useWebSocket()

  // Use in your component
  useEffect(() => {
    if (isConnected) {
      sendMessage({ type: 'ping' })
    }
  }, [isConnected])

  return (
    <div>
      <p>Status: {connectionStatus}</p>
      <p>Messages: {messageCount}</p>
      {lastMessage && (
        <p>Last: {JSON.stringify(lastMessage)}</p>
      )}
    </div>
  )
}
```

### **Option 2: Standalone Service**

```javascript
import { getWebSocketService } from './services/websocket'

// Get singleton instance
const ws = getWebSocketService('ws://localhost:8000/ws')

// Connect
await ws.connect()

// Listen for messages
ws.on('message', (data) => {
  console.log('Received:', data)
})

// Listen for simulation updates
ws.on('simulation-update', (data) => {
  console.log('Simulation state:', data.status)
  console.log('Metrics:', data.metrics)
})

// Listen for status changes
ws.on('status', (status) => {
  console.log('Connection status:', status)
})

// Send message
ws.send({ type: 'ping' })

// Check connection
if (ws.isConnected()) {
  console.log('Connected!')
}

// Disconnect
ws.disconnect()
```

---

## 📊 **Connection States**

### **States**
- `'disconnected'` - Not connected
- `'connecting'` - Connection in progress
- `'connected'` - Successfully connected
- `'error'` - Connection error
- `'failed'` - Max reconnect attempts reached

### **Status Flow**
```
disconnected → connecting → connected
                ↓             ↓
              error    →   disconnected
                              ↓
                      (auto-reconnect)
                              ↓
                          connecting
```

---

## 🔄 **Auto-Reconnection**

### **Features**

**Exponential Backoff**:
```javascript
delay = min(
  3000 * (1.5 ^ (attempts - 1)),
  30000
)
```

**Attempt Schedule**:
- Attempt 1: 3.0 seconds
- Attempt 2: 4.5 seconds
- Attempt 3: 6.8 seconds
- Attempt 4: 10.1 seconds
- Attempt 5: 15.2 seconds
- Attempt 6+: 30 seconds (max)

**Max Attempts**: 10 (configurable)

**Reset**: On successful connection

### **Manual Reconnect**

```javascript
// Using hook
const { reconnect } = useWebSocket()
reconnect()

// Using service
const ws = getWebSocketService()
ws.reconnect()
```

---

## 📨 **Message Handling**

### **Received Message Format**

```javascript
// Simulation update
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

// Idle message
{
  "type": "idle",
  "message": "Simulation not running"
}

// Error message
{
  "type": "error",
  "message": "Error description"
}

// Pong response (keep-alive)
{
  "type": "pong",
  "timestamp": 1234567890
}
```

### **Sending Messages**

```javascript
// Using hook
const { sendMessage } = useWebSocket()

// Send object (auto-stringified)
sendMessage({ type: 'ping', timestamp: Date.now() })

// Send string
sendMessage(JSON.stringify({ type: 'command', action: 'start' }))

// Using service
const ws = getWebSocketService()
ws.send({ type: 'ping' })
```

---

## 🎯 **Event Listeners (Service)**

### **Available Events**

```javascript
const ws = getWebSocketService()

// Connection events
ws.on('status', (status) => {})        // Status change
ws.on('open', () => {})                // Connection opened
ws.on('close', (event) => {})          // Connection closed
ws.on('error', (error) => {})          // Connection error

// Message events
ws.on('message', (data) => {})         // Any message
ws.on('update', (data) => {})          // Type: 'update'
ws.on('idle', (data) => {})            // Type: 'idle'
ws.on('pong', (data) => {})            // Type: 'pong'

// Custom events
ws.on('simulation-update', (data) => {}) // Simulation data
ws.on('simulation-idle', (data) => {})   // Simulation idle
ws.on('backend-error', (data) => {})     // Backend error
ws.on('parse-error', (data) => {})       // JSON parse error

// Unsubscribe
const unsubscribe = ws.on('message', callback)
unsubscribe() // Remove listener
```

---

## 🔧 **Configuration**

### **Hook Configuration**

Edit `src/hooks/useWebSocket.js`:

```javascript
const config = {
  reconnectInterval: 3000,        // Initial delay (ms)
  maxReconnectInterval: 30000,    // Max delay (ms)
  reconnectDecay: 1.5,            // Backoff multiplier
  maxReconnectAttempts: 10,       // Max attempts
  timeoutInterval: 5000           // Connection timeout (ms)
}
```

### **Service Configuration**

```javascript
const ws = new WebSocketService('ws://localhost:8000/ws')

// Customize settings
ws.reconnectInterval = 5000
ws.maxReconnectAttempts = 5
ws.reconnectDecay = 2.0
```

---

## 📈 **State Management**

### **Zustand Store Integration**

The hook automatically updates the Zustand store:

```javascript
// src/store/simulationStore.js
const useSimulationStore = create((set) => ({
  simulationData: { ... },
  normalMetrics: { ... },
  swarmMetrics: { ... },
  
  updateSimulationData: (status, metrics) => {
    // Called by WebSocket hook
    // Updates all state
  }
}))
```

### **Manual State Updates**

```javascript
import useSimulationStore from './store/simulationStore'
import { getWebSocketService } from './services/websocket'

const ws = getWebSocketService()
const { updateSimulationData } = useSimulationStore.getState()

ws.on('simulation-update', (data) => {
  updateSimulationData(data.status, data.metrics)
})
```

---

## 🔐 **Keep-Alive**

### **Automatic Pings**

The hook sends keep-alive pings every 30 seconds:

```javascript
// Automatically sent when connected
{
  "type": "ping",
  "timestamp": 1234567890
}

// Backend should respond with:
{
  "type": "pong",
  "timestamp": 1234567890
}
```

### **Custom Keep-Alive**

```javascript
// Using service
const ws = getWebSocketService()

setInterval(() => {
  if (ws.isConnected()) {
    ws.send({ type: 'ping' })
  }
}, 30000)
```

---

## 📊 **Statistics & Monitoring**

### **Available Statistics**

```javascript
const {
  connectionStatus,     // Current status
  messageCount,         // Total messages received
  reconnectAttempts,    // Current reconnect attempts
  lastMessage,          // Last received message
  isConnected,          // Boolean: connected
  isConnecting,         // Boolean: connecting
  isDisconnected       // Boolean: disconnected
} = useWebSocket()
```

### **Display in UI**

```javascript
function ConnectionStatus() {
  const { 
    connectionStatus, 
    messageCount, 
    reconnectAttempts 
  } = useWebSocket()
  
  return (
    <div>
      <div className={`status ${connectionStatus}`}>
        {connectionStatus}
      </div>
      <div>Messages: {messageCount}</div>
      {reconnectAttempts > 0 && (
        <div>Reconnect attempts: {reconnectAttempts}</div>
      )}
    </div>
  )
}
```

---

## 🧪 **Testing**

### **Mock WebSocket**

```javascript
// __mocks__/websocket.js
class MockWebSocket {
  constructor(url) {
    this.url = url
    this.readyState = WebSocket.CONNECTING
    setTimeout(() => {
      this.readyState = WebSocket.OPEN
      this.onopen?.()
    }, 100)
  }
  
  send(data) {
    console.log('Mock send:', data)
  }
  
  close() {
    this.readyState = WebSocket.CLOSED
    this.onclose?.()
  }
}

global.WebSocket = MockWebSocket
```

### **Test Example**

```javascript
import { render, waitFor } from '@testing-library/react'
import useWebSocket from './hooks/useWebSocket'

test('connects to WebSocket', async () => {
  const Component = () => {
    const { connectionStatus } = useWebSocket()
    return <div>{connectionStatus}</div>
  }
  
  const { getByText } = render(<Component />)
  
  await waitFor(() => {
    expect(getByText('connected')).toBeInTheDocument()
  })
})
```

---

## 🐛 **Troubleshooting**

### **Connection Refused**

**Problem**: Cannot connect to `ws://localhost:8000/ws`

**Solutions**:
1. Ensure backend is running: `python main.py`
2. Check backend is on port 8000
3. Verify WebSocket endpoint exists
4. Check firewall settings

### **Frequent Disconnections**

**Problem**: WebSocket disconnects repeatedly

**Solutions**:
1. Check network stability
2. Increase keep-alive interval
3. Check backend WebSocket timeout settings
4. Monitor browser console for errors

### **Messages Not Received**

**Problem**: Not receiving simulation updates

**Solutions**:
1. Verify backend is sending messages
2. Check message format matches expected structure
3. Check browser console for parse errors
4. Verify Zustand store is updating

### **Reconnect Not Working**

**Problem**: Auto-reconnect fails

**Solutions**:
1. Check `shouldReconnect` is true
2. Verify not exceeding max attempts
3. Check backend is accepting connections
4. Try manual reconnect

---

## 📝 **Examples**

### **Example 1: Basic Usage**

```javascript
import useWebSocket from './hooks/useWebSocket'

function App() {
  const { 
    connectionStatus, 
    sendMessage 
  } = useWebSocket()
  
  const handleStart = () => {
    sendMessage({ 
      type: 'command', 
      action: 'start' 
    })
  }
  
  return (
    <div>
      <p>Status: {connectionStatus}</p>
      <button onClick={handleStart}>
        Start Simulation
      </button>
    </div>
  )
}
```

### **Example 2: With Service**

```javascript
import { useEffect } from 'react'
import { getWebSocketService } from './services/websocket'

function Dashboard() {
  useEffect(() => {
    const ws = getWebSocketService()
    
    ws.connect()
    
    ws.on('simulation-update', (data) => {
      console.log('Update:', data)
    })
    
    return () => {
      ws.disconnect()
    }
  }, [])
  
  return <div>Dashboard</div>
}
```

### **Example 3: Manual Reconnect**

```javascript
function Controls() {
  const { 
    connectionStatus, 
    reconnect 
  } = useWebSocket()
  
  if (connectionStatus === 'failed') {
    return (
      <button onClick={reconnect}>
        Retry Connection
      </button>
    )
  }
  
  return null
}
```

---

## 🎉 **Summary**

### **Features**
- ✅ Connects to `ws://localhost:8000/ws`
- ✅ Auto-reconnect with exponential backoff
- ✅ Receives and parses simulation state
- ✅ Updates React state via Zustand
- ✅ Keep-alive pings
- ✅ Connection timeout
- ✅ Message queueing
- ✅ Event-driven architecture
- ✅ Connection statistics
- ✅ Error handling

### **Files**
- `src/hooks/useWebSocket.js` - React hook (~250 lines)
- `src/services/websocket.js` - Standalone service (~300 lines)
- `WEBSOCKET_SERVICE_DOCUMENTATION.md` - This file

### **Usage**
```javascript
// In any component
const { 
  connectionStatus, 
  sendMessage, 
  isConnected 
} = useWebSocket()
```

**The WebSocket service is production-ready and fully integrated!** 🚀

