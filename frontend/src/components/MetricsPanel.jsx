import { LineChart, Line, AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts'
import useSimulationStore from '../store/simulationStore'

export default function MetricsPanel({ metrics, type }) {
  const { metricsHistory } = useSimulationStore()
  const history = type === 'normal' ? metricsHistory.normal : metricsHistory.swarm

  const colorScheme = type === 'normal'
    ? { primary: '#3b82f6', secondary: '#60a5fa', accent: '#93c5fd' }
    : { primary: '#8b5cf6', secondary: '#a78bfa', accent: '#c4b5fd' }

  // Prepare chart data
  const chartData = history.map((m, i) => ({
    step: i,
    health: m.serverHealth,
    load: m.serverLoad * 100,
    blocked: m.attacksBlocked,
    successful: m.attacksSuccessful
  }))

  return (
    <div className="bg-gray-800 p-4 space-y-4 overflow-y-auto" style={{ maxHeight: '300px' }}>
      {/* Key Metrics Grid */}
      <div className="grid grid-cols-4 gap-2">
        <MetricCard
          label="Server Health"
          value={`${metrics.serverHealth.toFixed(1)}%`}
          color={metrics.serverHealth > 70 ? 'green' : metrics.serverHealth > 40 ? 'yellow' : 'red'}
        />
        <MetricCard
          label="Server Load"
          value={`${(metrics.serverLoad * 100).toFixed(1)}%`}
          color={metrics.serverLoad < 0.5 ? 'green' : metrics.serverLoad < 0.8 ? 'yellow' : 'red'}
        />
        <MetricCard
          label="Uptime"
          value={`${metrics.uptime.toFixed(1)}%`}
          color={metrics.uptime > 95 ? 'green' : metrics.uptime > 80 ? 'yellow' : 'red'}
        />
        <MetricCard
          label="Detection Time"
          value={`${metrics.detectionTime.toFixed(1)}s`}
          color={metrics.detectionTime < 2 ? 'green' : metrics.detectionTime < 5 ? 'yellow' : 'red'}
        />
      </div>

      {/* Attack Metrics */}
      <div className="grid grid-cols-3 gap-2">
        <MetricCard
          label="Attacks Blocked"
          value={metrics.attacksBlocked}
          color="green"
          size="sm"
        />
        <MetricCard
          label="Attacks Successful"
          value={metrics.attacksSuccessful}
          color="red"
          size="sm"
        />
        <MetricCard
          label="False Positives"
          value={metrics.falsePositives}
          color="yellow"
          size="sm"
        />
      </div>

      {/* Server Health Chart */}
      {chartData.length > 1 && (
        <div className="bg-gray-900 rounded-lg p-3">
          <div className="text-xs font-semibold mb-2 text-gray-300">Server Health Over Time</div>
          <ResponsiveContainer width="100%" height={100}>
            <AreaChart data={chartData}>
              <defs>
                <linearGradient id={`colorHealth-${type}`} x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={colorScheme.primary} stopOpacity={0.8}/>
                  <stop offset="95%" stopColor={colorScheme.primary} stopOpacity={0}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis
                dataKey="step"
                stroke="#9ca3af"
                tick={{ fontSize: 10 }}
                tickLine={false}
              />
              <YAxis
                stroke="#9ca3af"
                tick={{ fontSize: 10 }}
                tickLine={false}
                domain={[0, 100]}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1f2937',
                  border: '1px solid #374151',
                  borderRadius: '0.5rem',
                  fontSize: '12px'
                }}
              />
              <Area
                type="monotone"
                dataKey="health"
                stroke={colorScheme.primary}
                fillOpacity={1}
                fill={`url(#colorHealth-${type})`}
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Attack Statistics Chart */}
      {chartData.length > 1 && (
        <div className="bg-gray-900 rounded-lg p-3">
          <div className="text-xs font-semibold mb-2 text-gray-300">Attack Statistics</div>
          <ResponsiveContainer width="100%" height={100}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis
                dataKey="step"
                stroke="#9ca3af"
                tick={{ fontSize: 10 }}
                tickLine={false}
              />
              <YAxis
                stroke="#9ca3af"
                tick={{ fontSize: 10 }}
                tickLine={false}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1f2937',
                  border: '1px solid #374151',
                  borderRadius: '0.5rem',
                  fontSize: '12px'
                }}
              />
              <Legend
                wrapperStyle={{ fontSize: '10px' }}
                iconSize={8}
              />
              <Line
                type="monotone"
                dataKey="blocked"
                stroke="#10b981"
                strokeWidth={2}
                dot={false}
                name="Blocked"
              />
              <Line
                type="monotone"
                dataKey="successful"
                stroke="#ef4444"
                strokeWidth={2}
                dot={false}
                name="Successful"
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  )
}

// Metric Card Component
function MetricCard({ label, value, color, size = 'md' }) {
  const colorClasses = {
    green: 'text-green-400 border-green-500',
    yellow: 'text-yellow-400 border-yellow-500',
    red: 'text-red-400 border-red-500',
    blue: 'text-blue-400 border-blue-500',
    purple: 'text-purple-400 border-purple-500'
  }

  const sizeClasses = {
    sm: 'p-2',
    md: 'p-3'
  }

  const textSizeClasses = {
    sm: 'text-lg',
    md: 'text-2xl'
  }

  return (
    <div className={`bg-gray-900 rounded-lg ${sizeClasses[size]} border-l-4 ${colorClasses[color]}`}>
      <div className="text-xs text-gray-400 mb-1">{label}</div>
      <div className={`${textSizeClasses[size]} font-bold ${colorClasses[color].split(' ')[0]}`}>
        {value}
      </div>
    </div>
  )
}

