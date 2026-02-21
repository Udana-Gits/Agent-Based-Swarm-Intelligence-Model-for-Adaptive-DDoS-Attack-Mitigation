import { useRef } from 'react'
import { useFrame } from '@react-three/fiber'

export default function RouterNode({ position }) {
  const meshRef = useRef()
  const lightRef = useRef()

  useFrame(({ clock }) => {
    if (meshRef.current) {
      meshRef.current.rotation.y = clock.getElapsedTime() * 0.3
    }
    if (lightRef.current) {
      // Blinking effect
      lightRef.current.intensity = 0.4 + Math.sin(clock.getElapsedTime() * 5) * 0.2
    }
  })

  return (
    <group position={position}>
      {/* Router/Switch - blue cuboid */}
      <mesh ref={meshRef}>
        <boxGeometry args={[0.8, 0.5, 0.8]} />
        <meshStandardMaterial
          color="#3b82f6"
          emissive="#2563eb"
          emissiveIntensity={0.3}
          metalness={0.7}
          roughness={0.2}
        />
      </mesh>
      
      {/* Antenna indicators - small boxes on top */}
      <mesh position={[-0.25, 0.4, 0]}>
        <boxGeometry args={[0.05, 0.3, 0.05]} />
        <meshStandardMaterial color="#60a5fa" />
      </mesh>
      <mesh position={[0.25, 0.4, 0]}>
        <boxGeometry args={[0.05, 0.3, 0.05]} />
        <meshStandardMaterial color="#60a5fa" />
      </mesh>
      
      {/* Blinking light */}
      <pointLight 
        ref={lightRef}
        color="#3b82f6" 
        intensity={0.4} 
        distance={4} 
      />
    </group>
  )
}

