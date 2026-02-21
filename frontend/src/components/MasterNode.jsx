import { useRef, useMemo } from 'react'
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'

export default function MasterNode({ position }) {
  const meshRef = useRef()
  const groupRef = useRef()
  
  const edgesGeom = useMemo(() => {
    return new THREE.EdgesGeometry(new THREE.BoxGeometry(1.5, 1.5, 1.5))
  }, [])

  useFrame(({ clock }) => {
    if (meshRef.current) {
      // Slow rotation
      meshRef.current.rotation.y = clock.getElapsedTime() * 0.3
    }
    if (groupRef.current) {
      // Subtle hover effect
      groupRef.current.position.y = position[1] + Math.sin(clock.getElapsedTime() * 2) * 0.1
    }
  })

  return (
    <group ref={groupRef} position={position}>
      {/* Master attacker node - large red cube */}
      <mesh ref={meshRef}>
        <boxGeometry args={[1.5, 1.5, 1.5]} />
        <meshStandardMaterial
          color="#ef4444"
          emissive="#dc2626"
          emissiveIntensity={0.5}
          metalness={0.7}
          roughness={0.2}
        />
      </mesh>
      {/* Edges for structure */}
      <lineSegments geometry={edgesGeom}>
        <lineBasicMaterial color="#fee2e2" />
      </lineSegments>
      {/* Glow effect */}
      <pointLight color="#ef4444" intensity={1.2} distance={8} />
    </group>
  )
}

