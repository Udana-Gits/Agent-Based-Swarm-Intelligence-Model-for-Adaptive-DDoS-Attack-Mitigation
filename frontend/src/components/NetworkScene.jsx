import { Canvas } from '@react-three/fiber'
import { OrbitControls } from '@react-three/drei'
import MasterNode from './MasterNode'
import BotNode from './BotNode'
import FirewallNode from './FirewallNode'
import RouterNode from './RouterNode'
import ServerNode from './ServerNode'
import NetworkLinks from './NetworkLinks'
import TrafficAnimation from './TrafficAnimation'
import { useMemo } from 'react'

export default function NetworkScene({ data = {} }) {
  // Generate bot positions in semi-circle around master (Top layer)
  const botNodes = useMemo(() => {
    const count = Math.max(8, Math.min(data?.active_attackers || 12, 16))
    const radius = 8
    const nodes = []
    
    for (let i = 0; i < count; i++) {
      const angle = (Math.PI * i) / (count - 1) - Math.PI / 2
      nodes.push({
        id: `bot-${i}`,
        position: [
          Math.cos(angle) * radius,
          10,
          Math.sin(angle) * radius
        ]
      })
    }
    return nodes
  }, [data?.active_attackers])

  // Middle layer - Defense nodes (Firewalls, IDS, Routers)
  const firewallNodes = useMemo(() => [
    { id: 'fw-1', position: [-4, 5, 0], type: 'firewall' },
    { id: 'fw-2', position: [4, 5, 0], type: 'firewall' },
    { id: 'fw-3', position: [0, 5, 3], type: 'firewall' }
  ], [])

  const idsNodes = useMemo(() => [
    { id: 'ids-1', position: [-2, 4, -1], type: 'ids' },
    { id: 'ids-2', position: [2, 4, -1], type: 'ids' }
  ], [])

  const routerNodes = useMemo(() => [
    { id: 'router-1', position: [-3, 2, -2], type: 'router' },
    { id: 'router-2', position: [3, 2, -2], type: 'router' },
    { id: 'router-3', position: [0, 2, 2], type: 'router' }
  ], [])

  const masterPosition = [0, 10, -3]
  const serverPosition = [0, -2, 0]

  return (
    <Canvas
      camera={{ position: [15, 12, 15], fov: 60 }}
      style={{ background: '#0a0f1c' }}
    >
      {/* Lighting setup */}
      <ambientLight intensity={0.3} />
      <directionalLight position={[10, 10, 5]} intensity={0.8} castShadow />
      <directionalLight position={[-10, 5, -5]} intensity={0.4} />
      <pointLight position={[0, -2, 0]} intensity={0.5} color="#4ade80" />

      {/* Grid floor */}
      <gridHelper args={[30, 30, '#334155', '#1e293b']} position={[0, -5, 0]} />

      {/* Top layer - Attackers */}
      <MasterNode position={masterPosition} />
      {botNodes.map((bot) => (
        <BotNode key={bot.id} position={bot.position} />
      ))}

      {/* Middle layer - Defense devices */}
      {firewallNodes.map((fw) => (
        <FirewallNode 
          key={fw.id} 
          position={fw.position}
          active={data?.active_defenders > 0}
          type="firewall"
        />
      ))}
      {idsNodes.map((ids) => (
        <FirewallNode 
          key={ids.id} 
          position={ids.position}
          active={data?.active_defenders > 0}
          type="ids"
        />
      ))}
      {routerNodes.map((router) => (
        <RouterNode key={router.id} position={router.position} />
      ))}

      {/* Bottom layer - Server */}
      <ServerNode 
        position={serverPosition} 
        load={data?.server_load || 0}
      />

      {/* Network connections */}
      <NetworkLinks
        masterPosition={masterPosition}
        botNodes={botNodes}
        firewallNodes={firewallNodes}
        idsNodes={idsNodes}
        routerNodes={routerNodes}
        serverPosition={serverPosition}
      />

      {/* Traffic animation */}
      <TrafficAnimation
        botNodes={botNodes}
        firewallNodes={firewallNodes}
        routerNodes={routerNodes}
        serverPosition={serverPosition}
        data={data}
      />

      <OrbitControls
        enablePan={true}
        enableZoom={true}
        enableRotate={true}
        maxPolarAngle={Math.PI / 2}
        minDistance={10}
        maxDistance={50}
      />
    </Canvas>
  )
}

