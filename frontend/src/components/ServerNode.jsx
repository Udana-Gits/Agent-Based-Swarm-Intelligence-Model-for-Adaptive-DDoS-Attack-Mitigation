import { useRef, useMemo } from 'react'
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'

export default function ServerNode({ position, load = 0 }) {
  const meshRef = useRef()
  const glowRef = useRef()
  const lightRef = useRef()
  
  const edgesGeom = useMemo(() => {
    return new THREE.EdgesGeometry(new THREE.BoxGeometry(1, 1, 1))
  }, [])

  // Color based on server load: green -> yellow -> red
  const getColor = () => {
    if (load < 0.3) return '#10b981' // Green (low load)
    if (load < 0.6) return '#eab308' // Yellow (medium load)
    return '#ef4444' // Red (overloaded)
  }

  const color = getColor()

  useFrame(({ clock }) => {
    if (meshRef.current) {
      // Slow rotation
      meshRef.current.rotation.y = clock.getElapsedTime() * 0.15
      
      // Pulsing effect when under attack (high load)
      if (load > 0.6) {
        const pulse = 1 + Math.sin(clock.getElapsedTime() * 4) * 0.08
        meshRef.current.scale.set(2.5 * pulse, 1.5 * pulse, 1.8 * pulse)
      } else {
        meshRef.current.scale.set(2.5, 1.5, 1.8)
      }
    }
    
    if (glowRef.current) {
      // Subtle glow pulse
      const glowScale = 1 + Math.sin(clock.getElapsedTime() * 2) * 0.05
      glowRef.current.scale.set(2.7 * glowScale, 1.7 * glowScale, 2.0 * glowScale)
    }

    if (lightRef.current) {
      // Adjust light intensity based on load
      lightRef.current.intensity = 1 + load * 2
    }
  })

  return (
    <group position={position}>
      {/* Glow effect */}
      <mesh ref={glowRef}>
        <boxGeometry args={[1, 1, 1]} />
        <meshBasicMaterial color={color} transparent opacity={0.15} />
      </mesh>
      
      {/* Main server - large cuboid */}
      <mesh ref={meshRef}>
        <boxGeometry args={[1, 1, 1]} />
        <meshStandardMaterial
          color={color}
          emissive={color}
          emissiveIntensity={0.5}
          metalness={0.6}
          roughness={0.2}
        />
      </mesh>
      
      {/* Edges for structure */}
      <lineSegments geometry={edgesGeom} scale={[2.5, 1.5, 1.8]}>
        <lineBasicMaterial color="#ffffff" opacity={0.5} transparent />
      </lineSegments>
      
      {/* Dynamic light based on server status */}
      <pointLight 
        ref={lightRef}
        color={color} 
        intensity={1} 
        distance={12} 
      />
    </group>
  )
}

