import { useMemo, useRef, useState } from 'react'
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'

export default function TrafficAnimation({
  botNodes,
  firewallNodes,
  routerNodes,
  serverPosition,
  data
}) {
  const meshRef = useRef()
  const temp = useMemo(() => new THREE.Object3D(), [])

  // Generate traffic paths
  const paths = useMemo(() => {
    const allPaths = []

    // Attack traffic: Bot -> Firewall -> Router -> Server
    botNodes.forEach((bot, i) => {
      const firewall = firewallNodes[i % firewallNodes.length]
      const router = routerNodes[i % routerNodes.length]

      // Bot to Firewall
      allPaths.push({
        from: bot.position,
        to: firewall.position,
        type: 'attack',
        blockChance: 0.7 // 70% chance to block at firewall
      })

      // Firewall to Router (if not blocked)
      allPaths.push({
        from: firewall.position,
        to: router.position,
        type: 'attack',
        blockChance: 0.5
      })

      // Router to Server (if not blocked)
      allPaths.push({
        from: router.position,
        to: serverPosition,
        type: 'attack',
        blockChance: 0
      })
    })

    // Legitimate traffic: Router -> Server
    routerNodes.forEach((router) => {
      allPaths.push({
        from: router.position,
        to: serverPosition,
        type: 'legit',
        blockChance: 0
      })
    })

    return allPaths
  }, [botNodes, firewallNodes, routerNodes, serverPosition])

  const maxPackets = Math.min(paths.length * 3, 120)

  // Initialize packets
  const [packets] = useState(() => {
    const all = []
    for (let i = 0; i < maxPackets; i++) {
      const path = paths[i % paths.length]
      all.push({
        pathIndex: i % paths.length,
        t: Math.random(),
        speed: 0.003 + Math.random() * 0.004,
        blocked: false,
        fade: 1
      })
    }
    return all
  })

  useFrame(() => {
    if (!meshRef.current || paths.length === 0) return

    packets.forEach((packet, i) => {
      const path = paths[packet.pathIndex]
      if (!path) return

      const from = new THREE.Vector3(...path.from)
      const to = new THREE.Vector3(...path.to)

      // Update position
      packet.t += packet.speed
      if (packet.t >= 1) {
        // Reset packet
        packet.t = 0
        packet.blocked = false
        packet.fade = 1

        // Chance to block based on path
        if (path.type === 'attack' && data?.active_defenders > 0) {
          packet.blocked = Math.random() < path.blockChance
        }
      }

      const position = from.clone().lerp(to, packet.t)

      // Handle blocking fade out
      if (packet.blocked && packet.t > 0.5) {
        packet.fade = Math.max(0, packet.fade - 0.08)
      }

      // Set position and scale
      temp.position.copy(position)
      const scale = Math.max(0.01, packet.fade * 0.25)
      temp.scale.setScalar(scale)
      temp.updateMatrix()
      meshRef.current.setMatrixAt(i, temp.matrix)

      // Set color: red for attack, green for legit
      const color = path.type === 'attack'
        ? new THREE.Color(0.937, 0.267, 0.267) // Red
        : new THREE.Color(0.063, 0.725, 0.502) // Green
      meshRef.current.setColorAt(i, color)
    })

    meshRef.current.instanceMatrix.needsUpdate = true
    if (meshRef.current.instanceColor) {
      meshRef.current.instanceColor.needsUpdate = true
    }
  })

  return (
    <instancedMesh ref={meshRef} args={[null, null, maxPackets]}>
      <boxGeometry args={[1, 1, 1]} />
      <meshStandardMaterial
        vertexColors
        transparent
        opacity={0.9}
        emissive="#ffffff"
        emissiveIntensity={0.5}
        toneMapped={false}
      />
    </instancedMesh>
  )
}
