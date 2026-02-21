import { useState, useEffect } from 'react'
import NetworkVisualization from './components/NetworkVisualization'
import MetricsPanel from './components/MetricsPanel'
import ControlPanel from './components/ControlPanel'
import DefenseToggle from './components/DefenseToggle'
import useWebSocket from './hooks/useWebSocket'
import useSimulationStore from './store/simulationStore'

function App() {
  const { simulationData, normalMetrics, swarmMetrics, resetMetrics } = useSimulationStore()
  const { connect, disconnect, connectionStatus } = useWebSocket()
  const [isRunning, setIsRunning] = useState(false)
  const [defenseMode, setDefenseMode] = useState('normal')
  const [isSwitching, setIsSwitching] = useState(false)

  useEffect(() => {
    // Connect to WebSocket on mount
    connect()

    return () => {
      disconnect()
    }
  }, [connect, disconnect])

  const handleStart = async () => {
    try {
      const response = await fetch('/simulation/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ defense_mode: defenseMode })
      })

      if (response.ok) {
        setIsRunning(true)
      }
    } catch (error) {
      console.error('Failed to start simulation:', error)
    }
  }

  const handleStop = async () => {
    try {
      const response = await fetch('/simulation/stop', {
        method: 'POST'
      })

      if (response.ok) {
        setIsRunning(false)
      }
    } catch (error) {
      console.error('Failed to stop simulation:', error)
    }
  }

  const handleDefenseModeChange = async (mode) => {
    if (mode === defenseMode || isSwitching) return

    setIsSwitching(true)
    setDefenseMode(mode)
    resetMetrics()

    try {
      if (isRunning) {
        await fetch('/simulation/stop', { method: 'POST' })
      }

      const response = await fetch('/simulation/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ defense_mode: mode })
      })

      setIsRunning(response.ok)
    } catch (error) {
      console.error('Failed to switch defense mode:', error)
    } finally {
      setIsSwitching(false)
    }
  }

  const activeMetrics = defenseMode === 'normal' ? normalMetrics : swarmMetrics

  return (
    <div className="w-full h-full bg-gray-900 text-white flex flex-col">
      {/* Header */}
      <header className="bg-gray-800 border-b border-gray-700 px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
              DDoS Defense Visualizer
            </h1>
            <div className="flex items-center space-x-2">
              <div className={`w-2 h-2 rounded-full ${
                connectionStatus === 'connected' ? 'bg-green-500' : 
                connectionStatus === 'connecting' ? 'bg-yellow-500' : 
                'bg-red-500'
              } animate-pulse`} />
              <span className="text-sm text-gray-400">
                {connectionStatus}
              </span>
            </div>
          </div>

          <div className="flex items-center space-x-4">
            <DefenseToggle
              value={defenseMode}
              onChange={handleDefenseModeChange}
              disabled={isSwitching}
            />
            <ControlPanel
              isRunning={isRunning}
              onStart={handleStart}
              onStop={handleStop}
              disabled={isSwitching}
            />
          </div>
        </div>
      </header>

      {/* Main Content - Single Scene */}
      <main className="flex-1 flex overflow-hidden">
        <div className="flex-1 flex flex-col">
          <div className="bg-gray-800 px-4 py-2 border-b border-gray-700">
            <h2 className={`text-lg font-semibold ${
              defenseMode === 'normal' ? 'text-green-400' : 'text-blue-400'
            }`}>
              {defenseMode === 'normal' ? 'Normal Defense' : 'Swarm RL Defense'}
            </h2>
            <p className="text-xs text-gray-400">
              {defenseMode === 'normal'
                ? 'Traditional rule-based defense'
                : 'Reinforcement learning swarm defense'}
            </p>
          </div>

          <div className="flex-1 relative">
            <NetworkVisualization
              data={simulationData}
            />
          </div>

          <MetricsPanel
            metrics={activeMetrics}
            type={defenseMode}
          />
        </div>
      </main>

      {/* Footer Stats */}
      <footer className="bg-gray-800 border-t border-gray-700 px-6 py-2">
        <div className="flex items-center justify-between text-xs text-gray-400">
          <div>
            Simulation Step: <span className="text-white font-mono">{simulationData?.step || 0}</span>
          </div>
          <div>
            Active Agents: <span className="text-white font-mono">
              {(simulationData?.active_attackers || 0) +
               (simulationData?.active_legitimate || 0) +
               (simulationData?.active_defenders || 0)}
            </span>
          </div>
          <div>
            Server Load: <span className="text-white font-mono">
              {((simulationData?.server_load || 0) * 100).toFixed(1)}%
            </span>
          </div>
        </div>
      </footer>
    </div>
  )
}

export default App
