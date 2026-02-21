import { useMemo, useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'

function WiredConnection({ from, to, color = '#60a5fa' }) {
  const geometry = useMemo(() => {
    return new THREE.BufferGeometry().setFromPoints([
      new THREE.Vector3(...from),
      new THREE.Vector3(...to)
    ])
  }, [from, to])

  return (
    <line geometry={geometry}>
      <lineBasicMaterial color={color} opacity={0.6} transparent />
    </line>
  )
}

function WirelessConnection({ from, to, color = '#8bf0ff' }) {
  const ref = useRef()
  const geometry = useMemo(() => {
    const geo = new THREE.BufferGeometry()
    const points = [
      new THREE.Vector3(...from),
      new THREE.Vector3(...to)
    ]
    geo.setFromPoints(points)
    return geo
  }, [from, to])

  useFrame(({ clock }) => {
    if (ref.current && ref.current.material) {
      // Pulsing opacity for wireless effect
      const pulse = 0.3 + Math.sin(clock.getElapsedTime() * 3) * 0.2
      ref.current.material.opacity = pulse
    }
  })

  return (
    <line ref={ref} geometry={geometry}>
      <lineBasicMaterial 
        color={color} 
        opacity={0.4}
        transparent
      />
    </line>
  )
}

export default function NetworkLinks({
  masterPosition,
  botNodes,
  firewallNodes,
  idsNodes,
  routerNodes,
  serverPosition
}) {
  // Generate connections for the layered topology
  const connections = useMemo(() => {
    const wired = []
    const wireless = []

    // Master to bots (wired)
    botNodes.forEach((bot) => {
      wired.push({ from: masterPosition, to: bot.position })
    })

    // Bots to firewalls (wired)
    botNodes.forEach((bot, i) => {
      const firewall = firewallNodes[i % firewallNodes.length]
      wired.push({ from: bot.position, to: firewall.position })
    })

    // Firewalls to routers (wired)
    firewallNodes.forEach((fw, i) => {
      const router = routerNodes[i % routerNodes.length]
      wired.push({ from: fw.position, to: router.position })
    })

    // IDS to routers (wireless - monitoring)
    if (idsNodes) {
      idsNodes.forEach((ids, i) => {
        const router = routerNodes[i % routerNodes.length]
        wireless.push({ from: ids.position, to: router.position })
      })
    }

    // Routers to server (wired)
    routerNodes.forEach((router) => {
      wired.push({ from: router.position, to: serverPosition })
    })

    return { wired, wireless }
  }, [masterPosition, botNodes, firewallNodes, idsNodes, routerNodes, serverPosition])

  return (
    <group>
      {/* Wired connections */}
      {connections.wired.map((link, idx) => (
        <WiredConnection
          key={`wired-${idx}`}
          from={link.from}
          to={link.to}
        />
      ))}
      
      {/* Wireless connections (dashed/glowing) */}
      {connections.wireless.map((link, idx) => (
        <WirelessConnection
          key={`wireless-${idx}`}
          from={link.from}
          to={link.to}
        />
      ))}
    </group>
  )
}

