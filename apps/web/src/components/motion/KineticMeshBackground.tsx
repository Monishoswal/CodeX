import React, { useEffect, useRef } from 'react';
import { motion, useReducedMotion } from 'framer-motion';

interface SynapseNode {
  x: number;
  y: number;
  vx: number;
  vy: number;
  radius: number;
  baseAlpha: number;
  isHub: boolean;
  pulsePhase: number;
  label?: string;
}

interface SignalPulse {
  fromNode: number;
  toNode: number;
  progress: number; // 0.0 to 1.0
  speed: number;
  color: string;
}

interface FloatingCube {
  x: number;
  y: number;
  size: number;
  rotX: number;
  rotY: number;
  rotZ: number;
  vRotX: number;
  vRotY: number;
  vx: number;
  vy: number;
  alpha: number;
  glyph: string;
}

interface KineticMeshBackgroundProps {
  activeStep?: string;
}

const GLYPHS = ['∑', '0x1A4', 'DATA_FLOW', 'λ', 'ε', '<MODEL_TRAIN>', 'layers', 'μ'];

export const KineticMeshBackground: React.FC<KineticMeshBackgroundProps> = ({ activeStep = 'describe' }) => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const shouldReduceMotion = useReducedMotion();

  useEffect(() => {
    if (typeof navigator !== 'undefined' && /jsdom/i.test(navigator.userAgent)) {
      return;
    }

    const canvas = canvasRef.current;
    if (!canvas) return;
    let ctx: CanvasRenderingContext2D | null = null;
    try {
      ctx = canvas.getContext('2d', { alpha: true });
    } catch {
      return;
    }
    if (!ctx) return;

    let animationFrameId: number;
    let width = (canvas.width = window.innerWidth);
    let height = (canvas.height = window.innerHeight);

    const mouse = {
      x: width / 2,
      y: height / 2,
      targetX: width / 2,
      targetY: height / 2,
      active: false,
    };

    // 1. Initialize Neural Synapse Nodes
    const nodeCount = Math.min(42, Math.max(24, Math.floor((width * height) / 36000)));
    const nodes: SynapseNode[] = [];

    for (let i = 0; i < nodeCount; i++) {
      const isHub = i % 5 === 0;
      nodes.push({
        x: Math.random() * width,
        y: Math.random() * height,
        vx: (Math.random() - 0.5) * 0.35,
        vy: (Math.random() - 0.5) * 0.35,
        radius: isHub ? Math.random() * 2.5 + 4.5 : Math.random() * 1.5 + 2.0,
        baseAlpha: isHub ? 0.85 : 0.45,
        isHub,
        pulsePhase: Math.random() * Math.PI * 2,
        label: isHub ? GLYPHS[i % GLYPHS.length] : undefined,
      });
    }

    // 2. Active Light Pulses traveling down synapse cables
    const pulses: SignalPulse[] = [];

    // 3. Floating 3D Isometric Holographic Data Cubes
    const cubeCount = 7;
    const cubes: FloatingCube[] = [];
    for (let i = 0; i < cubeCount; i++) {
      cubes.push({
        x: Math.random() * width,
        y: Math.random() * height,
        size: Math.random() * 22 + 18,
        rotX: Math.random() * Math.PI,
        rotY: Math.random() * Math.PI,
        rotZ: Math.random() * Math.PI,
        vRotX: (Math.random() - 0.5) * 0.012,
        vRotY: (Math.random() - 0.5) * 0.015,
        vx: (Math.random() - 0.5) * 0.22,
        vy: (Math.random() - 0.5) * 0.22,
        alpha: Math.random() * 0.35 + 0.2,
        glyph: GLYPHS[i % GLYPHS.length],
      });
    }

    const handleResize = () => {
      if (!canvas) return;
      width = canvas.width = window.innerWidth;
      height = canvas.height = window.innerHeight;
    };

    const handleMouseMove = (e: MouseEvent) => {
      mouse.targetX = e.clientX;
      mouse.targetY = e.clientY;
      mouse.active = true;
    };

    const handleMouseLeave = () => {
      mouse.active = false;
    };

    window.addEventListener('resize', handleResize, { passive: true });
    window.addEventListener('mousemove', handleMouseMove, { passive: true });
    document.addEventListener('mouseleave', handleMouseLeave);

    let globalTime = 0;

    // Helper: Project 3D cube point to 2D screen
    const project = (px: number, py: number, pz: number, c: FloatingCube) => {
      // Rotate around X
      let y1 = py * Math.cos(c.rotX) - pz * Math.sin(c.rotX);
      let z1 = py * Math.sin(c.rotX) + pz * Math.cos(c.rotX);
      // Rotate around Y
      let x2 = px * Math.cos(c.rotY) + z1 * Math.sin(c.rotY);
      let z2 = -px * Math.sin(c.rotY) + z1 * Math.cos(c.rotY);
      // Projection scale
      const fov = 180;
      const scale = fov / (fov + z2 + 60);
      return {
        x: c.x + x2 * scale,
        y: c.y + y1 * scale,
      };
    };

    const render = () => {
      ctx.clearRect(0, 0, width, height);
      globalTime += 0.015;

      // Mouse smooth trailing
      mouse.x += (mouse.targetX - mouse.x) * 0.08;
      mouse.y += (mouse.targetY - mouse.y) * 0.08;

      // --- LAYER 1: Ambient Luminous Synaptic Glows ---
      if (mouse.active) {
        const glow = ctx.createRadialGradient(
          mouse.x,
          mouse.y,
          10,
          mouse.x,
          mouse.y,
          Math.min(width, height) * 0.42
        );
        glow.addColorStop(0, 'rgba(40, 180, 115, 0.18)'); // Emerald pulse
        glow.addColorStop(0.4, 'rgba(23, 76, 60, 0.08)');
        glow.addColorStop(1, 'rgba(247, 245, 239, 0)');
        ctx.fillStyle = glow;
        ctx.fillRect(0, 0, width, height);
      }

      // --- LAYER 2: Synapse Cable Connections & Electric Pulses ---
      const maxConnectDist = 180;

      for (let i = 0; i < nodes.length; i++) {
        const n1 = nodes[i];

        if (!shouldReduceMotion) {
          n1.x += n1.vx;
          n1.y += n1.vy;
          n1.pulsePhase += 0.03;

          // Bounce off canvas edges
          if (n1.x < 10 || n1.x > width - 10) n1.vx *= -1;
          if (n1.y < 10 || n1.y > height - 10) n1.vy *= -1;

          // Mouse gravity pull
          if (mouse.active) {
            const dx = mouse.x - n1.x;
            const dy = mouse.y - n1.y;
            const dist = Math.hypot(dx, dy);
            if (dist < 200 && dist > 5) {
              const force = (1 - dist / 200) * 0.014;
              n1.x += dx * force;
              n1.y += dy * force;
            }
          }
        }

        // Connect with other nodes
        for (let j = i + 1; j < nodes.length; j++) {
          const n2 = nodes[j];
          const dx = n1.x - n2.x;
          const dy = n1.y - n2.y;
          const dist = Math.hypot(dx, dy);

          if (dist < maxConnectDist) {
            const factor = 1 - dist / maxConnectDist;
            const alpha = factor * (n1.isHub || n2.isHub ? 0.35 : 0.18);

            // Draw organic curved synaptic cable
            const midX = (n1.x + n2.x) / 2 + Math.sin(globalTime + i) * (factor * 8);
            const midY = (n1.y + n2.y) / 2 + Math.cos(globalTime + j) * (factor * 8);

            ctx.beginPath();
            ctx.moveTo(n1.x, n1.y);
            ctx.quadraticCurveTo(midX, midY, n2.x, n2.y);
            ctx.strokeStyle = `rgba(23, 130, 85, ${alpha})`;
            ctx.lineWidth = factor * (n1.isHub || n2.isHub ? 1.8 : 0.9);
            ctx.stroke();

            // Spawn electrical signal pulse occasionally
            if (!shouldReduceMotion && Math.random() < 0.003 && pulses.length < 18) {
              pulses.push({
                fromNode: i,
                toNode: j,
                progress: 0,
                speed: Math.random() * 0.015 + 0.01,
                color: Math.random() > 0.5 ? '#76B69A' : '#38D39F',
              });
            }
          }
        }
      }

      // --- LAYER 3: Render Active Electrical Pulses ---
      for (let pIdx = pulses.length - 1; pIdx >= 0; pIdx--) {
        const pulse = pulses[pIdx];
        if (!shouldReduceMotion) {
          pulse.progress += pulse.speed;
        }

        if (pulse.progress >= 1.0) {
          pulses.splice(pIdx, 1);
          continue;
        }

        const nStart = nodes[pulse.fromNode];
        const nEnd = nodes[pulse.toNode];
        if (!nStart || !nEnd) continue;

        const curX = nStart.x + (nEnd.x - nStart.x) * pulse.progress;
        const curY = nStart.y + (nEnd.y - nStart.y) * pulse.progress;

        // Glowing traveling energy bead
        ctx.beginPath();
        ctx.arc(curX, curY, 2.5, 0, Math.PI * 2);
        ctx.fillStyle = pulse.color;
        ctx.shadowColor = pulse.color;
        ctx.shadowBlur = 8;
        ctx.fill();
        ctx.shadowBlur = 0;
      }

      // --- LAYER 4: Render Neural Synapse Core Nodes ---
      for (let i = 0; i < nodes.length; i++) {
        const n = nodes[i];
        const pulsePulse = Math.sin(n.pulsePhase) * 0.25;
        const currentAlpha = Math.min(1, Math.max(0.1, n.baseAlpha + pulsePulse));

        // Outer glow aura
        ctx.beginPath();
        ctx.arc(n.x, n.y, n.radius * 2.2, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(118, 182, 154, ${currentAlpha * 0.25})`;
        ctx.fill();

        // Solid inner core
        ctx.beginPath();
        ctx.arc(n.x, n.y, n.radius, 0, Math.PI * 2);
        ctx.fillStyle = n.isHub ? '#174C3C' : '#287A50';
        ctx.shadowColor = '#38D39F';
        ctx.shadowBlur = n.isHub ? 10 : 5;
        ctx.fill();
        ctx.shadowBlur = 0;

        // Core bright center
        ctx.beginPath();
        ctx.arc(n.x, n.y, n.radius * 0.45, 0, Math.PI * 2);
        ctx.fillStyle = '#E4E8DF';
        ctx.fill();

        // Telemetry tag label on major hubs
        if (n.label) {
          ctx.font = '10px "JetBrains Mono", monospace';
          ctx.fillStyle = 'rgba(23, 76, 60, 0.65)';
          ctx.fillText(n.label, n.x + n.radius + 6, n.y + 3);
        }
      }

      // --- LAYER 5: Floating Holographic 3D Data Cubes ---
      const s = 0.5; // cube vertex half-dimension
      const vertices = [
        [-s, -s, -s],
        [s, -s, -s],
        [s, s, -s],
        [-s, s, -s],
        [-s, -s, s],
        [s, -s, s],
        [s, s, s],
        [-s, s, s],
      ];
      const edges = [
        [0, 1], [1, 2], [2, 3], [3, 0], // back face
        [4, 5], [5, 6], [6, 7], [7, 4], // front face
        [0, 4], [1, 5], [2, 6], [3, 7], // connectors
      ];

      for (let c of cubes) {
        if (!shouldReduceMotion) {
          c.x += c.vx;
          c.y += c.vy;
          c.rotX += c.vRotX;
          c.rotY += c.vRotY;

          if (c.x < -30) c.x = width + 30;
          if (c.x > width + 30) c.x = -30;
          if (c.y < -30) c.y = height + 30;
          if (c.y > height + 30) c.y = -30;
        }

        const projectedVerts = vertices.map(([vx, vy, vz]) =>
          project(vx * c.size, vy * c.size, vz * c.size, c)
        );

        // Draw translucent wireframe facets
        ctx.strokeStyle = `rgba(40, 122, 80, ${c.alpha})`;
        ctx.lineWidth = 1.2;

        for (let [e1, e2] of edges) {
          ctx.beginPath();
          ctx.moveTo(projectedVerts[e1].x, projectedVerts[e1].y);
          ctx.lineTo(projectedVerts[e2].x, projectedVerts[e2].y);
          ctx.stroke();
        }

        // Draw glowing inner glyph inside the floating cube
        ctx.font = '11px "JetBrains Mono", monospace';
        ctx.fillStyle = `rgba(23, 76, 60, ${c.alpha * 1.4})`;
        ctx.textAlign = 'center';
        ctx.fillText(c.glyph, c.x, c.y + 4);
        ctx.textAlign = 'start';
      }

      if (!shouldReduceMotion) {
        animationFrameId = requestAnimationFrame(render);
      }
    };

    render();

    return () => {
      cancelAnimationFrame(animationFrameId);
      window.removeEventListener('resize', handleResize);
      window.removeEventListener('mousemove', handleMouseMove);
      document.removeEventListener('mouseleave', handleMouseLeave);
    };
  }, [activeStep, shouldReduceMotion]);

  return (
    <div className="fixed inset-0 pointer-events-none z-0 overflow-hidden" aria-hidden="true">
      {/* 1. Organic Bioluminescent Ambient Plasma Glows */}
      <motion.div
        animate={
          shouldReduceMotion
            ? { opacity: 0.35 }
            : {
                scale: [1, 1.18, 1.02, 1],
                x: [0, 45, -35, 0],
                y: [0, -35, 30, 0],
                opacity: [0.35, 0.52, 0.4, 0.35],
              }
        }
        transition={{
          duration: 16,
          repeat: Infinity,
          ease: 'easeInOut',
        }}
        className="absolute -top-[20%] -left-[15%] w-[75vw] h-[75vw] rounded-full blur-[100px] pointer-events-none"
        style={{
          background: 'radial-gradient(circle, rgba(118, 182, 154, 0.35) 0%, rgba(23, 76, 60, 0.16) 45%, transparent 70%)',
        }}
      />

      <motion.div
        animate={
          shouldReduceMotion
            ? { opacity: 0.3 }
            : {
                scale: [1.1, 0.95, 1.2, 1.1],
                x: [0, -55, 45, 0],
                y: [0, 50, -40, 0],
                opacity: [0.3, 0.48, 0.32, 0.3],
              }
        }
        transition={{
          duration: 20,
          repeat: Infinity,
          ease: 'easeInOut',
        }}
        className="absolute -bottom-[20%] -right-[15%] w-[80vw] h-[80vw] rounded-full blur-[110px] pointer-events-none"
        style={{
          background: 'radial-gradient(circle, rgba(40, 122, 80, 0.28) 0%, rgba(23, 76, 60, 0.15) 50%, transparent 72%)',
        }}
      />

      {/* 2. Micro-grid Telemetry Grid Lines */}
      <div
        className="absolute inset-0 opacity-[0.4] pointer-events-none"
        style={{
          backgroundImage:
            'radial-gradient(rgba(23, 76, 60, 0.15) 1px, transparent 1px)',
          backgroundSize: '24px 24px',
        }}
      />

      {/* 3. Neural Matrix Pulse Synapse & Data Cube Canvas */}
      <canvas
        ref={canvasRef}
        className="absolute inset-0 w-full h-full pointer-events-none opacity-90"
      />
    </div>
  );
};
