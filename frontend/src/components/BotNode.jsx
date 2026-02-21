import { useRef } from 'react'
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'

export default function BotNode({ position }) {
  const meshRef = useRef()

  useFrame(({ clock }) => {
    if (meshRef.current) {
      // Rotation animation
      meshRef.current.rotation.x = clock.getElapsedTime() * 0.5
      meshRef.current.rotation.y = clock.getElapsedTime() * 0.7
    }
  })

  return (
    <group position={position}>
      {/* Bot node - small red cube */}
      <mesh ref={meshRef}>
        <boxGeometry args={[0.5, 0.5, 0.5]} />
        <meshStandardMaterial
          color="#f87171"
          emissive="#dc2626"
          emissiveIntensity={0.3}
          metalness={0.5}
          roughness={0.4}
        />
      </mesh>
      {/* Small glow */}
      <pointLight color="#ef4444" intensity={0.3} distance={3} />
    </group>
  )
}

