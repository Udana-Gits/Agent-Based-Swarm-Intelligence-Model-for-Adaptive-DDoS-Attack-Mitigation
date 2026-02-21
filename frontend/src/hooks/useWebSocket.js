import { useState, useEffect, useCallback, useRef } from 'react'
import useSimulationStore from '../store/simulationStore'

/**
 * WebSocket Service Hook
 *
 * Connects to ws://localhost:8000/ws
 * Receives simulation state updates
 * Automatically reconnects on disconnect
 * Updates React state via Zustand store
 */
const useWebSocket = (url = 'ws://localhost:8000/ws') => {
  const [connectionStatus, setConnectionStatus] = useState('disconnected')
  const [lastMessage, setLastMessage] = useState(null)
  const [messageCount, setMessageCount] = useState(0)
  const [reconnectAttempts, setReconnectAttempts] = useState(0)

  const wsRef = useRef(null)
  const reconnectTimeoutRef = useRef(null)
  const reconnectAttemptsRef = useRef(0)
  const shouldReconnectRef = useRef(true)

  const { updateSimulationData } = useSimulationStore()

  // Configuration
  const config = {
    reconnectInterval: 3000,        // 3 seconds
    maxReconnectInterval: 30000,    // 30 seconds max
    reconnectDecay: 1.5,            // Exponential backoff multiplier
    maxReconnectAttempts: 10,       // Max attempts before giving up
    timeoutInterval: 5000           // Connection timeout
  }

  const connect = useCallback(() => {
    // Don't connect if already connected or connecting
    if (wsRef.current?.readyState === WebSocket.OPEN ||
        wsRef.current?.readyState === WebSocket.CONNECTING) {
      return
    }

    // Check if we've exceeded max reconnect attempts
    if (reconnectAttemptsRef.current >= config.maxReconnectAttempts) {
      console.error('Max reconnection attempts reached')
      setConnectionStatus('failed')
      return
    }

    setConnectionStatus('connecting')
    console.log(`Connecting to WebSocket: ${url}`)

    try {
      const ws = new WebSocket(url)

      // Connection timeout
      const timeout = setTimeout(() => {
        if (ws.readyState !== WebSocket.OPEN) {
          console.warn('WebSocket connection timeout')
          ws.close()
        }
      }, config.timeoutInterval)

      ws.onopen = () => {
        clearTimeout(timeout)
        console.log('✓ WebSocket connected successfully')
        setConnectionStatus('connected')
        setReconnectAttempts(0)
        reconnectAttemptsRef.current = 0

        // Clear any pending reconnect timeout
        if (reconnectTimeoutRef.current) {
          clearTimeout(reconnectTimeoutRef.current)
          reconnectTimeoutRef.current = null
        }

        // Send initial handshake
        ws.send(JSON.stringify({ type: 'hello', client: 'react-frontend' }))
      }

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          setLastMessage(data)
          setMessageCount(prev => prev + 1)

          // Handle different message types
          switch (data.type) {
            case 'update':
              // Update simulation state
              if (data.status && data.metrics) {
                updateSimulationData(data.status, data.metrics)
              }
              break

            case 'idle':
              console.log('Simulation idle:', data.message)
              break

            case 'error':
              console.error('Backend error:', data.message)
              break

            case 'pong':
              // Keep-alive response
              break

            default:
              console.log('Unknown message type:', data.type)
          }
        } catch (error) {
          console.error('Error parsing WebSocket message:', error)
          console.error('Raw message:', event.data)
        }
      }

      ws.onerror = (error) => {
        clearTimeout(timeout)
        console.error('WebSocket error:', error)
        setConnectionStatus('error')
      }

      ws.onclose = (event) => {
        clearTimeout(timeout)
        console.log('WebSocket disconnected:', event.code, event.reason)
        setConnectionStatus('disconnected')
        wsRef.current = null

        // Attempt automatic reconnection if enabled
        if (shouldReconnectRef.current && reconnectAttemptsRef.current < config.maxReconnectAttempts) {
          reconnectAttemptsRef.current += 1
          setReconnectAttempts(reconnectAttemptsRef.current)

          // Calculate backoff delay
          const delay = Math.min(
            config.reconnectInterval * Math.pow(config.reconnectDecay, reconnectAttemptsRef.current - 1),
            config.maxReconnectInterval
          )

          console.log(`Reconnecting in ${(delay / 1000).toFixed(1)}s... (attempt ${reconnectAttemptsRef.current}/${config.maxReconnectAttempts})`)

          reconnectTimeoutRef.current = setTimeout(() => {
            connect()
          }, delay)
        }
      }

      wsRef.current = ws
    } catch (error) {
      console.error('Failed to create WebSocket connection:', error)
      setConnectionStatus('error')
    }
  }, [url, updateSimulationData, config])

  const disconnect = useCallback(() => {
    console.log('Disconnecting WebSocket...')
    shouldReconnectRef.current = false

    // Clear reconnection timeout
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current)
      reconnectTimeoutRef.current = null
    }

    // Close WebSocket
    if (wsRef.current) {
      wsRef.current.close(1000, 'Client disconnect')
      wsRef.current = null
    }

    setConnectionStatus('disconnected')
    setReconnectAttempts(0)
    reconnectAttemptsRef.current = 0
  }, [])

  const sendMessage = useCallback((message) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      try {
        const payload = typeof message === 'string' ? message : JSON.stringify(message)
        wsRef.current.send(payload)
        console.log('Message sent:', message)
        return true
      } catch (error) {
        console.error('Error sending message:', error)
        return false
      }
    } else {
      console.warn('WebSocket is not connected. Current state:',
        wsRef.current ? wsRef.current.readyState : 'null')
      return false
    }
  }, [])

  const reconnect = useCallback(() => {
    console.log('Manual reconnect triggered')
    disconnect()
    shouldReconnectRef.current = true
    reconnectAttemptsRef.current = 0
    setReconnectAttempts(0)
    setTimeout(() => connect(), 100)
  }, [connect, disconnect])

  // Keep-alive ping
  useEffect(() => {
    if (connectionStatus === 'connected') {
      const pingInterval = setInterval(() => {
        sendMessage({ type: 'ping', timestamp: Date.now() })
      }, 30000) // Ping every 30 seconds

      return () => clearInterval(pingInterval)
    }
  }, [connectionStatus, sendMessage])

  // Auto-connect on mount
  useEffect(() => {
    shouldReconnectRef.current = true
    connect()

    // Cleanup on unmount
    return () => {
      shouldReconnectRef.current = false
      disconnect()
    }
  }, [connect, disconnect])

  return {
    // Connection control
    connect,
    disconnect,
    reconnect,

    // Message handling
    sendMessage,
    lastMessage,

    // Status
    connectionStatus,
    isConnected: connectionStatus === 'connected',
    isConnecting: connectionStatus === 'connecting',
    isDisconnected: connectionStatus === 'disconnected',

    // Statistics
    messageCount,
    reconnectAttempts,

    // WebSocket instance (for advanced usage)
    ws: wsRef.current
  }
}

export default useWebSocket


