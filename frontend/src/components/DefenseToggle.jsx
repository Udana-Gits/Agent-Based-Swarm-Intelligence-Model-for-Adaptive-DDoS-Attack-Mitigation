import { useId } from 'react'

export default function DefenseToggle({ value, onChange, disabled = false }) {
  const id = useId()
  const isSwarm = value === 'swarm'

  return (
    <div className={`flex items-center space-x-2 ${disabled ? 'opacity-60' : ''}`}>
      <span className={`text-sm ${!isSwarm ? 'text-green-400' : 'text-gray-400'}`}>
        Normal Defense
      </span>

      <label htmlFor={id} className="relative inline-flex items-center cursor-pointer">
        <input
          id={id}
          type="checkbox"
          className="sr-only"
          checked={isSwarm}
          onChange={(e) => onChange(e.target.checked ? 'swarm' : 'normal')}
          disabled={disabled}
        />
        <div className={`w-12 h-6 rounded-full transition-colors ${
          isSwarm ? 'bg-blue-500' : 'bg-green-500'
        } ${disabled ? 'cursor-not-allowed' : ''}`}>
          <div
            className={`w-5 h-5 bg-white rounded-full shadow transform transition-transform ${
              isSwarm ? 'translate-x-6' : 'translate-x-1'
            }`}
          />
        </div>
      </label>

      <span className={`text-sm ${isSwarm ? 'text-blue-400' : 'text-gray-400'}`}>
        Swarm RL Defense
      </span>
    </div>
  )
}

