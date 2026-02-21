import { useEffect } from 'react'
import useWebSocket from '../hooks/useWebSocket'

/**
 * WebSocket Status Component
 *
 * Displays real-time WebSocket connection status and statistics
 */
export default function WebSocketStatus() {
  const {
    connectionStatus,
    isConnected,
    isConnecting,
    messageCount,
    reconnectAttempts,
    lastMessage,
    reconnect,
    sendMessage
  } = useWebSocket()

  // Send test ping when connected
  const handlePing = () => {
    const success = sendMessage({
      type: 'ping',
      timestamp: Date.now()
    })

    if (!success) {
      console.warn('Failed to send ping - not connected')
    }
  }

  // Auto-ping on connection
  useEffect(() => {
    if (isConnected) {
      console.log('WebSocket connected - sending hello')
      sendMessage({
        type: 'hello',
        client: 'react-frontend',
        timestamp: Date.now()
      })
    }
  }, [isConnected, sendMessage])

  // Log message updates
  useEffect(() => {
    if (lastMessage) {
      console.log('Received message:', lastMessage.type, lastMessage)
    }
  }, [lastMessage])

  // Status indicator color
  const getStatusColor = () => {
    switch (connectionStatus) {
      case 'connected': return 'bg-green-500'
      case 'connecting': return 'bg-yellow-500 animate-pulse'
      case 'disconnected': return 'bg-gray-500'
      case 'error': return 'bg-red-500'
      case 'failed': return 'bg-red-700'
      default: return 'bg-gray-500'
    }
  }

  const getStatusText = () => {
    switch (connectionStatus) {
      case 'connected': return 'Connected'
      case 'connecting': return 'Connecting...'
      case 'disconnected': return 'Disconnected'
      case 'error': return 'Connection Error'
      case 'failed': return 'Connection Failed'
      default: return 'Unknown'
    }
  }

  return (
    <div className="bg-gray-800 rounded-lg p-4 space-y-4">
      {/* Status Header */}
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold text-white">WebSocket Status</h3>
        <div className="flex items-center space-x-2">
          <div className={`w-3 h-3 rounded-full ${getStatusColor()}`} />
          <span className="text-sm text-gray-300">{getStatusText()}</span>
        </div>
      </div>

      {/* Statistics Grid */}
      <div className="grid grid-cols-2 gap-3">
        <StatCard
          label="Messages Received"
          value={messageCount}
          icon="📨"
        />
        <StatCard
          label="Reconnect Attempts"
          value={reconnectAttempts}
          icon="🔄"
          color={reconnectAttempts > 0 ? 'text-yellow-400' : 'text-gray-400'}
        />
      </div>

      {/* Last Message Preview */}
      {lastMessage && (
        <div className="bg-gray-900 rounded p-3">
          <div className="text-xs font-semibold text-gray-400 mb-1">
            Last Message
          </div>
          <div className="text-xs font-mono text-green-400 overflow-x-auto">
            {lastMessage.type}: {JSON.stringify(lastMessage).substring(0, 100)}...
          </div>
        </div>
      )}

      {/* Action Buttons */}
      <div className="flex space-x-2">
        {isConnected ? (
          <button
            onClick={handlePing}
            className="flex-1 px-3 py-2 bg-blue-600 hover:bg-blue-500 rounded text-sm font-medium transition-colors"
          >
            Send Ping
          </button>
        ) : (
          <button
            onClick={reconnect}
            disabled={isConnecting}
            className="flex-1 px-3 py-2 bg-green-600 hover:bg-green-500 disabled:bg-gray-600 disabled:cursor-not-allowed rounded text-sm font-medium transition-colors"
          >
            {isConnecting ? 'Connecting...' : 'Reconnect'}
          </button>
        )}
      </div>

      {/* Connection Info */}
      <div className="text-xs text-gray-400 space-y-1 pt-2 border-t border-gray-700">
        <div className="flex justify-between">
          <span>Endpoint:</span>
          <span className="font-mono">ws://localhost:8000/ws</span>
        </div>
        <div className="flex justify-between">
          <span>Auto-reconnect:</span>
          <span className="text-green-400">✓ Enabled</span>
        </div>
        <div className="flex justify-between">
          <span>Max attempts:</span>
          <span>10</span>
        </div>
      </div>

      {/* Failed State Help */}
      {connectionStatus === 'failed' && (
        <div className="bg-red-900 bg-opacity-20 border border-red-700 rounded p-3">
          <div className="text-sm font-semibold text-red-400 mb-1">
            Connection Failed
          </div>
          <div className="text-xs text-red-300">
            Max reconnection attempts reached. Please check:
            <ul className="list-disc list-inside mt-1 space-y-1">
              <li>Backend server is running on port 8000</li>
              <li>WebSocket endpoint is accessible</li>
              <li>Network connection is stable</li>
            </ul>
          </div>
          <button
            onClick={reconnect}
            className="mt-2 px-3 py-1 bg-red-600 hover:bg-red-500 rounded text-xs font-medium transition-colors"
          >
            Try Again
          </button>
        </div>
      )}
    </div>
  )
}

// Stat Card Component
function StatCard({ label, value, icon, color = 'text-white' }) {
  return (
    <div className="bg-gray-900 rounded p-3">
      <div className="text-xs text-gray-400 mb-1">{label}</div>
      <div className={`text-2xl font-bold ${color} flex items-center space-x-2`}>
        <span>{icon}</span>
        <span>{value}</span>
      </div>
    </div>
  )
}

