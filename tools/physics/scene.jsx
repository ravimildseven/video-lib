// Deterministic, seekable react-three-rapier scene: coins pour onto a ramp and pile up.
// window.renderFrame(t) steps physics at a fixed 1/60 s up to t, then draws one frame.
import React, { useEffect } from "react";
import { createRoot } from "react-dom/client";
import { Canvas, useThree } from "@react-three/fiber";
import { Physics, RigidBody, CuboidCollider, CylinderCollider, useRapier } from "@react-three/rapier";

const DT = 1 / 60, N = 36, COLORS = ["#E0A526", "#D9542B", "#C9B37E"];
// seeded random so every run is identical
let s = 7; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
const coins = Array.from({ length: N }, (_, i) => ({
  p: [(rnd() - 0.5) * 1.6, 7 + i * 0.55, (rnd() - 0.5) * 1.2],
  r: [rnd() * 3, rnd() * 3, rnd() * 3], c: COLORS[i % 3],
}));

function Driver() {
  const { step } = useRapier();
  const { advance } = useThree();
  useEffect(() => {
    let steps = 0;
    window.__total = 6; window.__ready = true;
    window.renderFrame = t => {
      const want = Math.round(t / DT);
      while (steps < want) { step(DT); steps++; }
      advance(performance.now());
      return new Promise(r => requestAnimationFrame(() => r()));
    };
  }, []);
  return null;
}

function App() {
  return (
    <Canvas frameloop="never" shadows camera={{ position: [0, 6, 13], fov: 38 }} gl={{ preserveDrawingBuffer: true }}
            onCreated={({ camera }) => camera.lookAt(0, 2.2, 0)}>
      <color attach="background" args={["#F4EFE4"]} />
      <ambientLight intensity={0.6} />
      <directionalLight position={[5, 10, 6]} intensity={2.2} castShadow shadow-mapSize={[2048, 2048]}
        shadow-camera-left={-8} shadow-camera-right={8} shadow-camera-top={8} shadow-camera-bottom={-8} />
      <Physics paused interpolate={false} timeStep={DT} gravity={[0, -9.81, 0]}>
        <Driver />
        <RigidBody type="fixed" colliders={false}>
          <CuboidCollider args={[8, 0.1, 8]} position={[0, -0.1, 0]} />
          <mesh receiveShadow rotation-x={-Math.PI / 2}><planeGeometry args={[30, 30]} /><meshStandardMaterial color="#EDE4D3" /></mesh>
        </RigidBody>
        <RigidBody type="fixed" position={[0.6, 3.2, 0]} rotation={[0, 0, -0.45]} colliders="cuboid">
          <mesh castShadow receiveShadow><boxGeometry args={[4.5, 0.2, 2.4]} /><meshStandardMaterial color="#1E2430" /></mesh>
        </RigidBody>
        {coins.map((k, i) => (
          <RigidBody key={i} position={k.p} rotation={k.r} colliders={false} restitution={0.35} friction={0.6}>
            <CylinderCollider args={[0.06, 0.42]} />
            <mesh castShadow receiveShadow><cylinderGeometry args={[0.42, 0.42, 0.12, 40]} />
              <meshStandardMaterial color={k.c} metalness={0.6} roughness={0.35} /></mesh>
          </RigidBody>
        ))}
      </Physics>
    </Canvas>
  );
}
createRoot(document.getElementById("root")).render(<App />);
