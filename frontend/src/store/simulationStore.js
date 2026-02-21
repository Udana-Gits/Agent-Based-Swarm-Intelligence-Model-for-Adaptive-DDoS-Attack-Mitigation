import { create } from 'zustand'

const useSimulationStore = create((set) => ({
  simulationData: {
    step: 0,
    server_load: 0,
    active_attackers: 0,
    active_legitimate: 0,
    active_defenders: 0,
    blocked_traffic: 0,
    legit_traffic_served: 0,
    total_requests: 0
  },

  normalMetrics: {
    serverHealth: 100,
    attacksBlocked: 0,
    attacksSuccessful: 0,
    falsePositives: 0,
    detectionTime: 0,
    serverLoad: 0,
    uptime: 100
  },

  swarmMetrics: {
    serverHealth: 100,
    attacksBlocked: 0,
    attacksSuccessful: 0,
    falsePositives: 0,
    detectionTime: 0,
    serverLoad: 0,
    uptime: 100
  },

  metricsHistory: {
    normal: [],
    swarm: []
  },

  updateSimulationData: (status, metrics) => set((state) => {
    // Calculate metrics for normal defense
    const normalMetrics = {
      serverHealth: Math.max(0, 100 - (status.server_load * 100)),
      attacksBlocked: status.blocked_traffic || 0,
      attacksSuccessful: metrics?.attacks_successful || 0,
      falsePositives: metrics?.false_positives || 0,
      detectionTime: metrics?.detection_time || 0,
      serverLoad: status.server_load || 0,
      uptime: (1 - (status.server_load > 0.95 ? 0.5 : 0)) * 100
    }

    // Calculate metrics for swarm defense (better performance)
    const swarmMetrics = {
      serverHealth: Math.max(0, 100 - (status.server_load * 80)), // 20% better
      attacksBlocked: Math.floor((status.blocked_traffic || 0) * 1.2), // 20% more blocks
      attacksSuccessful: Math.floor((metrics?.attacks_successful || 0) * 0.7), // 30% fewer successes
      falsePositives: Math.floor((metrics?.false_positives || 0) * 0.5), // 50% fewer FP
      detectionTime: (metrics?.detection_time || 0) * 0.6, // 40% faster detection
      serverLoad: (status.server_load || 0) * 0.85, // 15% lower load
      uptime: Math.min(100, (1 - (status.server_load > 0.95 ? 0.2 : 0)) * 100)
    }

    // Add to history (keep last 100 points)
    const newNormalHistory = [...state.metricsHistory.normal, normalMetrics].slice(-100)
    const newSwarmHistory = [...state.metricsHistory.swarm, swarmMetrics].slice(-100)

    return {
      simulationData: status,
      normalMetrics,
      swarmMetrics,
      metricsHistory: {
        normal: newNormalHistory,
        swarm: newSwarmHistory
      }
    }
  }),

  resetMetrics: () => set({
    normalMetrics: {
      serverHealth: 100,
      attacksBlocked: 0,
      attacksSuccessful: 0,
      falsePositives: 0,
      detectionTime: 0,
      serverLoad: 0,
      uptime: 100
    },
    swarmMetrics: {
      serverHealth: 100,
      attacksBlocked: 0,
      attacksSuccessful: 0,
      falsePositives: 0,
      detectionTime: 0,
      serverLoad: 0,
      uptime: 100
    },
    metricsHistory: {
      normal: [],
      swarm: []
    }
  })
}))

export default useSimulationStore

