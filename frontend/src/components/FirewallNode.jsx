import { useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'

export default function FirewallNode({ position, active, type = 'firewall' }) {
  const meshRef = useRef()
  const shieldRef = useRef()
  
  // Colors based on type
  const colors = {
    firewall: { main: '#fb923c', emissive: '#f97316', light: '#fdba74' },
    ids: { main: '#a78bfa', emissive: '#8b5cf6', light: '#c4b5fd' }
  }
  
  const color = colors[type] || colors.firewall

  useFrame(({ clock }) => {
    if (meshRef.current) {
      meshRef.current.rotation.y = clock.getElapsedTime() * 0.2
    }
    if (shieldRef.current && active) {
      // Pulsing effect when active
      shieldRef.current.scale.setScalar(1 + Math.sin(clock.getElapsedTime() * 3) * 0.1)
      shieldRef.current.material.opacity = 0.3 + Math.sin(clock.getElapsedTime() * 3) * 0.1
    }
  })

  return (
    <group position={position}>
      {/* Firewall/IDS device - cuboid */}
      <mesh ref={meshRef}>
        <boxGeometry args={[0.7, 1.2, 0.5]} />
        <meshStandardMaterial
          color={color.main}
          emissive={color.emissive}
          emissiveIntensity={active ? 0.4 : 0.2}
          metalness={0.6}
          roughness={0.3}
        />
      </mesh>
      
      {/* Shield effect when active */}
      {active && (
        <mesh ref={shieldRef}>
          <sphereGeometry args={[1, 16, 16]} />
          <meshBasicMaterial
            color={color.light}
            transparent
            opacity={0.3}
            side={THREE.DoubleSide}
          />
        </mesh>
      )}
      
      {/* Point light */}
      <pointLight 
        color={color.main} 
        intensity={active ? 0.6 : 0.3} 
        distance={5} 
      />
    </group>
  )
}

