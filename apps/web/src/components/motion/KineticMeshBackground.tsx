import React, { useEffect, useRef } from 'react';
import { useReducedMotion } from 'framer-motion';

interface KineticMeshBackgroundProps {
  activeStep?: string;
}

/**
 * Architectural dot matrix background.
 * Unslop principles:
 * - Zero floating random techno-buzzwords or cubes (<MODEL_TRAIN>, 0x1A4, etc.)
 * - Subdued, whisper-quiet CAD/blueprint grid alignment
 * - Smooth, subtle ambient radial gradient tracking mouse position
 * - Ultra-lightweight 60fps canvas with zero CPU thrashing
 */
export const KineticMeshBackground: React.FC<KineticMeshBackgroundProps> = ({ activeStep: _activeStep = 'describe' }) => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const shouldReduceMotion = useReducedMotion();

  useEffect(() => {
    if (typeof navigator !== 'undefined' && /jsdom/i.test(navigator.userAgent)) {
      return;
    }

    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d', { alpha: true });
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
      mouse.targetX = width / 2;
      mouse.targetY = height / 2;
    };

    window.addEventListener('resize', handleResize);
    window.addEventListener('mousemove', handleMouseMove);
    document.addEventListener('mouseleave', handleMouseLeave);

    const GRID_SPACING = 32;

    const render = () => {
      ctx.clearRect(0, 0, width, height);

      // Smooth mouse damping
      mouse.x += (mouse.targetX - mouse.x) * 0.08;
      mouse.y += (mouse.targetY - mouse.y) * 0.08;

      // 1. Subtle radial spotlight tracking cursor
      if (mouse.active && !shouldReduceMotion) {
        const spotlight = ctx.createRadialGradient(
          mouse.x,
          mouse.y,
          0,
          mouse.x,
          mouse.y,
          480
        );
        spotlight.addColorStop(0, 'rgba(118, 182, 154, 0.09)');
        spotlight.addColorStop(0.5, 'rgba(118, 182, 154, 0.03)');
        spotlight.addColorStop(1, 'rgba(118, 182, 154, 0)');
        ctx.fillStyle = spotlight;
        ctx.fillRect(0, 0, width, height);
      }

      // 2. High-precision architectural dot matrix
      ctx.fillStyle = 'rgba(118, 182, 154, 0.18)';
      
      const startX = 0;
      const startY = 0;

      for (let x = startX; x < width; x += GRID_SPACING) {
        for (let y = startY; y < height; y += GRID_SPACING) {
          // Slight proximity illumination near cursor
          const dx = x - mouse.x;
          const dy = y - mouse.y;
          const distSq = dx * dx + dy * dy;

          if (mouse.active && distSq < 35000 && !shouldReduceMotion) {
            const proximity = 1 - Math.sqrt(distSq) / 187;
            ctx.fillStyle = `rgba(23, 76, 60, ${0.16 + proximity * 0.35})`;
            ctx.beginPath();
            ctx.arc(x, y, 1.25, 0, Math.PI * 2);
            ctx.fill();
            ctx.fillStyle = 'rgba(118, 182, 154, 0.18)';
          } else {
            ctx.fillRect(x, y, 1, 1);
          }
        }
      }

      if (!shouldReduceMotion) {
        animationFrameId = requestAnimationFrame(render);
      }
    };

    render();

    return () => {
      window.removeEventListener('resize', handleResize);
      window.removeEventListener('mousemove', handleMouseMove);
      document.removeEventListener('mouseleave', handleMouseLeave);
      cancelAnimationFrame(animationFrameId);
    };
  }, [shouldReduceMotion]);

  return (
    <canvas
      ref={canvasRef}
      className="fixed inset-0 pointer-events-none z-0 opacity-80"
      aria-hidden="true"
    />
  );
};
