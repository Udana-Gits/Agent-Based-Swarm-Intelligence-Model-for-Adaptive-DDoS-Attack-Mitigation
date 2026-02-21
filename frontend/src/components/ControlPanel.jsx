import { useState } from 'react'

export default function ControlPanel({ isRunning, onStart, onStop, disabled = false }) {
  const [config, setConfig] = useState({
    attackers: 10,
    legitimate: 50,
    defenders: 5,
    serverCapacity: 1000
  })

  const [showConfig, setShowConfig] = useState(false)

  return (
    <div className="flex items-center space-x-3">
      {/* Configuration Button */}
      <button
        onClick={() => setShowConfig(!showConfig)}
        className="px-3 py-2 bg-gray-700 hover:bg-gray-600 rounded-lg text-sm font-medium transition-colors"
      >
        ⚙️ Config
      </button>

      {/* Start/Stop Button */}
      {!isRunning ? (
        <button
          onClick={onStart}
          disabled={disabled}
          className={`px-6 py-2 rounded-lg font-medium transition-colors flex items-center space-x-2 ${
            disabled ? 'bg-gray-600 cursor-not-allowed' : 'bg-green-600 hover:bg-green-500'
          }`}
        >
          <span>▶</span>
          <span>Start Simulation</span>
        </button>
      ) : (
        <button
          onClick={onStop}
          disabled={disabled}
          className={`px-6 py-2 rounded-lg font-medium transition-colors flex items-center space-x-2 ${
            disabled ? 'bg-gray-600 cursor-not-allowed' : 'bg-red-600 hover:bg-red-500'
          }`}
        >
          <span>⏹</span>
          <span>Stop Simulation</span>
        </button>
      )}

      {/* Reset Button */}
      <button
        onClick={() => window.location.reload()}
        disabled={isRunning || disabled}
        className={`px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
          isRunning || disabled ? 'bg-gray-600 cursor-not-allowed' : 'bg-gray-700 hover:bg-gray-600'
        }`}
      >
        🔄 Reset
      </button>

      {/* Configuration Modal */}
      {showConfig && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-gray-800 rounded-lg p-6 max-w-md w-full mx-4">
            <div className="flex justify-between items-center mb-4">
              <h3 className="text-lg font-semibold">Simulation Configuration</h3>
              <button
                onClick={() => setShowConfig(false)}
                className="text-gray-400 hover:text-white"
              >
                ✕
              </button>
            </div>

            <div className="space-y-4">
              <ConfigSlider
                label="Initial Attackers"
                value={config.attackers}
                onChange={(v) => setConfig({ ...config, attackers: v })}
                min={1}
                max={50}
              />

              <ConfigSlider
                label="Initial Legitimate Users"
                value={config.legitimate}
                onChange={(v) => setConfig({ ...config, legitimate: v })}
                min={10}
                max={100}
              />

              <ConfigSlider
                label="Initial Defenders"
                value={config.defenders}
                onChange={(v) => setConfig({ ...config, defenders: v })}
                min={1}
                max={20}
              />

              <ConfigSlider
                label="Server Capacity"
                value={config.serverCapacity}
                onChange={(v) => setConfig({ ...config, serverCapacity: v })}
                min={500}
                max={2000}
                step={100}
              />
            </div>

            <div className="mt-6 flex justify-end space-x-3">
              <button
                onClick={() => setShowConfig(false)}
                className="px-4 py-2 bg-gray-700 hover:bg-gray-600 rounded-lg transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={() => {
                  // Save config logic here
                  setShowConfig(false)
                }}
                className="px-4 py-2 bg-blue-600 hover:bg-blue-500 rounded-lg transition-colors"
              >
                Apply
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

function ConfigSlider({ label, value, onChange, min, max, step = 1 }) {
  return (
    <div>
      <div className="flex justify-between items-center mb-2">
        <label className="text-sm text-gray-300">{label}</label>
        <span className="text-sm font-mono text-blue-400">{value}</span>
      </div>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(parseInt(e.target.value))}
        className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-blue-500"
      />
      <div className="flex justify-between text-xs text-gray-500 mt-1">
        <span>{min}</span>
        <span>{max}</span>
      </div>
    </div>
  )
}
