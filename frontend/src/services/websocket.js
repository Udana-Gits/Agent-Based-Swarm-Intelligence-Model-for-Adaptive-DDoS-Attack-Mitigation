/**
 * WebSocket Service
 *
 * Standalone WebSocket service for connecting to the backend simulation
 * Can be used independently or with the useWebSocket hook
 */

class WebSocketService {
  constructor(url = 'ws://localhost:8000/ws') {
    this.url = url
    this.ws = null
    this.listeners = new Map()
    this.reconnectAttempts = 0
    this.maxReconnectAttempts = 10
    this.reconnectInterval = 3000
    this.reconnectDecay = 1.5
    this.maxReconnectInterval = 30000
    this.shouldReconnect = true
    this.connectionStatus = 'disconnected'
    this.messageQueue = []
    this.reconnectTimeout = null
  }

  /**
   * Connect to WebSocket server
   */
  connect() {
    if (this.ws?.readyState === WebSocket.OPEN ||
        this.ws?.readyState === WebSocket.CONNECTING) {
      console.warn('WebSocket already connected or connecting')
      return Promise.resolve()
    }

    return new Promise((resolve, reject) => {
      try {
        console.log(`Connecting to ${this.url}...`)
        this.connectionStatus = 'connecting'
        this._emit('status', 'connecting')

        this.ws = new WebSocket(this.url)

        // Connection timeout
        const timeout = setTimeout(() => {
          if (this.ws?.readyState !== WebSocket.OPEN) {
            console.error('Connection timeout')
            this.ws?.close()
            reject(new Error('Connection timeout'))
          }
        }, 5000)

        this.ws.onopen = () => {
          clearTimeout(timeout)
          console.log('✓ WebSocket connected')
          this.connectionStatus = 'connected'
          this.reconnectAttempts = 0
          this._emit('status', 'connected')
          this._emit('open')

          // Send queued messages
          this._flushMessageQueue()

          resolve()
        }

        this.ws.onmessage = (event) => {
          this._handleMessage(event)
        }

        this.ws.onerror = (error) => {
          clearTimeout(timeout)
          console.error('WebSocket error:', error)
          this.connectionStatus = 'error'
          this._emit('status', 'error')
          this._emit('error', error)
          reject(error)
        }

        this.ws.onclose = (event) => {
          clearTimeout(timeout)
          console.log(`WebSocket closed: ${event.code} ${event.reason}`)
          this.connectionStatus = 'disconnected'
          this._emit('status', 'disconnected')
          this._emit('close', event)

          this.ws = null

          // Auto-reconnect
          if (this.shouldReconnect && this.reconnectAttempts < this.maxReconnectAttempts) {
            this._scheduleReconnect()
          }
        }
      } catch (error) {
        console.error('Failed to create WebSocket:', error)
        this.connectionStatus = 'error'
        this._emit('status', 'error')
        reject(error)
      }
    })
  }

  /**
   * Disconnect from WebSocket server
   */
  disconnect() {
    console.log('Disconnecting WebSocket...')
    this.shouldReconnect = false

    if (this.reconnectTimeout) {
      clearTimeout(this.reconnectTimeout)
      this.reconnectTimeout = null
    }

    if (this.ws) {
      this.ws.close(1000, 'Client disconnect')
      this.ws = null
    }

    this.connectionStatus = 'disconnected'
    this._emit('status', 'disconnected')
  }

  /**
   * Send message to server
   */
  send(data) {
    if (this.ws?.readyState === WebSocket.OPEN) {
      try {
        const message = typeof data === 'string' ? data : JSON.stringify(data)
        this.ws.send(message)
        return true
      } catch (error) {
        console.error('Error sending message:', error)
        return false
      }
    } else {
      console.warn('WebSocket not connected. Queueing message...')
      this.messageQueue.push(data)
      return false
    }
  }

  /**
   * Register event listener
   */
  on(event, callback) {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, [])
    }
    this.listeners.get(event).push(callback)

    // Return unsubscribe function
    return () => this.off(event, callback)
  }

  /**
   * Remove event listener
   */
  off(event, callback) {
    const callbacks = this.listeners.get(event)
    if (callbacks) {
      const index = callbacks.indexOf(callback)
      if (index > -1) {
        callbacks.splice(index, 1)
      }
    }
  }

  /**
   * Remove all listeners for an event
   */
  removeAllListeners(event) {
    if (event) {
      this.listeners.delete(event)
    } else {
      this.listeners.clear()
    }
  }

  /**
   * Get connection status
   */
  getStatus() {
    return this.connectionStatus
  }

  /**
   * Check if connected
   */
  isConnected() {
    return this.ws?.readyState === WebSocket.OPEN
  }

  /**
   * Manually trigger reconnect
   */
  reconnect() {
    console.log('Manual reconnect triggered')
    this.disconnect()
    this.shouldReconnect = true
    this.reconnectAttempts = 0
    setTimeout(() => this.connect(), 100)
  }

  // Private methods

  _handleMessage(event) {
    try {
      const data = JSON.parse(event.data)

      // Emit generic message event
      this._emit('message', data)

      // Emit specific event based on message type
      if (data.type) {
        this._emit(data.type, data)
      }

      // Handle specific message types
      switch (data.type) {
        case 'update':
          this._emit('simulation-update', data)
          break
        case 'idle':
          this._emit('simulation-idle', data)
          break
        case 'error':
          console.error('Backend error:', data.message)
          this._emit('backend-error', data)
          break
      }
    } catch (error) {
      console.error('Error parsing message:', error)
      this._emit('parse-error', { error, raw: event.data })
    }
  }

  _emit(event, data) {
    const callbacks = this.listeners.get(event)
    if (callbacks) {
      callbacks.forEach(callback => {
        try {
          callback(data)
        } catch (error) {
          console.error(`Error in ${event} listener:`, error)
        }
      })
    }
  }

  _scheduleReconnect() {
    this.reconnectAttempts++

    // Calculate exponential backoff
    const delay = Math.min(
      this.reconnectInterval * Math.pow(this.reconnectDecay, this.reconnectAttempts - 1),
      this.maxReconnectInterval
    )

    console.log(`Reconnecting in ${(delay / 1000).toFixed(1)}s... (attempt ${this.reconnectAttempts}/${this.maxReconnectAttempts})`)

    this.reconnectTimeout = setTimeout(() => {
      this.connect().catch(error => {
        console.error('Reconnection failed:', error)
      })
    }, delay)
  }

  _flushMessageQueue() {
    if (this.messageQueue.length > 0) {
      console.log(`Sending ${this.messageQueue.length} queued messages`)
      while (this.messageQueue.length > 0) {
        const message = this.messageQueue.shift()
        this.send(message)
      }
    }
  }
}

// Singleton instance
let instance = null

/**
 * Get WebSocket service instance
 */
export function getWebSocketService(url) {
  if (!instance) {
    instance = new WebSocketService(url)
  }
  return instance
}

/**
 * Reset WebSocket service (for testing)
 */
export function resetWebSocketService() {
  if (instance) {
    instance.disconnect()
    instance = null
  }
}

export default WebSocketService

